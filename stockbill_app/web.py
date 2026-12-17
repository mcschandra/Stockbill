"""HTTP API, request authentication, and server setup."""
import json
import re
import secrets
import socket
import threading
import time
import traceback
from datetime import datetime
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .common import (
    APP_NAME, AUTH_LOCKOUT_SECONDS, AUTH_MAX_FAILURES, MAX_ACTIVE_SESSIONS,
    SESSION_TTL_SECONDS, ApiError, dec, make_qr_svg, normalize_email, stored_password_matches,
    stored_pin_matches, text, valid_email, valid_password, valid_pin,
)
from .store import Store
from .ui import MOBILE_PAGE, PAGE


def business_activity(method, path, result, store):
    if method not in ("POST", "PUT", "DELETE"):
        return None
    if path == "/api/settings":
        return "Shop settings updated", ""
    if path == "/api/invoices" and isinstance(result, dict):
        customer = result.get("customer", {}).get("name", "Walk-in customer")
        return "Invoice created", (
            f"{result.get('number', '')} for {customer}; total {result.get('grand_total', 0):.2f}, "
            f"paid {result.get('paid', 0):.2f}, balance {result.get('balance', 0):.2f}"
        )
    match = re.fullmatch(r"/api/invoices/(\d+)/void", path)
    if match and isinstance(result, dict):
        return "Invoice voided", f"{result.get('number', match.group(1))}; reason: {result.get('void_reason') or 'not specified'}"
    match = re.fullmatch(r"/api/invoices/(\d+)/payments", path)
    if match and isinstance(result, dict):
        payment = result.get("payments", [{}])[-1]
        return "Payment recorded", (
            f"{result.get('number', match.group(1))}; {payment.get('amount', 0):.2f} by "
            f"{payment.get('method', 'unknown')}; balance {result.get('balance', 0):.2f}"
        )
    if path == "/api/expenses" and isinstance(result, dict):
        return "Expense recorded", f"{result.get('category', 'Other')}; amount {result.get('amount', 0):.2f}"
    match = re.fullmatch(r"/api/expenses/(\d+)", path)
    if match:
        if method == "DELETE":
            return "Expense deleted", f"Expense ID {match.group(1)}"
        if isinstance(result, dict):
            return "Expense updated", f"{result.get('category', 'Other')}; amount {result.get('amount', 0):.2f}"
    if path == "/api/backup/restore" and isinstance(result, dict):
        return "Backup restored", (
            f"{result.get('products', 0)} items, {result.get('customers', 0)} customers, "
            f"{result.get('invoices', 0)} invoices, {result.get('expenses', 0)} expenses"
        )
    if path == "/api/products" and isinstance(result, dict):
        return "Item created", result.get("name", "")
    match = re.fullmatch(r"/api/products/(\d+)", path)
    if match:
        if method == "DELETE":
            action = "Item archived" if result.get("archived") else "Item deleted"
            return action, f"Item ID {match.group(1)}"
        if isinstance(result, dict):
            return "Item updated", result.get("name", "")
    match = re.fullmatch(r"/api/products/(\d+)/restore", path)
    if match:
        return "Item restored", result.get("name", f"Item ID {match.group(1)}")
    if path == "/api/stock" and isinstance(result, dict):
        stock = store.data["stock_log"][-1]
        return "Stock adjusted", (
            f"{result.get('name', 'Item')}; change {stock.get('change', 0):g} "
            f"{result.get('unit', '')}; reason: {stock.get('reason', '')}"
        )
    if path == "/api/customers" and isinstance(result, dict):
        return "Customer created", result.get("name", "")
    match = re.fullmatch(r"/api/customers/(\d+)", path)
    if match:
        if method == "DELETE":
            return "Customer deleted", f"Customer ID {match.group(1)}"
        if isinstance(result, dict):
            return "Customer updated", result.get("name", "")
    return None


# --------------------------------------------------------------------------- #
# HTTP layer
# --------------------------------------------------------------------------- #
class Raw:
    """A non-JSON response (file download)."""
    def __init__(self, body, ctype, filename=None):
        self.body, self.ctype, self.filename = body, ctype, filename


