"""Unit and HTTP API integration tests for StockBill."""
import http.client
import json
import os
import stat
import tempfile
import threading
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from stockbill_app.common import ApiError, csv_safe, financial_year_bounds
from stockbill_app.store import Store
from stockbill_app.web import Server, make_handler


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data_path = os.path.join(self.tmp.name, "shop.json")
        self.store = Store(self.data_path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_settings_and_upi_qr(self):
        updated = self.store.update_settings({
            "business_name": "Test Agro",
            "country_code": "+91 ",
            "upi_id": "shop@okaxis",
            "credit_interest_monthly": "2.5",
        })
        self.assertEqual(updated["country_code"], "91")
        self.assertEqual(updated["upi_id"], "shop@okaxis")
        svg = self.store.upi_qr({"amount": ["150.5"]})
        self.assertIn(b"<svg", svg)

    def test_log_path_alongside_data_and_private_permissions(self):
        self.store.log_activity("technical", "Test event", "details", 200)
        self.assertEqual(
            self.store.log_path,
            os.path.join(self.tmp.name, "stockbill.log"),
        )
        if os.name != "nt":
            mode = stat.S_IMODE(os.stat(self.data_path).st_mode)
            self.assertEqual(mode, 0o600)
            log_mode = stat.S_IMODE(os.stat(self.store.log_path).st_mode)
            self.assertEqual(log_mode, 0o600)

    def test_product_sku_edit_archive_and_stock_bounds(self):
        p = self.store.save_product({
            "name": "Urea 45kg", "price": "270", "cost": "240",
            "tax_rate": "5", "stock": "10", "low_stock": "2",
        })
        self.assertTrue(p["sku"].startswith("P"))
        with self.assertRaises(ApiError) as ctx:
            self.store.save_product({"name": "Urea 45kg", "price": "270", "sku": ""}, pid=p["id"])
        self.assertEqual(ctx.exception.status, 400)

        c = self.store.save_customer({"name": "Ramesh", "phone": "9876543210"})
        inv = self.store.create_invoice({
            "customer_id": c["id"],
            "payment_method": "Cash",
            "paid": "567",
            "items": [{"product_id": p["id"], "qty": "2"}],
        })
        self.assertEqual(self.store.list_products()[0]["stock"], 8.0)

        # Billed product archives instead of hard delete
        res = self.store.delete_product(p["id"])
        self.assertEqual(res, {"archived": True})
        self.assertFalse(self.store.list_products()[0]["active"])

        # Void returns stock and zeroes balance
        voided = self.store.void_invoice(inv["id"], {"reason": "Returned"})
        self.assertEqual(voided["status"], "void")
        self.assertEqual(voided["total_due"], 0.0)
        self.assertEqual(self.store.list_products()[0]["stock"], 10.0)

    def test_walk_in_cannot_leave_unpaid_balance(self):
        p = self.store.save_product({"name": "Seed Pack", "price": "100", "stock": "5"})
        with self.assertRaises(ApiError) as ctx:
            self.store.create_invoice({
                "payment_method": "Cash",
                "paid": "50",
                "items": [{"product_id": p["id"], "qty": "1"}],
            })
        self.assertEqual(ctx.exception.status, 400)

    def test_interest_rate_frozen_and_settled_legacy_invoices_not_reopened(self):
        c = self.store.save_customer({"name": "Suresh", "phone": "9123456789"})
        p = self.store.save_product({"name": "Spray", "price": "1000", "cost": "700", "stock": "10"})

        # Create credit bill at 0% interest, backdated 65 days, paid 35 days ago (late)
        inv = self.store.create_invoice({
            "customer_id": c["id"],
            "payment_method": "Credit",
            "paid": "0",
            "items": [{"product_id": p["id"], "qty": "1"}],
        })
        issue_dt = (datetime.now() - timedelta(days=65)).strftime("%Y-%m-%d 10:00:00")
        pay_dt = (datetime.now() - timedelta(days=20)).strftime("%Y-%m-%d 10:00:00")
        inv["date"] = issue_dt
        del inv["interest_rate"]  # simulate legacy invoice without snapshotted rate
        inv["payments"] = [{
            "date": pay_dt, "amount": 1000.0, "method": "Cash",
            "principal_amount": 1000.0, "interest_amount": 0.0,
        }]
        self.store._recalc(inv)
        self.assertEqual(inv["status"], "paid")
        self.store._commit()

        # Reload store -> legacy settled invoice gets interest_rate=0.0 pinned
        reloaded = Store(self.data_path)
        reloaded.update_settings({"credit_interest_monthly": "3"})
        loaded_inv = reloaded.get_invoice(inv["id"])
        self.assertEqual(loaded_inv["status"], "paid")
        self.assertEqual(loaded_inv["interest_accrued"], 0.0)

        # New credit invoice snapshots current 3% rate
        inv2 = reloaded.create_invoice({
            "customer_id": c["id"],
            "payment_method": "Credit",
            "paid": "0",
            "items": [{"product_id": p["id"], "qty": "1"}],
        })
        self.assertEqual(inv2["interest_rate"], 3.0)
        inv2["date"] = issue_dt
        reloaded.update_settings({"credit_interest_monthly": "0"})
        fetched2 = reloaded.get_invoice(inv2["id"])
        self.assertGreater(fetched2["interest_accrued"], 0.0)

    def test_expenses_accounts_and_backup_restore(self):
        exp = self.store.save_expense({"amount": "250.50", "category": "Transport", "method": "UPI"})
        updated = self.store.save_expense({"amount": "300", "category": "Rent", "method": "Bank"}, eid=exp["id"])
        self.assertEqual(updated["amount"], 300.0)
        self.assertEqual(updated["category"], "Rent")

        summary = self.store.accounts_summary()
        self.assertEqual(summary["year_expenses"], 300.0)
        self.assertEqual(summary["cash_out_by_method"]["Bank"], 300.0)

        backup = json.loads(self.store.backup_json().decode("utf-8"))
        self.store.delete_expense(exp["id"])
        self.assertEqual(self.store.accounts_summary()["year_expenses"], 0.0)

        # Set credentials and ensure restore preserves security while restoring expenses
        self.store.update_account("owner@example.com", "secret1234")
        res = self.store.restore_backup(backup)
        self.assertTrue(res["restored"])
        self.assertEqual(self.store.data["security"]["account_email"], "owner@example.com")
        self.assertEqual(self.store.accounts_summary()["year_expenses"], 300.0)

        with self.assertRaises(ApiError):
            self.store.restore_backup({"bad": True})

        # Malformed invoice inside backup should raise ApiError(400), not KeyError/500
        bad_inv_backup = json.loads(json.dumps(backup))
        bad_inv_backup["invoices"] = [{"id": 1, "number": "INV-00001", "date": "bad-date"}]
        with self.assertRaises(ApiError) as ctx:
            self.store.restore_backup(bad_inv_backup)
        self.assertEqual(ctx.exception.status, 400)

        # Counters below existing max IDs are raised automatically
        low_ctr_backup = json.loads(json.dumps(backup))
        low_ctr_backup["expenses"] = [{"id": 12, "date": "2026-01-10 10:00:00", "amount": 50.0, "method": "Cash", "category": "Other"}]
        low_ctr_backup["counters"]["expense"] = 1
        self.store.restore_backup(low_ctr_backup)
        self.assertGreaterEqual(self.store.data["counters"]["expense"], 12)

    def test_payment_methods_and_principal_first_interest_split(self):
        self.store.update_settings({"credit_interest_monthly": "2"})
        c = self.store.save_customer({"name": "Farmer A", "phone": "9000000001"})
        p = self.store.save_product({"name": "Seed", "price": "1000", "cost": "800", "stock": "10"})

        # Card, Bank, Other payment methods are recorded and aggregated
        for method in ("Card", "Bank", "Other"):
            self.store.create_invoice({
                "customer_id": c["id"],
                "payment_method": method,
                "paid": "1000",
                "items": [{"product_id": p["id"], "qty": "1"}],
            })
        summary = self.store.accounts_summary()
        self.assertEqual(summary["cash_in_by_method"]["Card"], 1000.0)
        self.assertEqual(summary["cash_in_by_method"]["Bank"], 1000.0)
        self.assertEqual(summary["cash_in_by_method"]["Other"], 1000.0)

        # Credit bill aged 2 full months -> 40.00 interest; payment reduces principal first
        credit_inv = self.store.create_invoice({
            "customer_id": c["id"],
            "payment_method": "Credit",
            "paid": "0",
            "items": [{"product_id": p["id"], "qty": "1"}],
        })
        credit_inv["date"] = (datetime.now() - timedelta(days=65)).strftime("%Y-%m-%d 09:00:00")
        self.store._commit()
        fetched = self.store.get_invoice(credit_inv["id"])
        self.assertEqual(fetched["interest_accrued"], 40.0)
        self.assertEqual(fetched["total_due"], 1040.0)

        paid_partial = self.store.add_payment(credit_inv["id"], {"amount": "600", "method": "Bank"})
        self.assertEqual(paid_partial["payments"][-1]["principal_amount"], 600.0)
        self.assertEqual(paid_partial["payments"][-1]["interest_amount"], 0.0)
        self.assertEqual(paid_partial["principal_balance"], 400.0)
        self.assertEqual(paid_partial["interest_balance"], 40.0)

        paid_rest = self.store.add_payment(credit_inv["id"], {"amount": "440", "method": "Other"})
        self.assertEqual(paid_rest["payments"][-1]["principal_amount"], 400.0)
        self.assertEqual(paid_rest["payments"][-1]["interest_amount"], 40.0)
        self.assertEqual(paid_rest["status"], "paid")
        self.assertEqual(paid_rest["total_due"], 0.0)

    def test_activity_log_reader(self):
        self.store.log_activity("business", "Invoice created", "INV-00001", 200)
        self.store.log_activity("security", "Sign-in succeeded", "127.0.0.1", 200)
        all_rows = self.store.read_activity_log({"limit": ["10"]})
        self.assertEqual(len(all_rows), 2)
        self.assertEqual(all_rows[0]["event"], "Sign-in succeeded")
        sec_rows = self.store.read_activity_log({"category": ["security"]})
        self.assertEqual(len(sec_rows), 1)
        self.assertEqual(sec_rows[0]["category"], "security")

    def test_recovery_key_rotation_and_verification(self):
        self.assertFalse(self.store.has_recovery_key())
        self.assertEqual(self.store.data["security"]["recovery_key_generated_at"], "")
        k1 = self.store.rotate_recovery_key()
        self.assertTrue(self.store.has_recovery_key())
        self.assertRegex(self.store.data["security"]["recovery_key_generated_at"], r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")
        self.assertRegex(k1, r"^[A-Z2-9]{4}-[A-Z2-9]{4}-[A-Z2-9]{4}-[A-Z2-9]{4}$")
        self.assertTrue(self.store.verify_recovery_key(k1))
        self.assertTrue(self.store.verify_recovery_key(k1.replace("-", "").lower()))
        self.assertFalse(self.store.verify_recovery_key("WRONG-KEY-1234-5678"))
        k2 = self.store.rotate_recovery_key()
        self.assertNotEqual(k1, k2)
        self.assertFalse(self.store.verify_recovery_key(k1))
        self.assertTrue(self.store.verify_recovery_key(k2))

    def test_csv_safe_and_fy_bounds(self):
        self.assertEqual(csv_safe("=SUM(A1)"), "'=SUM(A1)")
        self.assertEqual(csv_safe("+123"), "'+123")
        self.assertEqual(csv_safe("Normal"), "Normal")
        self.assertEqual(financial_year_bounds("2025"), ("2025-04-01", "2026-04-01"))


class HttpApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data_path = os.path.join(self.tmp.name, "api.json")
        self.store = Store(self.data_path)
        self.store.info = {
            "data_file": self.store.path,
            "lan_url": "http://127.0.0.1:8000",
            "account_email": "",
            "mobile_pin_enabled": False,
        }
        self.server = Server(("127.0.0.1", 0), make_handler(self.store))
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def request(self, method, path, body=None, headers=None, raw_headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        hdrs = dict(headers or {})
        payload = None
        if body is not None:
            payload = json.dumps(body).encode("utf-8")
            hdrs.setdefault("Content-Type", "application/json")
        if raw_headers:
            hdrs.update(raw_headers)
        conn.request(method, path, body=payload, headers=hdrs)
        resp = conn.getresponse()
        raw = resp.read()
        resp_headers = dict(resp.getheaders())
        conn.close()
        data = json.loads(raw.decode("utf-8")) if "application/json" in resp_headers.get("Content-Type", "") else raw
        return resp.status, resp_headers, data

    def test_auth_rate_limit_mobile_isolation_and_crud(self):
        # 1) Create initial account from localhost
        status, hdrs, data = self.request("POST", "/api/login", {
            "email": "owner@shop.test",
            "password": "password123",
            "confirm_password": "password123",
        })
        self.assertEqual(status, 200)
        self.assertEqual(hdrs.get("X-Frame-Options"), "DENY")
        self.assertEqual(hdrs.get("Referrer-Policy"), "no-referrer")
        token = data["session_token"]
        auth = {"X-Session-Token": token}

        # 2) Configure settings + UPI + mobile PIN
        status, _, _ = self.request("PUT", "/api/settings", {
            "business_name": "Chandra Agro",
            "country_code": "91",
            "upi_id": "chandra@upi",
        }, headers=auth)
        self.assertEqual(status, 200)

        status, _, svg = self.request("GET", "/api/upi-qr?amount=50", headers=auth)
        self.assertEqual(status, 200)
        self.assertIn(b"<svg", svg)

        status, _, _ = self.request("POST", "/api/mobile-pin", {"new_pin": "1234"}, headers=auth)
        self.assertEqual(status, 200)

        # 3) Create product & customer
        status, _, prod = self.request("POST", "/api/products", {
            "name": "Bio Tonic", "price": "100", "stock": "10", "tax_rate": "0",
        }, headers=auth)
        self.assertEqual(status, 200)
        status, _, cust = self.request("POST", "/api/customers", {
            "name": "Kisan", "phone": "9876543210",
        }, headers=auth)
        self.assertEqual(status, 200)

        # 4) Mobile rate limit and token flow
        for _ in range(5):
            st, _, _ = self.request("POST", "/api/mobile/login", {"pin": "9999"})
            self.assertEqual(st, 401)
        st, _, err = self.request("POST", "/api/mobile/login", {"pin": "1234"})
        self.assertEqual(st, 429)
        self.assertIn("Too many failed attempts", err["error"])

        # Advance monotonic clock slightly past initial 15s lockout? Better: test desktop limiter independently,
        # and verify mobile token works by patching time.monotonic for lockout expiry
        with patch("stockbill_app.web.time.monotonic", return_value=10**9):
            st, _, mlogin = self.request("POST", "/api/mobile/login", {"pin": "1234"})
            self.assertEqual(st, 200)
            mtoken = mlogin["mobile_token"]
            self.assertTrue(mtoken)

            # Mobile token works for mobile credit invoice (verifies dec import in web.py)
            st, _, minv = self.request("POST", "/api/mobile/invoices", {
                "customer_id": cust["id"],
                "payment_method": "Credit",
                "paid": 0,
                "items": [{"product_id": prod["id"], "qty": 1}],
            }, headers={"X-Mobile-Token": mtoken})
            self.assertEqual(st, 200)
            self.assertEqual(minv["status"], "unpaid")
            self.assertNotIn("unit_cost", minv["items"][0])

            # Mobile token cannot access desktop routes
            st, _, _ = self.request("GET", "/api/settings", headers={"X-Mobile-Token": mtoken})
            self.assertEqual(st, 401)

            # Mobile logout invalidates token
            st, _, _ = self.request("POST", "/api/mobile/logout", {}, headers={"X-Mobile-Token": mtoken})
            self.assertEqual(st, 200)
            st, _, _ = self.request("GET", "/api/mobile/products", headers={"X-Mobile-Token": mtoken})
            self.assertEqual(st, 401)

        # 5) Expense edit & delete over HTTP
        st, _, exp = self.request("POST", "/api/expenses", {"amount": "120", "category": "Supplies"}, headers=auth)
        self.assertEqual(st, 200)
        st, _, exp2 = self.request("PUT", f"/api/expenses/{exp['id']}", {"amount": "150", "category": "Rent"}, headers=auth)
        self.assertEqual(st, 200)
        self.assertEqual(exp2["amount"], 150.0)
        st, _, _ = self.request("DELETE", f"/api/expenses/{exp['id']}", headers=auth)
        self.assertEqual(st, 200)

        # 6) Negative Content-Length returns 400 (not 500)
        st, _, _ = self.request("POST", "/api/expenses", raw_headers={"Content-Length": "-5", **auth})
        self.assertEqual(st, 400)

        # 7) Activity log API requires auth and returns logged entries
        st, _, _ = self.request("GET", "/api/activity-log")
        self.assertEqual(st, 401)
        st, _, logs = self.request("GET", "/api/activity-log?category=security&limit=25", headers=auth)
        self.assertEqual(st, 200)
        self.assertTrue(any(row.get("event") == "Sign-in succeeded" for row in logs))
        st, _, limited = self.request("GET", "/api/activity-log?limit=3", headers=auth)
        self.assertEqual(st, 200)
        self.assertLessEqual(len(limited), 3)

        # 8) Desktop login rate limiting
        for _ in range(5):
            st, _, _ = self.request("POST", "/api/login", {
                "email": "owner@shop.test", "password": "wrongpassword",
            })
            self.assertEqual(st, 401)
        st, _, err = self.request("POST", "/api/login", {
            "email": "owner@shop.test", "password": "password123",
        })
        self.assertEqual(st, 429)
        self.assertIn("Too many failed attempts", err["error"])

        # 9) Sign-in HTML hides confirm-password field via CSS [hidden] rule
        st, _, html_bytes = self.request("GET", "/")
        self.assertEqual(st, 200)
        self.assertIn(b"[hidden]{display:none!important}", html_bytes)

    def test_recovery_key_and_password_reset_flow(self):
        # First-time account setup returns initial one-time recovery key
        st, _, created = self.request("POST", "/api/login", {
            "email": "admin@shop.test",
            "password": "oldpassword1",
            "confirm_password": "oldpassword1",
        })
        self.assertEqual(st, 200)
        key1 = created.get("recovery_key", "")
        self.assertRegex(key1, r"^[A-Z2-9]{4}-[A-Z2-9]{4}-[A-Z2-9]{4}-[A-Z2-9]{4}$")
        old_token = created["session_token"]

        st, _, login_info = self.request("GET", "/api/login")
        self.assertEqual(st, 200)
        self.assertTrue(login_info["recovery_key_configured"])

        # Rotating recovery key requires current password
        st, _, _ = self.request("POST", "/api/recovery-key", {
            "current_password": "wrongpassword",
        }, headers={"X-Session-Token": old_token})
        self.assertEqual(st, 401)

        st, _, rotated = self.request("POST", "/api/recovery-key", {
            "current_password": "oldpassword1",
        }, headers={"X-Session-Token": old_token})
        self.assertEqual(st, 200)
        key2 = rotated["recovery_key"]
        self.assertNotEqual(key1, key2)
        self.assertRegex(rotated["recovery_key_generated_at"], r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")

        st, _, info = self.request("GET", "/api/info", headers={"X-Session-Token": old_token})
        self.assertEqual(st, 200)
        self.assertEqual(info["recovery_key_generated_at"], rotated["recovery_key_generated_at"])

        # Previous key is rejected; valid normalized key resets password, clears old sessions, and rotates key
        st, _, _ = self.request("POST", "/api/reset-password", {
            "email": "admin@shop.test",
            "recovery_key": key1,
            "new_password": "newpassword2",
            "confirm_password": "newpassword2",
        })
        self.assertEqual(st, 401)

        st, _, reset_res = self.request("POST", "/api/reset-password", {
            "email": "admin@shop.test",
            "recovery_key": key2.replace("-", "").lower(),
            "new_password": "newpassword2",
            "confirm_password": "newpassword2",
        })
        self.assertEqual(st, 200)
        new_token = reset_res["session_token"]
        key3 = reset_res["recovery_key"]
        self.assertNotEqual(key2, key3)

        # Old session token is invalidated; new token works
        st, _, _ = self.request("GET", "/api/settings", headers={"X-Session-Token": old_token})
        self.assertEqual(st, 401)
        st, _, _ = self.request("GET", "/api/settings", headers={"X-Session-Token": new_token})
        self.assertEqual(st, 200)

        # Old password fails, new password succeeds, and key2 cannot be reused
        st, _, _ = self.request("POST", "/api/login", {
            "email": "admin@shop.test", "password": "oldpassword1",
        })
        self.assertEqual(st, 401)
        st, _, _ = self.request("POST", "/api/login", {
            "email": "admin@shop.test", "password": "newpassword2",
        })
        self.assertEqual(st, 200)
        st, _, _ = self.request("POST", "/api/reset-password", {
            "email": "admin@shop.test",
            "recovery_key": key2,
            "new_password": "anotherpassword3",
            "confirm_password": "anotherpassword3",
        })
        self.assertEqual(st, 401)


if __name__ == "__main__":
    unittest.main()
