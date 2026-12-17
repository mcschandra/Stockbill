"""JSON-backed persistence and StockBill business logic."""
import csv
import io
import json
import os
import re
import secrets
import shutil
import sys
import threading
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from urllib.parse import urlencode

from .common import (
    APP_NAME, ACTIVITY_LOG_BACKUPS, ACTIVITY_LOG_MAX_BYTES, CENT, DEFAULT_SETTINGS,
    MILLI, PAY_METHODS, ApiError, apply_private_permissions, date_in_financial_year, dec,
    financial_year_bounds, generate_recovery_key, make_qr_svg, money, month_anniversary,
    normalize_email, normalize_recovery_key, now, password_digest, pin_digest, qs,
    qty_round, status_for, stored_password_matches, text, to_int, valid_email,
    valid_password, valid_pin, valid_upi_id,
)


class Store:
    def __init__(self, path):
        self.path = os.path.abspath(path)
        data_dir = os.path.dirname(self.path)
        os.makedirs(data_dir, exist_ok=True)
        self.log_path = os.path.join(data_dir, "stockbill.log")
        self.lock = threading.RLock()
        self.info = {}
        self.data = self._load()

    @staticmethod
    def _fresh():
        return {
            "version": 1,
            "counters": {"product": 0, "customer": 0, "invoice": 0, "stock": 0, "expense": 0},
            "settings": dict(DEFAULT_SETTINGS),
            "security": {
                "account_email": "", "account_password_salt": "", "account_password_hash": "",
                "mobile_pin_salt": "", "mobile_pin_hash": "",
                "recovery_key_salt": "", "recovery_key_hash": "",
                "recovery_key_generated_at": "",
            },
            "products": [],
            "customers": [],
            "invoices": [],
            "stock_log": [],
            "expenses": [],
        }

    def _load(self):
        if not os.path.exists(self.path):
            data = self._fresh()
            self._write(data)
            return data
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            self.log_activity("technical", "Data file load failed", str(e), 500)
            sys.exit(
                f"\nCould not read {self.path}: the file is not valid JSON ({e}).\n"
                f"Nothing was changed. Restore from '{self.path}.bak' or the 'backups' "
                f"folder next to it, then start again.\n"
            )
        fresh = self._fresh()
        for key, value in fresh.items():
            data.setdefault(key, value)
        for key, value in fresh["settings"].items():
            data["settings"].setdefault(key, value)
        for key, value in fresh["counters"].items():
            data["counters"].setdefault(key, value)
        data.setdefault("security", fresh["security"])
        for key, value in fresh["security"].items():
            data["security"].setdefault(key, value)
        # Preserve settlement status of legacy invoices that lack a snapshotted interest_rate.
        for inv in data["invoices"]:
            if isinstance(inv, dict) and "interest_rate" not in inv:
                if inv.get("status") == "paid" and not inv.get("interest_accrued"):
                    inv["interest_rate"] = 0.0
        return data

    # -- persistence ------------------------------------------------------- #
    def _snapshot(self):
        """Keep one dated copy per day (last 30 days) in a 'backups' folder."""
        try:
            if not os.path.exists(self.path):
                return
            folder = os.path.join(os.path.dirname(self.path), "backups")
            os.makedirs(folder, exist_ok=True)
            apply_private_permissions(folder, is_dir=True)
            base = os.path.splitext(os.path.basename(self.path))[0]
            target = os.path.join(folder, f"{base}-{datetime.now():%Y-%m-%d}.json")
            if not os.path.exists(target):
                shutil.copy2(self.path, target)
                apply_private_permissions(target)
            old = sorted(f for f in os.listdir(folder) if f.startswith(base + "-"))
            for name in old[:-30]:
                os.remove(os.path.join(folder, name))
        except OSError:
            pass  # a failed backup must never block a sale

    def _write(self, data):
        """Atomic save: write a temp file, then swap it in, so a crash can't corrupt data."""
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        apply_private_permissions(tmp)
        if os.path.exists(self.path):
            self._snapshot()
            bak_path = self.path + ".bak"
            shutil.copy2(self.path, bak_path)
            apply_private_permissions(bak_path)
        os.replace(tmp, self.path)
        apply_private_permissions(self.path)

    def _commit(self):
        try:
            self._write(self.data)
        except OSError as e:
            self.log_activity("technical", "Data save failed", str(e), 500)
            raise ApiError(500, f"Could not write the data file: {e}")

    def log_activity(self, category, event, details="", status=None):
        record = {
            "timestamp": now(),
            "category": text(category, 20),
            "event": text(event, 120),
            "details": text(details, 2000),
            "status": status,
        }
        encoded = (json.dumps(record, ensure_ascii=False) + "\n").encode("utf-8")
        try:
            with self.lock:
                if (os.path.exists(self.log_path)
                        and os.path.getsize(self.log_path) + len(encoded) > ACTIVITY_LOG_MAX_BYTES):
                    for index in range(ACTIVITY_LOG_BACKUPS - 1, 0, -1):
                        source = f"{self.log_path}.{index}"
                        if os.path.exists(source):
                            os.replace(source, f"{self.log_path}.{index + 1}")
                    if os.path.exists(self.log_path):
                        os.replace(self.log_path, self.log_path + ".1")
                with open(self.log_path, "ab") as f:
                    f.write(encoded)
                    f.flush()
                    os.fsync(f.fileno())
                apply_private_permissions(self.log_path)
        except OSError as e:
            print(f"Warning: could not write developer log {self.log_path}: {e}", file=sys.stderr)

    def read_activity_log(self, q=None):
        """Return newest activity log entries, optionally filtered by category."""
        q = q or {}
        raw_limit = qs(q, "limit", "100")
        limit = max(1, min(to_int(raw_limit, "Limit"), 200))
        category = qs(q, "category", "all").strip().lower()
        with self.lock:
            if not os.path.exists(self.log_path):
                return []
            try:
                with open(self.log_path, encoding="utf-8", errors="replace") as f:
                    lines = f.read().splitlines()
            except OSError as e:
                raise ApiError(500, f"Could not read activity log: {e}")
        rows = []
        for line in reversed(lines):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(entry, dict):
                continue
            if category != "all" and str(entry.get("category", "")).lower() != category:
                continue
            rows.append(entry)
            if len(rows) >= limit:
                break
        return rows

    def _next(self, kind):
        self.data["counters"][kind] += 1
        return self.data["counters"][kind]

    def _find(self, collection, item_id, label):
        for row in self.data[collection]:
            if row["id"] == item_id:
                return row
        raise ApiError(404, f"{label} not found")

    # -- settings ---------------------------------------------------------- #
    def update_settings(self, p):
        with self.lock:
            s = self.data["settings"]
            interest_rate = None
            if "credit_interest_monthly" in p:
                interest_rate = dec(p.get("credit_interest_monthly"), "Monthly credit interest rate")
                if not 0 <= interest_rate <= 100:
                    raise ApiError(400, "Monthly credit interest rate must be between 0 and 100")
            if "upi_id" in p:
                upi_id = text(p["upi_id"], 164)
                if upi_id and not valid_upi_id(upi_id):
                    raise ApiError(400, "Enter a valid UPI ID, such as name@bank")
                s["upi_id"] = upi_id
            long_fields = ("address", "footer_note")
            for key in ("business_name", "address", "phone", "gstin", "currency",
                        "country_code", "invoice_prefix", "footer_note"):
                if key in p:
                    s[key] = text(p[key], 300 if key in long_fields else 40)
            if not s["business_name"]:
                s["business_name"] = "My Shop"
            if not s["currency"]:
                s["currency"] = DEFAULT_SETTINGS["currency"]
            s["country_code"] = re.sub(r"\D", "", s["country_code"])
            for key in ("round_off", "allow_negative_stock"):
                if key in p:
                    s[key] = bool(p[key])
            if interest_rate is not None:
                s["credit_interest_monthly"] = float(interest_rate)
            self._commit()
            return s

    def upi_qr(self, q):
        with self.lock:
            settings = self.data["settings"]
            upi_id = settings.get("upi_id", "")
            if not valid_upi_id(upi_id):
                raise ApiError(400, "Add a valid UPI ID in Settings before generating a payment QR")
            amount = dec(qs(q, "amount"), "Amount")
            if amount <= 0:
                raise ApiError(400, "QR payment amount must be more than zero")
            if amount > Decimal("999999999999.99"):
                raise ApiError(400, "QR payment amount is too large")
            amount = money(amount)
            payment_uri = "upi://pay?" + urlencode({
                "pa": upi_id,
                "pn": text(settings.get("business_name"), 80) or "StockBill",
                "am": f"{amount:.2f}",
                "cu": "INR",
                "tn": "StockBill payment",
            })
            return make_qr_svg(payment_uri)

    def update_account(self, email, password=None):
        email = normalize_email(email)
        if not valid_email(email):
            raise ApiError(400, "Enter a valid email address")
        if password is not None and not valid_password(password):
            raise ApiError(400, "Password must be 8 to 256 characters")
        with self.lock:
            security = self.data["security"]
            security["account_email"] = email
            if password is not None:
                salt = secrets.token_bytes(16)
                security["account_password_salt"] = salt.hex()
                security["account_password_hash"] = password_digest(password, salt).hex()
            self._commit()
        return email

    def update_mobile_pin(self, pin):
        if not valid_pin(pin):
            raise ApiError(400, "Mobile PIN must contain 4 to 12 digits")
        salt = secrets.token_bytes(16)
        with self.lock:
            self.data["security"]["mobile_pin_salt"] = salt.hex()
            self.data["security"]["mobile_pin_hash"] = pin_digest(pin, salt).hex()
            self._commit()

    def disable_mobile_pin(self):
        with self.lock:
            self.data["security"]["mobile_pin_salt"] = ""
            self.data["security"]["mobile_pin_hash"] = ""
            self._commit()

    def has_recovery_key(self):
        with self.lock:
            security = self.data["security"]
            return bool(security.get("recovery_key_salt") and security.get("recovery_key_hash"))

    def rotate_recovery_key(self):
        key = generate_recovery_key()
        normalized = normalize_recovery_key(key)
        salt = secrets.token_bytes(16)
        with self.lock:
            security = self.data["security"]
            security["recovery_key_salt"] = salt.hex()
            security["recovery_key_hash"] = password_digest(normalized, salt).hex()
            security["recovery_key_generated_at"] = now()
            self._commit()
        return key

    def verify_recovery_key(self, candidate):
        normalized = normalize_recovery_key(candidate)
        if not normalized:
            return False
        with self.lock:
            security = self.data["security"]
            return stored_password_matches(
                normalized,
                security.get("recovery_key_salt", ""),
                security.get("recovery_key_hash", ""),
            )

    # -- products ---------------------------------------------------------- #
    def list_products(self):
        with self.lock:
            return self.data["products"]

    def _log_stock(self, prod, change, reason, ref=""):
        self.data["stock_log"].append({
            "id": self._next("stock"),
            "date": now(),
            "product_id": prod["id"],
            "product_name": prod["name"],
            "change": float(change),
            "balance": prod["stock"],
            "reason": reason,
            "ref": ref,
        })

    def save_product(self, p, pid=None):
        with self.lock:
            name = text(p.get("name"), 120)
            if not name:
                raise ApiError(400, "Item name is required")
            price = money(dec(p.get("price"), "Selling price"))
            cost = money(dec(p.get("cost"), "Cost price", Decimal(0)))
            tax = dec(p.get("tax_rate"), "Tax rate", Decimal(0))
            low = qty_round(dec(p.get("low_stock"), "Low-stock alert", Decimal(0)))
            if price < 0 or cost < 0:
                raise ApiError(400, "Prices cannot be negative")
            if not 0 <= tax <= 100:
                raise ApiError(400, "Tax rate must be between 0 and 100")
            if low < 0:
                raise ApiError(400, "Low-stock alert cannot be negative")
            sku = text(p.get("sku"), 40)
            if sku:
                for other in self.data["products"]:
                    if other["id"] != pid and other["sku"].lower() == sku.lower():
                        raise ApiError(409, f"SKU {sku} is already used by {other['name']}")
            fields = {
                "name": name,
                "category": text(p.get("category"), 40),
                "unit": text(p.get("unit"), 12) or "pcs",
                "price": float(price),
                "cost": float(cost),
                "tax_rate": float(tax),
                "low_stock": float(low),
            }
            if pid is None:
                opening = qty_round(dec(p.get("stock"), "Opening stock", Decimal(0)))
                if opening < 0:
                    raise ApiError(400, "Opening stock cannot be negative")
                new_id = self._next("product")
                if not sku:
                    sku = f"P{new_id:04d}"
                    taken = {x["sku"].lower() for x in self.data["products"]}
                    while sku.lower() in taken:
                        sku += "x"
                prod = {"id": new_id, "sku": sku, "stock": float(opening), "active": True,
                        "created_at": now(), **fields}
                self.data["products"].append(prod)
                if opening > 0:
                    self._log_stock(prod, opening, "Opening stock")
            else:
                prod = self._find("products", pid, "Item")
                if "sku" in p and not sku:
                    raise ApiError(400, "SKU cannot be blank")
                if sku:
                    prod["sku"] = sku
                prod.update(fields)  # stock is only changed through stock adjustments
            self._commit()
            return prod

    def delete_product(self, pid):
        with self.lock:
            prod = self._find("products", pid, "Item")
            used = any(li["product_id"] == pid for inv in self.data["invoices"] for li in inv["items"])
            if used:
                prod["active"] = False
                self._commit()
                return {"archived": True}
            self.data["products"].remove(prod)
            self._commit()
            return {"deleted": True}

    def restore_product(self, pid):
        with self.lock:
            prod = self._find("products", pid, "Item")
            prod["active"] = True
            self._commit()
            return prod

    def adjust_stock(self, p):
        with self.lock:
            prod = self._find("products", to_int(p.get("product_id"), "Item"), "Item")
            change = qty_round(dec(p.get("change"), "Quantity"))
            if change == 0:
                raise ApiError(400, "Quantity cannot be zero")
            new = qty_round(Decimal(str(prod["stock"])) + change)
            if new < 0 and not self.data["settings"]["allow_negative_stock"]:
                raise ApiError(409, f"You only have {prod['stock']:g} {prod['unit']} of {prod['name']}")
            prod["stock"] = float(new)
            self._log_stock(prod, change, text(p.get("reason"), 60) or "Manual adjustment")
            self._commit()
            return prod

    def list_stock_log(self, q):
        with self.lock:
            pid = to_int(qs(q, "product_id"), "Item") if qs(q, "product_id") else None
            limit = min(to_int(qs(q, "limit", "50"), "Limit"), 500)
            rows = [r for r in reversed(self.data["stock_log"]) if pid is None or r["product_id"] == pid]
            return rows[:limit]

    # -- customers --------------------------------------------------------- #
    def _customer_rows(self, recalc=True):
        due, principal_due, interest_due, bills = {}, {}, {}, {}
        for inv in self.data["invoices"]:
            if recalc:
                self._recalc(inv)
            cid = inv["customer_id"]
            if cid is None:
                continue
            bills[cid] = bills.get(cid, 0) + 1
            if inv["status"] != "void":
                due[cid] = due.get(cid, Decimal(0)) + Decimal(str(inv["total_due"]))
                principal_due[cid] = principal_due.get(cid, Decimal(0)) + Decimal(str(inv["principal_balance"]))
                interest_due[cid] = interest_due.get(cid, Decimal(0)) + Decimal(str(inv["interest_balance"]))
        return [{**c, "due": float(money(due.get(c["id"], Decimal(0)))),
                 "principal_due": float(money(principal_due.get(c["id"], Decimal(0)))),
                 "interest_due": float(money(interest_due.get(c["id"], Decimal(0)))),
                 "credit_interest_monthly": self.data["settings"].get("credit_interest_monthly", 0),
                 "bills": bills.get(c["id"], 0)}
                for c in self.data["customers"]]

    def list_customers(self):
        with self.lock:
            return self._customer_rows(recalc=True)

    def save_customer(self, p, cid=None):
        with self.lock:
            name = text(p.get("name"), 120)
            if not name:
                raise ApiError(400, "Customer name is required")
            phone = text(p.get("phone"), 20)
            if not phone:
                raise ApiError(400, "Customer phone number is required")
            fields = {
                "name": name,
                "phone": phone,
                "email": text(p.get("email"), 120),
                "address": text(p.get("address"), 300),
                "gstin": text(p.get("gstin"), 20),
            }
            if cid is None:
                cust = {"id": self._next("customer"), "created_at": now(), **fields}
                self.data["customers"].append(cust)
            else:
                cust = self._find("customers", cid, "Customer")
                cust.update(fields)
            self._commit()
            return {**cust, "due": 0.0, "bills": 0}

    def delete_customer(self, cid):
        with self.lock:
            cust = self._find("customers", cid, "Customer")
            if any(inv["customer_id"] == cid for inv in self.data["invoices"]):
                raise ApiError(409, "This customer has bills, so they can't be deleted")
            self.data["customers"].remove(cust)
            self._commit()
            return {"deleted": True}

    # -- invoices ---------------------------------------------------------- #
    def _recalc(self, inv):
        grand = Decimal(str(inv["grand_total"]))
        payments = inv.get("payments", [])
        principal_paid = sum(
            (Decimal(str(payment.get("principal_amount", payment["amount"]))) for payment in payments),
            Decimal(0),
        )
        interest_paid = sum(
            (Decimal(str(payment.get("interest_amount", 0))) for payment in payments),
            Decimal(0),
        )
        paid = sum((Decimal(str(payment["amount"])) for payment in payments), Decimal(0))
        inv["paid"] = float(money(paid))
        inv["interest_paid"] = float(money(interest_paid))
        if inv.get("status") == "void":
            inv["principal_balance"] = 0.0
            inv["interest_accrued"] = 0.0
            inv["interest_balance"] = 0.0
            inv["balance"] = 0.0
            inv["total_due"] = 0.0
            return
        principal_balance = max(Decimal(0), money(grand - principal_paid))
        interest_accrued = self._interest_accrued(inv)
        interest_balance = max(Decimal(0), money(interest_accrued - interest_paid))
        inv["principal_balance"] = float(principal_balance)
        inv["interest_accrued"] = float(interest_accrued)
        inv["interest_balance"] = float(interest_balance)
        inv["balance"] = float(principal_balance)
        inv["total_due"] = float(money(principal_balance + interest_balance))
        inv["status"] = status_for(grand + interest_accrued, paid)

    def _interest_accrued(self, inv, as_of=None):
        raw_rate = inv.get("interest_rate")
        if raw_rate is None:
            raw_rate = self.data["settings"].get("credit_interest_monthly", 0)
        rate = Decimal(str(raw_rate))
        if rate <= 0 or not inv.get("customer_id") or inv.get("status") == "void":
            return Decimal(0)
        issue_date = datetime.strptime(inv["date"][:10], "%Y-%m-%d").date()
        today = as_of or datetime.now().date()
        if issue_date >= today:
            return Decimal(0)
        payments = sorted(
            inv.get("payments", []),
            key=lambda payment: payment.get("date", "")[:10],
        )

        def principal_amount(payment):
            return Decimal(str(payment.get("principal_amount", payment["amount"])))

        principal = Decimal(str(inv["grand_total"]))
        for payment in payments:
            payment_day = datetime.strptime(payment.get("date", "")[:10], "%Y-%m-%d").date()
            if payment_day <= issue_date:
                principal = max(Decimal(0), principal - principal_amount(payment))

        accrued = Decimal(0)
        period_start = issue_date
        month = 1
        while principal > 0:
            period_end = month_anniversary(issue_date, month)
            if period_end > today:
                break
            accrued += money(principal * rate / 100)
            for payment in payments:
                payment_day = datetime.strptime(payment.get("date", "")[:10], "%Y-%m-%d").date()
                if period_start < payment_day <= period_end:
                    principal = max(Decimal(0), principal - principal_amount(payment))
            period_start = period_end
            month += 1
        return money(accrued)

    def create_invoice(self, p, mobile=False):
        with self.lock:
            raw_items = p.get("items")
            if not isinstance(raw_items, list) or not raw_items:
                raise ApiError(400, "Add at least one item to the bill")
            st = self.data["settings"]
            method = p.get("payment_method") if p.get("payment_method") in PAY_METHODS else "Cash"
            customer = None
            if p.get("customer_id"):
                customer = self._find("customers", to_int(p["customer_id"], "Customer"), "Customer")
            if p.get("payment_method") == "Credit" and customer is None:
                raise ApiError(400, "Choose a saved customer for a credit transaction")
            if customer and not text(customer.get("phone"), 20):
                raise ApiError(400, "Add a phone number to this customer before creating a bill")

            # 1) validate and price every line (nothing is changed yet)
            lines, need = [], {}
            gross_t = disc_t = taxable_t = tax_t = Decimal(0)
            for li in raw_items:
                if not isinstance(li, dict):
                    raise ApiError(400, "An item on the bill is not valid")
                prod = self._find("products", to_int(li.get("product_id"), "Item"), "Item")
                if not prod["active"]:
                    raise ApiError(409, f"{prod['name']} is archived and can't be billed")
                qty = qty_round(dec(li.get("qty"), "Quantity"))
                if qty <= 0:
                    raise ApiError(400, f"Quantity for {prod['name']} must be more than zero")
                price = money(Decimal(str(prod["price"])))
                pct = dec(li.get("discount_pct"), "Discount", Decimal(0))
                if pct != 0:
                    raise ApiError(400, "Discounts cannot be changed while billing")
                if price < 0:
                    raise ApiError(400, "Price cannot be negative")
                rate = Decimal(str(prod["tax_rate"]))
                gross = money(qty * price)
                taxable = gross
                tax = money(taxable * rate / 100)
                gross_t += gross
                taxable_t += taxable
                tax_t += tax
                need[prod["id"]] = need.get(prod["id"], Decimal(0)) + qty
                lines.append({
                    "product_id": prod["id"], "sku": prod["sku"], "name": prod["name"],
                    "unit": prod["unit"], "qty": float(qty), "price": float(price),
                    "unit_cost": float(money(Decimal(str(prod["cost"])))),
                    "discount_pct": 0.0, "discount": 0.0,
                    "tax_rate": float(rate), "taxable": float(taxable),
                    "tax": float(tax), "total": float(taxable + tax),
                })

            # 2) stock check
            if not st["allow_negative_stock"]:
                for pid, wanted in need.items():
                    prod = self._find("products", pid, "Item")
                    if Decimal(str(prod["stock"])) < wanted:
                        raise ApiError(409, f"Only {prod['stock']:g} {prod['unit']} of {prod['name']} in stock")

            # 3) totals and payment
            raw_total = taxable_t + tax_t
            grand = raw_total.quantize(Decimal("1"), ROUND_HALF_UP) if st["round_off"] else raw_total
            paid = money(dec(p.get("paid"), "Amount paid", Decimal(0)))
            if paid < 0:
                raise ApiError(400, "Amount paid cannot be negative")
            if mobile and p.get("payment_method") == "Credit" and paid != 0:
                raise ApiError(400, "Credit transactions cannot include an upfront payment")
            if mobile and p.get("payment_method") in ("Cash", "UPI") and paid > grand:
                raise ApiError(400, "Amount paid cannot be more than the bill total")
            if mobile and p.get("payment_method") in ("Cash", "UPI") and grand > 0 and paid == 0:
                raise ApiError(400, "Use Credit for a transaction with no upfront payment")
            paid = min(paid, grand)
            if paid < grand and customer is None:
                raise ApiError(400, "Choose a saved customer for an unpaid or part-paid bill")
            # 4) apply
            n = self._next("invoice")
            stamp = now()
            inv = {
                "id": n,
                "number": f"{st['invoice_prefix']}{n:05d}",
                "date": stamp,
                "customer_id": customer["id"] if customer else None,
                "customer": {
                    "name": customer["name"] if customer else "Walk-in customer",
                    "phone": customer["phone"] if customer else "",
                    "address": customer["address"] if customer else "",
                    "gstin": customer["gstin"] if customer else "",
                },
                "items": lines,
                "subtotal": float(gross_t),
                "discount_total": float(disc_t),
                "tax_total": float(tax_t),
                "round_off": float(grand - raw_total),
                "grand_total": float(grand),
                "interest_rate": float(st.get("credit_interest_monthly", 0)),
                "payments": [{
                    "date": stamp, "amount": float(paid), "method": method,
                    "principal_amount": float(paid), "interest_amount": 0.0,
                }] if paid > 0 else [],
                "paid": 0.0, "balance": 0.0, "status": "unpaid",
                "notes": text(p.get("notes"), 200),
            }
            self._recalc(inv)
            for pid, qty in need.items():
                prod = self._find("products", pid, "Item")
                prod["stock"] = float(qty_round(Decimal(str(prod["stock"])) - qty))
                self._log_stock(prod, -qty, "Sale", inv["number"])
            self.data["invoices"].append(inv)
            self._commit()
            return inv

    def get_invoice(self, iid):
        with self.lock:
            inv = self._find("invoices", iid, "Invoice")
            self._recalc(inv)
            return inv

    def list_invoices(self, q):
        with self.lock:
            term = qs(q, "q").lower()
            status = qs(q, "status", "all")
            cid = qs(q, "customer_id")
            year = financial_year_bounds(qs(q, "financial_year", "all"))
            limit = min(to_int(qs(q, "limit", "300"), "Limit"), 2000)
            rows = []
            for inv in reversed(self.data["invoices"]):
                self._recalc(inv)
                if not date_in_financial_year(inv["date"], year):
                    continue
                if status == "due":
                    if inv["status"] not in ("unpaid", "partial"):
                        continue
                elif status != "all" and inv["status"] != status:
                    continue
                if cid and str(inv["customer_id"]) != cid:
                    continue
                if term and term not in inv["number"].lower() and term not in inv["customer"]["name"].lower():
                    continue
                rows.append({k: v for k, v in inv.items() if k not in ("items", "payments")})
                if len(rows) >= limit:
                    break
            return rows

    def void_invoice(self, iid, p):
        with self.lock:
            inv = self._find("invoices", iid, "Invoice")
            if inv["status"] == "void":
                raise ApiError(409, "This bill is already void")
            for li in inv["items"]:
                prod = next((x for x in self.data["products"] if x["id"] == li["product_id"]), None)
                if prod:
                    back = qty_round(Decimal(str(li["qty"])))
                    prod["stock"] = float(qty_round(Decimal(str(prod["stock"])) + back))
                    self._log_stock(prod, back, "Bill voided", inv["number"])
            inv["status"] = "void"
            inv["voided_at"] = now()
            inv["void_reason"] = text(p.get("reason"), 120)
            self._recalc(inv)
            self._commit()
            return inv

    def add_payment(self, iid, p):
        with self.lock:
            inv = self._find("invoices", iid, "Invoice")
            self._recalc(inv)
            if inv["status"] == "void":
                raise ApiError(409, "This bill is void")
            amount = money(dec(p.get("amount"), "Amount"))
            if amount <= 0:
                raise ApiError(400, "Amount must be more than zero")
            if amount > Decimal(str(inv["total_due"])):
                raise ApiError(400, f"Amount is more than the total due of {inv['total_due']:.2f}")
            method = p.get("method") if p.get("method") in PAY_METHODS else "Cash"
            principal_amount = min(amount, Decimal(str(inv["principal_balance"])))
            interest_amount = amount - principal_amount
            inv["payments"].append({
                "date": now(), "amount": float(amount), "method": method,
                "principal_amount": float(principal_amount),
                "interest_amount": float(interest_amount),
            })
            self._recalc(inv)
            self._commit()
            return inv

    # -- bookkeeping ------------------------------------------------------ #
    def save_expense(self, p, eid=None):
        with self.lock:
            amount = money(dec(p.get("amount"), "Amount"))
            if amount <= 0:
                raise ApiError(400, "Amount must be more than zero")
            method = p.get("method") if p.get("method") in PAY_METHODS else "Cash"
            fields = {
                "category": text(p.get("category"), 60) or "Other",
                "party": text(p.get("party"), 120),
                "reference": text(p.get("reference"), 60),
                "amount": float(amount),
                "method": method,
                "notes": text(p.get("notes"), 240),
            }
            if eid is None:
                expense = {"id": self._next("expense"), "date": now(), **fields}
                self.data["expenses"].append(expense)
            else:
                expense = self._find("expenses", eid, "Expense")
                expense.update(fields)
            self._commit()
            return expense

    def delete_expense(self, eid):
        with self.lock:
            expense = self._find("expenses", eid, "Expense")
            self.data["expenses"].remove(expense)
            self._commit()
            return {"deleted": True}

    def list_expenses(self, q):
        with self.lock:
            year = financial_year_bounds(qs(q, "financial_year", "all"))
            limit = min(to_int(qs(q, "limit", "500"), "Limit"), 2000)
            rows = [e for e in reversed(self.data["expenses"])
                    if date_in_financial_year(e["date"], year)]
            return rows[:limit]

    def accounts_summary(self, q=None):
        with self.lock:
            q = q or {}
            year = financial_year_bounds(qs(q, "financial_year", "all"))
            for inv in self.data["invoices"]:
                self._recalc(inv)
            selected = [inv for inv in self.data["invoices"]
                        if date_in_financial_year(inv["date"], year)]
            live = [inv for inv in selected if inv["status"] != "void"]
            expenses = [e for e in self.data["expenses"]
                        if date_in_financial_year(e["date"], year)]
            net_sales_d = sum(
                (Decimal(str(inv["subtotal"])) - Decimal(str(inv["discount_total"])) for inv in live),
                Decimal(0),
            )
            cogs_d = sum(
                (money(Decimal(str(line["unit_cost"])) * Decimal(str(line["qty"])))
                 for inv in live for line in inv["items"] if "unit_cost" in line),
                Decimal(0),
            )
            uncosted_sales_d = sum(
                (Decimal(str(line["taxable"])) for inv in live for line in inv["items"] if "unit_cost" not in line),
                Decimal(0),
            )
            cash_in_by_method, cash_out_by_method = {}, {}
            collected_d = Decimal(0)
            for inv in self.data["invoices"]:
                if inv["status"] == "void":
                    continue
                for payment in inv.get("payments", []):
                    if date_in_financial_year(payment["date"], year):
                        amt = Decimal(str(payment["amount"]))
                        collected_d += amt
                        method = payment.get("method", "Other")
                        cash_in_by_method[method] = cash_in_by_method.get(method, Decimal(0)) + amt
            spent_d = Decimal(0)
            for expense in expenses:
                amt = Decimal(str(expense["amount"]))
                spent_d += amt
                method = expense.get("method", "Other")
                cash_out_by_method[method] = cash_out_by_method.get(method, Decimal(0)) + amt
            customers = self._customer_rows(recalc=False)
            credit_customers = [{
                "id": customer["id"], "name": customer["name"], "phone": customer["phone"],
                "principal_due": customer["principal_due"], "interest_due": customer["interest_due"],
                "credit_interest_monthly": customer["credit_interest_monthly"],
                "total_due": customer["due"],
            } for customer in customers if customer["due"] > 0]
            credit_customers.sort(key=lambda customer: customer["total_due"], reverse=True)
            receivables_d = sum((Decimal(str(inv["total_due"])) for inv in live), Decimal(0))
            tax_billed_d = sum((Decimal(str(inv["tax_total"])) for inv in live), Decimal(0))
            net_sales = float(money(net_sales_d))
            cogs = float(money(cogs_d))
            collected = float(money(collected_d))
            spent = float(money(spent_d))
            return {
                "year_collected": collected,
                "year_expenses": spent,
                "year_net_cash": float(money(collected_d - spent_d)),
                "receivables": float(money(receivables_d)),
                "year_tax_billed": float(money(tax_billed_d)),
                "year_expense_count": len(expenses),
                "net_sales": net_sales,
                "cost_of_goods_sold": cogs,
                "gross_profit": float(money(net_sales_d - cogs_d)),
                "uncosted_sales": float(money(uncosted_sales_d)),
                "income_statement_expenses": spent,
                "net_operating_profit": float(money(net_sales_d - cogs_d - spent_d)),
                "cash_in_by_method": {method: float(money(amount)) for method, amount in cash_in_by_method.items()},
                "cash_out_by_method": {method: float(money(amount)) for method, amount in cash_out_by_method.items()},
                "credit_customers": credit_customers,
            }

    # -- reports ----------------------------------------------------------- #
    def financial_years(self):
        clock = datetime.now()
        current = clock.year if clock.month >= 4 else clock.year - 1
        starts = {current}
        records = self.data["invoices"] + self.data["expenses"]
        records += [payment for inv in self.data["invoices"] for payment in inv.get("payments", [])]
        for record in records:
            try:
                day = datetime.strptime(record["date"][:10], "%Y-%m-%d")
            except (KeyError, TypeError, ValueError):
                continue
            starts.add(day.year if day.month >= 4 else day.year - 1)
        return {
            "current": str(current),
            "years": [
                {"start": str(start), "label": f"FY {start}-{str(start + 1)[-2:]}"}
                for start in sorted(starts, reverse=True)
            ],
        }

    def dashboard(self, q=None):
        with self.lock:
            q = q or {}
            clock = datetime.now()
            today, month = clock.strftime("%Y-%m-%d"), clock.strftime("%Y-%m")
            year = financial_year_bounds(qs(q, "financial_year", "all"))
            selected = [i for i in self.data["invoices"]
                        if date_in_financial_year(i["date"], year)]
            for inv in selected:
                self._recalc(inv)
            live = [i for i in selected if i["status"] != "void"]

            def total(rows):
                return float(money(sum((Decimal(str(i["grand_total"])) for i in rows), Decimal(0))))

            week = []
            for back in range(6, -1, -1):
                day = clock - timedelta(days=back)
                key = day.strftime("%Y-%m-%d")
                week.append({"date": key, "label": day.strftime("%a"),
                             "total": total([i for i in live if i["date"].startswith(key)])})

            top = {}
            for inv in live:
                for li in inv["items"]:
                    row = top.setdefault(li["name"], {"name": li["name"], "qty": Decimal(0), "revenue": Decimal(0), "unit": li["unit"]})
                    row["qty"] += Decimal(str(li["qty"]))
                    row["revenue"] += Decimal(str(li["total"]))
            top_rows = sorted(top.values(), key=lambda r: r["revenue"], reverse=True)[:5]
            for r in top_rows:
                r["qty"], r["revenue"] = float(qty_round(r["qty"])), float(money(r["revenue"]))

            active = [p for p in self.data["products"] if p["active"]]
            low = sorted((p for p in active if p["stock"] <= p["low_stock"]), key=lambda p: p["stock"])
            stock_cost = float(money(sum((Decimal(str(p["stock"])) * Decimal(str(p["cost"])) for p in active), Decimal(0))))
            stock_retail = float(money(sum((Decimal(str(p["stock"])) * Decimal(str(p["price"])) for p in active), Decimal(0))))
            outstanding = float(money(sum((Decimal(str(i["total_due"])) for i in live), Decimal(0))))
            return {
                "today_sales": total([i for i in live if i["date"].startswith(today)]),
                "today_count": sum(1 for i in live if i["date"].startswith(today)),
                "month_sales": total([i for i in live if i["date"].startswith(month)]),
                "year_sales": total(live),
                "year_count": len(live),
                "outstanding": outstanding,
                "stock_cost": stock_cost,
                "stock_retail": stock_retail,
                "item_count": len(active),
                "week": week,
                "low_stock": [{"id": p["id"], "name": p["name"], "stock": p["stock"],
                               "unit": p["unit"], "low_stock": p["low_stock"]} for p in low[:10]],
                "recent": [{k: v for k, v in i.items() if k not in ("items", "payments")}
                           for i in list(reversed(selected))[:6]],
                "top": top_rows,
            }

    def invoices_csv(self, q=None):
        with self.lock:
            q = q or {}
            year = financial_year_bounds(qs(q, "financial_year", "all"))
            out = io.StringIO()
            w = csv.writer(out)
            w.writerow(["Invoice", "Date", "Customer", "Phone", "Subtotal", "Discount", "Tax",
                        "Round off", "Total", "Interest accrued", "Interest paid",
                        "Interest balance", "Paid", "Balance", "Total due", "Status"])
            for i in self.data["invoices"]:
                if not date_in_financial_year(i["date"], year):
                    continue
                self._recalc(i)
                w.writerow([i["number"], i["date"], csv_safe(i["customer"]["name"]),
                            csv_safe(i["customer"]["phone"]), i["subtotal"], i["discount_total"],
                            i["tax_total"], i["round_off"], i["grand_total"], i["interest_accrued"],
                            i["interest_paid"], i["interest_balance"], i["paid"], i["balance"],
                            i["total_due"], i["status"]])
            return out.getvalue().encode("utf-8-sig")  # BOM so Excel reads it correctly

    def expenses_csv(self, q=None):
        with self.lock:
            q = q or {}
            year = financial_year_bounds(qs(q, "financial_year", "all"))
            out = io.StringIO()
            writer = csv.writer(out)
            writer.writerow(["Date", "Category", "Party", "Reference", "Amount", "Method", "Notes"])
            for expense in self.data["expenses"]:
                if not date_in_financial_year(expense["date"], year):
                    continue
                writer.writerow([expense["date"], csv_safe(expense["category"]), csv_safe(expense["party"]),
                                 csv_safe(expense["reference"]), expense["amount"], expense["method"],
                                 csv_safe(expense["notes"])])
            return out.getvalue().encode("utf-8-sig")

    def backup_json(self):
        with self.lock:
            return json.dumps(self.data, indent=2, ensure_ascii=False).encode("utf-8")

    def restore_backup(self, payload):
        """Validate a JSON backup payload and replace business data while keeping current security credentials."""
        if not isinstance(payload, dict):
            raise ApiError(400, "Backup must be a JSON object")
        required_lists = ("products", "customers", "invoices", "stock_log", "expenses")
        for key in required_lists:
            if key not in payload or not isinstance(payload[key], list) or not all(isinstance(x, dict) for x in payload[key]):
                raise ApiError(400, f"Backup is missing a valid '{key}' list")
        if not isinstance(payload.get("settings"), dict) or not isinstance(payload.get("counters"), dict):
            raise ApiError(400, "Backup is missing valid 'settings' or 'counters'")

        def parse_day(stamp, label):
            if not isinstance(stamp, str) or len(stamp) < 10:
                raise ApiError(400, f"{label} has a missing or invalid date")
            try:
                datetime.strptime(stamp[:10], "%Y-%m-%d")
            except ValueError:
                raise ApiError(400, f"{label} has an invalid date")

        for prod in payload["products"]:
            to_int(prod.get("id"), "Product ID")
            if not text(prod.get("name"), 120):
                raise ApiError(400, "Backup contains a product without a name")
            dec(prod.get("price"), "Product price")
            dec(prod.get("stock"), "Product stock")
            dec(prod.get("cost"), "Product cost", Decimal(0))
            dec(prod.get("tax_rate"), "Product tax rate", Decimal(0))
            dec(prod.get("low_stock"), "Product low-stock alert", Decimal(0))

        for cust in payload["customers"]:
            to_int(cust.get("id"), "Customer ID")
            if not text(cust.get("name"), 120):
                raise ApiError(400, "Backup contains a customer without a name")

        for inv in payload["invoices"]:
            to_int(inv.get("id"), "Invoice ID")
            if not text(inv.get("number"), 60):
                raise ApiError(400, "Backup contains an invoice without a number")
            parse_day(inv.get("date"), f"Invoice {inv.get('number')}")
            if not isinstance(inv.get("customer"), dict):
                raise ApiError(400, f"Invoice {inv.get('number')} is missing customer details")
            if not isinstance(inv.get("items"), list) or not all(isinstance(li, dict) for li in inv["items"]):
                raise ApiError(400, f"Invoice {inv.get('number')} has invalid line items")
            payments = inv.get("payments", [])
            if not isinstance(payments, list) or not all(isinstance(pay, dict) for pay in payments):
                raise ApiError(400, f"Invoice {inv.get('number')} has invalid payments")
            for pay in payments:
                parse_day(pay.get("date"), f"Payment on invoice {inv.get('number')}")
                dec(pay.get("amount"), f"Payment amount on invoice {inv.get('number')}")
            for num_field in ("subtotal", "discount_total", "tax_total", "round_off", "grand_total"):
                dec(inv.get(num_field), f"Invoice {num_field}")

        for entry in payload["stock_log"]:
            to_int(entry.get("id"), "Stock log ID")
            to_int(entry.get("product_id"), "Stock log product ID")
            parse_day(entry.get("date"), "Stock log entry")
            dec(entry.get("change"), "Stock log quantity")

        for exp in payload["expenses"]:
            to_int(exp.get("id"), "Expense ID")
            parse_day(exp.get("date"), "Expense")
            dec(exp.get("amount"), "Expense amount")

        settings_in = payload["settings"]
        interest_rate = dec(settings_in.get("credit_interest_monthly", 0), "Monthly credit interest rate")
        if not 0 <= interest_rate <= 100:
            raise ApiError(400, "Monthly credit interest rate in backup must be between 0 and 100")

        counter_collections = {
            "product": payload["products"],
            "customer": payload["customers"],
            "invoice": payload["invoices"],
            "stock": payload["stock_log"],
            "expense": payload["expenses"],
        }
        with self.lock:
            fresh = self._fresh()
            counters = {}
            for kind, default_val in fresh["counters"].items():
                val = to_int(payload["counters"].get(kind, default_val), f"Counter '{kind}'")
                if val < 0:
                    raise ApiError(400, f"Counter '{kind}' cannot be negative")
                max_id = max((to_int(row.get("id"), kind) for row in counter_collections[kind]), default=0)
                counters[kind] = max(val, max_id)
            restored = {
                "version": payload.get("version", 1),
                "counters": counters,
                "settings": {**fresh["settings"], **settings_in},
                # Keep current login credentials and mobile PIN so active access isn't unexpectedly locked out.
                "security": dict(self.data["security"]),
                "products": payload["products"],
                "customers": payload["customers"],
                "invoices": payload["invoices"],
                "stock_log": payload["stock_log"],
                "expenses": payload["expenses"],
            }
            try:
                for inv in restored["invoices"]:
                    if "interest_rate" not in inv and inv.get("status") == "paid" and not inv.get("interest_accrued"):
                        inv["interest_rate"] = 0.0
                    self._recalc(inv)
            except (KeyError, TypeError, ValueError, InvalidOperation) as e:
                raise ApiError(400, f"Backup contains an invalid invoice record: {e}")
            self.data = restored
            self._commit()
            return {
                "restored": True,
                "products": len(restored["products"]),
                "customers": len(restored["customers"]),
                "invoices": len(restored["invoices"]),
                "expenses": len(restored["expenses"]),
            }