def build_routes(store):
    g = lambda m: int(m.group(1))
    return [
        ("GET", r"/api/info", lambda m, q, b: store.info),
        ("GET", r"/api/upi-qr", lambda m, q, b: Raw(
            store.upi_qr(q), "image/svg+xml; charset=utf-8"
        )),
        ("POST", r"/api/client-errors", lambda m, q, b: (
            store.log_activity("technical", "Browser error",
                               f"{text(b.get('message'), 500)}\n{text(b.get('stack'), 1200)}", 500)
            or {"recorded": True}
        )),
        ("GET", r"/api/financial-years", lambda m, q, b: store.financial_years()),
        ("GET", r"/api/settings", lambda m, q, b: store.data["settings"]),
        ("PUT", r"/api/settings", lambda m, q, b: store.update_settings(b)),
        ("GET", r"/api/dashboard", lambda m, q, b: store.dashboard(q)),
        ("GET", r"/api/accounts", lambda m, q, b: store.accounts_summary(q)),
        ("GET", r"/api/expenses", lambda m, q, b: store.list_expenses(q)),
        ("POST", r"/api/expenses", lambda m, q, b: store.save_expense(b)),
        ("PUT", r"/api/expenses/(\d+)", lambda m, q, b: store.save_expense(b, g(m))),
        ("DELETE", r"/api/expenses/(\d+)", lambda m, q, b: store.delete_expense(g(m))),
        ("POST", r"/api/backup/restore", lambda m, q, b: store.restore_backup(b)),
        ("GET", r"/api/activity-log", lambda m, q, b: store.read_activity_log(q)),
        ("GET", r"/api/products", lambda m, q, b: store.list_products()),
        ("POST", r"/api/products", lambda m, q, b: store.save_product(b)),
        ("PUT", r"/api/products/(\d+)", lambda m, q, b: store.save_product(b, g(m))),
        ("DELETE", r"/api/products/(\d+)", lambda m, q, b: store.delete_product(g(m))),
        ("POST", r"/api/products/(\d+)/restore", lambda m, q, b: store.restore_product(g(m))),
        ("GET", r"/api/stock", lambda m, q, b: store.list_stock_log(q)),
        ("POST", r"/api/stock", lambda m, q, b: store.adjust_stock(b)),
        ("GET", r"/api/customers", lambda m, q, b: store.list_customers()),
        ("POST", r"/api/customers", lambda m, q, b: store.save_customer(b)),
        ("PUT", r"/api/customers/(\d+)", lambda m, q, b: store.save_customer(b, g(m))),
        ("DELETE", r"/api/customers/(\d+)", lambda m, q, b: store.delete_customer(g(m))),
        ("GET", r"/api/invoices", lambda m, q, b: store.list_invoices(q)),
        ("POST", r"/api/invoices", lambda m, q, b: store.create_invoice(b)),
        ("GET", r"/api/invoices/(\d+)", lambda m, q, b: store.get_invoice(g(m))),
        ("POST", r"/api/invoices/(\d+)/void", lambda m, q, b: store.void_invoice(g(m), b)),
        ("POST", r"/api/invoices/(\d+)/payments", lambda m, q, b: store.add_payment(g(m), b)),
        ("GET", r"/api/export/invoices\.csv",
         lambda m, q, b: Raw(store.invoices_csv(q), "text/csv; charset=utf-8", "invoices.csv")),
        ("GET", r"/api/export/expenses\.csv",
         lambda m, q, b: Raw(store.expenses_csv(q), "text/csv; charset=utf-8", "expenses.csv")),
        ("GET", r"/api/export/backup\.json",
         lambda m, q, b: Raw(store.backup_json(), "application/json",
                             f"stockbill-backup-{datetime.now():%Y%m%d}.json")),
    ]


class _SessionStore:
    """Thread-safe in-memory session tokens with sliding expiration and bounded size."""
    def __init__(self, ttl=SESSION_TTL_SECONDS, max_size=MAX_ACTIVE_SESSIONS):
        self._ttl = ttl
        self._max_size = max_size
        self._tokens = {}
        self._lock = threading.Lock()

    def _prune(self, now_ts):
        expired = [tok for tok, exp in self._tokens.items() if exp <= now_ts]
        for tok in expired:
            del self._tokens[tok]
        if len(self._tokens) >= self._max_size:
            oldest = sorted(self._tokens.items(), key=lambda item: item[1])[:len(self._tokens) - self._max_size + 1]
            for tok, _ in oldest:
                del self._tokens[tok]

    def create(self):
        token = secrets.token_urlsafe(32)
        now_ts = time.monotonic()
        with self._lock:
            self._prune(now_ts)
            self._tokens[token] = now_ts + self._ttl
        return token

    def verify(self, token):
        if not token:
            return False
        now_ts = time.monotonic()
        with self._lock:
            exp = self._tokens.get(token)
            if exp is None:
                return False
            if exp <= now_ts:
                del self._tokens[token]
                return False
            self._tokens[token] = now_ts + self._ttl
            return True

    def discard(self, token):
        with self._lock:
            self._tokens.pop(token, None)

    def clear(self):
        with self._lock:
            self._tokens.clear()


class _AuthLimiter:
    """Thread-safe per-IP login failure rate limiter with exponential backoff."""
    def __init__(self, max_failures=AUTH_MAX_FAILURES, max_lockout=AUTH_LOCKOUT_SECONDS):
        self._max_failures = max_failures
        self._max_lockout = max_lockout
        self._records = {}
        self._lock = threading.Lock()

    def check(self, scope, addr):
        now_ts = time.monotonic()
        with self._lock:
            rec = self._records.get((scope, addr))
            if not rec:
                return
            _, blocked_until = rec
            if blocked_until > now_ts:
                wait = max(1, int(blocked_until - now_ts))
                raise ApiError(429, f"Too many failed attempts. Wait {wait} seconds and try again.")

    def fail(self, scope, addr):
        now_ts = time.monotonic()
        with self._lock:
            failures, _ = self._records.get((scope, addr), (0, 0.0))
            failures += 1
            blocked_until = 0.0
            if failures >= self._max_failures:
                delay = min(self._max_lockout, 15 * (2 ** (failures - self._max_failures)))
                blocked_until = now_ts + delay
            self._records[(scope, addr)] = (failures, blocked_until)

    def reset(self, scope, addr):
        with self._lock:
            self._records.pop((scope, addr), None)


def make_handler(store):
    routes = [(meth, re.compile(pat), fn) for meth, pat, fn in build_routes(store)]
    desktop_sessions = _SessionStore()
    mobile_sessions = _SessionStore()
    auth_limiter = _AuthLimiter()
    mobile_pin_state = {
        "salt": store.data["security"].get("mobile_pin_salt", ""),
        "hash": store.data["security"].get("mobile_pin_hash", ""),
    }

    def account_configured():
        security = store.data["security"]
        return bool(
            security.get("account_email")
            and security.get("account_password_salt")
            and security.get("account_password_hash")
        )

    def mobile_pin_matches(candidate):
        return stored_pin_matches(candidate, mobile_pin_state["salt"], mobile_pin_state["hash"])
    page = PAGE.encode("utf-8")
    mobile_page = MOBILE_PAGE.encode("utf-8")
    manifest = json.dumps({
        "name": APP_NAME, "short_name": APP_NAME, "start_url": "/", "display": "standalone",
        "background_color": "#F1F4F2", "theme_color": "#14303A",
        "icons": [{"src": "/icon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any"}],
    }).encode()
    icon = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#14303A"/>'
        '<path d="M18 12h28v40l-7-4-7 4-7-4-7 4z" fill="#F2A900"/><path d="M25 24h14M25 32h14" stroke="#14303A" '
        'stroke-width="3" stroke-linecap="round"/></svg>'
    ).encode()

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        server_version = "StockBill"

        def log_message(self, *args):
            pass  # keep the console quiet

        # -- plumbing -- #
        def _send(self, status, body, ctype, extra=None):
            try:
                self.send_response(status)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("X-Frame-Options", "DENY")
                self.send_header("Referrer-Policy", "no-referrer")
                for k, v in (extra or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError) as e:
                store.log_activity(
                    "technical", "Client disconnected before response completed",
                    f"Remote address {self.client_address[0]}: {e}", status
                )

        def _json(self, status, obj):
            self._send(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"),
                       "application/json; charset=utf-8")

        def _read_body(self):
            raw_len = self.headers.get("Content-Length")
            if raw_len is None or raw_len == "":
                length = 0
            else:
                try:
                    length = int(raw_len)
                except ValueError:
                    self.close_connection = True
                    raise ApiError(400, "Invalid Content-Length header")
            if length < 0:
                self.close_connection = True
                raise ApiError(400, "Invalid Content-Length header")
            if length > 5_000_000:
                self.close_connection = True
                raise ApiError(413, "Request is too large")
            raw = self.rfile.read(length) if length else b""
            if not raw:
                return {}
            # Requiring JSON blocks "simple" cross-site form posts from other web pages.
            if "application/json" not in (self.headers.get("Content-Type") or ""):
                raise ApiError(415, "Content-Type must be application/json")
            try:
                body = json.loads(raw.decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                raise ApiError(400, "Request body is not valid JSON")
            if not isinstance(body, dict):
                raise ApiError(400, "Request body must be a JSON object")
            return body

        def _dispatch(self, method):
            path = ""
            failure_category = "technical"
            try:
                url = urlparse(self.path)
                path = url.path
                body = self._read_body()  # always drain the body first (keep-alive safe)
                if method == "GET" and path in ("/", "/index.html"):
                    return self._send(200, page, "text/html; charset=utf-8")
                if method == "GET" and path in ("/mobile", "/mobile/"):
                    return self._send(200, mobile_page, "text/html; charset=utf-8")
                if method == "GET" and path == "/manifest.json":
                    return self._send(200, manifest, "application/manifest+json")
                if method == "GET" and path == "/icon.svg":
                    return self._send(200, icon, "image/svg+xml")
                if path == "/api/login":
                    if method == "GET":
                        return self._json(200, {
                            "account_configured": account_configured(),
                            "recovery_key_configured": store.has_recovery_key(),
                        })
                    if method == "POST":
                        failure_category = "security"
                        client_ip = self.client_address[0]
                        auth_limiter.check("desktop", client_ip)
                        email = normalize_email(body.get("email"))
                        password = body.get("password", "")
                        created_recovery_key = None
                        with store.lock:
                            if not account_configured():
                                if client_ip not in ("127.0.0.1", "::1"):
                                    raise ApiError(403, "Create the first account from the computer running StockBill")
                                if not valid_email(email):
                                    raise ApiError(400, "Enter a valid email address")
                                if not valid_password(password):
                                    raise ApiError(400, "Password must be 8 to 256 characters")
                                if body.get("confirm_password") != password:
                                    raise ApiError(400, "Password and confirmation do not match")
                                store.update_account(email, password)
                                created_recovery_key = store.rotate_recovery_key()
                                store.info["recovery_key_configured"] = True
                                store.info["recovery_key_generated_at"] = store.data["security"].get("recovery_key_generated_at", "")
                            else:
                                security = store.data["security"]
                                if (
                                    email != security.get("account_email")
                                    or not valid_password(password)
                                    or not stored_password_matches(
                                        password,
                                        security.get("account_password_salt", ""),
                                        security.get("account_password_hash", ""),
                                    )
                                ):
                                    auth_limiter.fail("desktop", client_ip)
                                    raise ApiError(401, "Incorrect email or password")
                        auth_limiter.reset("desktop", client_ip)
                        session_token = desktop_sessions.create()
                        store.info["account_email"] = email
                        store.log_activity(
                            "security", "Sign-in succeeded",
                            f"Remote address {client_ip}", 200
                        )
                        payload = {
                            "authenticated": True, "session_token": session_token,
                            "account_email": email,
                        }
                        if created_recovery_key is not None:
                            payload["recovery_key"] = created_recovery_key
                        return self._json(200, payload)
                    raise ApiError(405, "Method not allowed")
                if path == "/api/reset-password":
                    failure_category = "security"
                    if method != "POST":
                        raise ApiError(405, "Method not allowed")
                    client_ip = self.client_address[0]
                    auth_limiter.check("desktop", client_ip)
                    if client_ip not in ("127.0.0.1", "::1"):
                        raise ApiError(403, "Reset your password from the computer running StockBill")
                    email = normalize_email(body.get("email"))
                    recovery_key = body.get("recovery_key", "")
                    new_password = body.get("new_password", "")
                    with store.lock:
                        if not account_configured():
                            raise ApiError(400, "No account has been created yet")
                        if not store.has_recovery_key():
                            raise ApiError(400, "No recovery key is set for this account")
                        security = store.data["security"]
                        if email != security.get("account_email") or not store.verify_recovery_key(recovery_key):
                            auth_limiter.fail("desktop", client_ip)
                            raise ApiError(401, "Incorrect email or recovery key")
                        if not valid_password(new_password):
                            raise ApiError(400, "New password must be 8 to 256 characters")
                        if body.get("confirm_password") != new_password:
                            raise ApiError(400, "New password and confirmation do not match")
                        store.update_account(email, new_password)
                        next_recovery_key = store.rotate_recovery_key()
                        store.info["account_email"] = email
                        store.info["recovery_key_configured"] = True
                        store.info["recovery_key_generated_at"] = store.data["security"].get("recovery_key_generated_at", "")
                        desktop_sessions.clear()
                        session_token = desktop_sessions.create()
                    auth_limiter.reset("desktop", client_ip)
                    store.log_activity("security", "Password reset with recovery key", email, 200)
                    return self._json(200, {
                        "authenticated": True,
                        "session_token": session_token,
                        "account_email": email,
                        "recovery_key": next_recovery_key,
                    })
                if path == "/api/mobile/login":
                    if method == "GET":
                        return self._json(200, {"pin_enabled": bool(mobile_pin_state["hash"])})
                    if method == "POST":
                        failure_category = "security"
                        client_ip = self.client_address[0]
                        auth_limiter.check("mobile", client_ip)
                        if not mobile_pin_state["hash"]:
                            raise ApiError(403, "Mobile billing access is not configured")
                        if not mobile_pin_matches(body.get("pin", "")):
                            auth_limiter.fail("mobile", client_ip)
                            raise ApiError(401, "Incorrect mobile PIN")
                        auth_limiter.reset("mobile", client_ip)
                        mobile_token = mobile_sessions.create()
                        store.log_activity(
                            "security", "Mobile billing sign-in succeeded",
                            f"Remote address {client_ip}", 200
                        )
                        return self._json(200, {"authenticated": True, "mobile_token": mobile_token})
                    raise ApiError(405, "Method not allowed")
                if not path.startswith("/api/"):
                    raise ApiError(404, "Not found")
                if path.startswith("/api/mobile/"):
                    failure_category = "security"
                    client_ip = self.client_address[0]
                    mobile_token = self.headers.get("X-Mobile-Token") or ""
                    legacy_pin = self.headers.get("X-Mobile-Pin") or ""
                    if not mobile_pin_state["hash"]:
                        raise ApiError(401, "Mobile PIN required")
                    if mobile_sessions.verify(mobile_token):
                        pass
                    elif legacy_pin:
                        auth_limiter.check("mobile", client_ip)
                        if not mobile_pin_matches(legacy_pin):
                            auth_limiter.fail("mobile", client_ip)
                            raise ApiError(401, "Mobile PIN required")
                        auth_limiter.reset("mobile", client_ip)
                    else:
                        raise ApiError(401, "Mobile sign-in required")
                    if path == "/api/mobile/logout":
                        if method != "POST":
                            raise ApiError(405, "Method not allowed")
                        mobile_sessions.discard(mobile_token)
                        store.log_activity(
                            "security", "Mobile billing signed out",
                            f"Remote address {client_ip}", 200
                        )
                        return self._json(200, {"logged_out": True})
                    query = parse_qs(url.query)
                    if method == "GET" and path == "/api/mobile/products":
                        products = store.list_products()
                        result = [{
                            key: product[key]
                            for key in ("id", "name", "sku", "category", "unit", "price",
                                        "tax_rate", "stock", "low_stock", "active")
                        } for product in products if product["active"]]
                    elif method == "GET" and path == "/api/mobile/customers":
                        result = [{
                            key: customer[key]
                            for key in ("id", "name", "phone", "due", "interest_due")
                        } for customer in store.list_customers()]
                    elif method == "GET" and path == "/api/mobile/settings":
                        settings = store.data["settings"]
                        result = {key: settings[key] for key in (
                            "business_name", "currency", "round_off", "allow_negative_stock",
                            "upi_id", "country_code",
                        )}
                    elif method == "GET" and path == "/api/mobile/upi-qr":
                        return self._send(
                            200, store.upi_qr(query), "image/svg+xml; charset=utf-8"
                        )
                    elif method == "POST" and path == "/api/mobile/invoices":
                        payment_method = body.get("payment_method")
                        if payment_method not in ("Cash", "UPI", "Credit"):
                            raise ApiError(400, "Choose Cash, UPI, or Credit")
                        if payment_method == "Credit" and (
                                not body.get("customer_id")
                                or dec(body.get("paid"), "Amount paid", Decimal(0)) != 0):
                            raise ApiError(400, "Credit transactions require a customer and no upfront payment")
                        result = store.create_invoice(body, mobile=True)
                        activity = business_activity(method, "/api/invoices", result, store)
                        if activity:
                            store.log_activity("business", activity[0], activity[1], 200)
                    else:
                        raise ApiError(404, "Mobile endpoint not found")
                    if method == "POST" and path == "/api/mobile/invoices":
                        result = {
                            **result,
                            "items": [
                                {key: value for key, value in line.items() if key != "unit_cost"}
                                for line in result["items"]
                            ],
                        }
                    payload = json.dumps(result, ensure_ascii=False).encode("utf-8")
                    return self._send(200, payload, "application/json; charset=utf-8")
                if not account_configured():
                    failure_category = "security"
                    raise ApiError(401, "Create an account before accessing StockBill")
                session_token = self.headers.get("X-Session-Token") or ""
                if not desktop_sessions.verify(session_token):
                    failure_category = "security"
                    raise ApiError(401, "Sign in required")
                query = parse_qs(url.query)
                if path == "/api/logout":
                    failure_category = "security"
                    if method != "POST":
                        raise ApiError(405, "Method not allowed")
                    store.log_activity(
                        "security", "Signed out",
                        f"Remote address {self.client_address[0]}", 200
                    )
                    desktop_sessions.discard(session_token)
                    return self._json(200, {"logged_out": True})
                if path == "/api/account":
                    failure_category = "security"
                    if method != "POST":
                        raise ApiError(405, "Method not allowed")
                    with store.lock:
                        security = store.data["security"]
                        current_password = body.get("current_password", "")
                        if not stored_password_matches(
                            current_password,
                            security.get("account_password_salt", ""),
                            security.get("account_password_hash", ""),
                        ):
                            raise ApiError(401, "Current password is incorrect")
                        new_password = body.get("new_password") or None
                        if not new_password and body.get("confirm_password"):
                            raise ApiError(400, "Enter a new password before confirming it")
                        if new_password is not None:
                            if not valid_password(new_password):
                                raise ApiError(400, "New password must be 8 to 256 characters")
                            if body.get("confirm_password") != new_password:
                                raise ApiError(400, "New password and confirmation do not match")
                        email = store.update_account(body.get("email"), new_password)
                        store.info["account_email"] = email
                        desktop_sessions.clear()
                        session_token = desktop_sessions.create()
                    store.log_activity("security", "Account updated", email, 200)
                    return self._json(200, {
                        "account_email": email, "session_token": session_token
                    })
                if path == "/api/recovery-key":
                    failure_category = "security"
                    if method != "POST":
                        raise ApiError(405, "Method not allowed")
                    with store.lock:
                        security = store.data["security"]
                        current_password = body.get("current_password", "")
                        if not stored_password_matches(
                            current_password,
                            security.get("account_password_salt", ""),
                            security.get("account_password_hash", ""),
                        ):
                            raise ApiError(401, "Current password is incorrect")
                        recovery_key = store.rotate_recovery_key()
                        generated_at = store.data["security"].get("recovery_key_generated_at", "")
                        store.info["recovery_key_configured"] = True
                        store.info["recovery_key_generated_at"] = generated_at
                    store.log_activity("security", "Recovery key generated", store.info.get("account_email", ""), 200)
                    return self._json(200, {
                        "recovery_key": recovery_key,
                        "recovery_key_configured": True,
                        "recovery_key_generated_at": generated_at,
                    })
                if method == "GET" and path == "/api/mobile-access-qr":
                    lan_url = store.info.get("lan_url")
                    if not lan_url:
                        raise ApiError(400, "Mobile access is unavailable when the server is bound to localhost")
                    return self._send(200, make_qr_svg(lan_url + "/mobile"), "image/svg+xml; charset=utf-8")
                if path == "/api/mobile-pin":
                    failure_category = "security"
                    if method != "POST":
                        raise ApiError(405, "Method not allowed")
                    if body.get("disable"):
                        store.disable_mobile_pin()
                        mobile_pin_state.update(salt="", hash="")
                        mobile_sessions.clear()
                        store.info["mobile_pin_enabled"] = False
                        store.log_activity(
                            "security", "Mobile billing access disabled",
                            "The mobile access PIN was removed", 200
                        )
                        return self._json(200, {"mobile_pin_enabled": False})
                    new_pin = body.get("new_pin")
                    if not valid_pin(new_pin):
                        raise ApiError(400, "Mobile PIN must contain 4 to 12 digits")
                    store.update_mobile_pin(new_pin)
                    mobile_pin_state["salt"] = store.data["security"]["mobile_pin_salt"]
                    mobile_pin_state["hash"] = store.data["security"]["mobile_pin_hash"]
                    mobile_sessions.clear()
                    store.info["mobile_pin_enabled"] = True
                    store.log_activity("security", "Mobile billing PIN updated", "", 200)
                    return self._json(200, {"mobile_pin_enabled": True})
                path_ok = False
                for meth, pattern, fn in routes:
                    m = pattern.fullmatch(path)
                    if not m:
                        continue
                    path_ok = True
                    if meth != method:
                        continue
                    with store.lock:  # compute AND serialize while no other request can modify the data
                        result = fn(m, query, body)
                        activity = business_activity(method, path, result, store)
                        if activity:
                            store.log_activity("business", activity[0], activity[1], 200)
                        payload = None if isinstance(result, Raw) else json.dumps(result, ensure_ascii=False).encode("utf-8")
                    if isinstance(result, Raw):
                        extra = {"Content-Disposition": f'attachment; filename="{result.filename}"'} if result.filename else {}
                        return self._send(200, result.body, result.ctype, extra)
                    return self._send(200, payload, "application/json; charset=utf-8")
                raise ApiError(405 if path_ok else 404, "Method not allowed" if path_ok else "Not found")
            except ApiError as e:
                if path.startswith("/api/"):
                    store.log_activity(
                        failure_category, "Request rejected",
                        f"{method} {path} returned HTTP {e.status}: {e.message}", e.status
                    )
                self._json(e.status, {"error": e.message})
            except Exception:
                stack = traceback.format_exc()
                traceback.print_exc()
                store.log_activity(
                    "technical", "Server exception", f"{method} {path}\n{stack}", 500
                )
                self._json(500, {"error": "Something went wrong on the server"})

        def do_GET(self):
            self._dispatch("GET")

        def do_POST(self):
            self._dispatch("POST")

        def do_PUT(self):
            self._dispatch("PUT")

        def do_DELETE(self):
            self._dispatch("DELETE")

    return Handler


class Server(ThreadingHTTPServer):
    request_queue_size = 128  # default backlog is 5, which drops connections when several devices bill at once
    daemon_threads = True


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))  # no packets are sent; just picks the right interface
        return s.getsockname()[0]
    except OSError:
        return None
    finally:
        s.close()
