"""Shared constants, validation, and small domain helpers."""
import calendar
import hashlib
import hmac
import io
import os
import re
import secrets
import sys
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

import qrcode
from qrcode.image.svg import SvgPathImage


APP_NAME = "StockBill"
CENT = Decimal("0.01")
MILLI = Decimal("0.001")
PAY_METHODS = ("Cash", "UPI", "Card", "Bank", "Other")
ACTIVITY_LOG_MAX_BYTES = 2_000_000
ACTIVITY_LOG_BACKUPS = 5
SESSION_TTL_SECONDS = 12 * 3600
MAX_ACTIVE_SESSIONS = 128
AUTH_MAX_FAILURES = 5
AUTH_LOCKOUT_SECONDS = 300
RECOVERY_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def application_data_dir():
    if getattr(sys, "frozen", False):
        root = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        path = os.path.join(root, APP_NAME)
        os.makedirs(path, exist_ok=True)
        return path
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


DEFAULT_SETTINGS = {
    "business_name": "My Shop",
    "address": "",
    "phone": "",
    "upi_id": "",
    "credit_interest_monthly": 0.0,
    "gstin": "",
    "currency": "\u20b9",
    "country_code": "91",
    "invoice_prefix": "INV-",
    "footer_note": "Thank you for your business!",
    "round_off": True,
    "allow_negative_stock": False,
}


# --------------------------------------------------------------------------- #
# Small helpers
# --------------------------------------------------------------------------- #
class ApiError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def text(value, max_len=120):
    return str(value if value is not None else "").strip()[:max_len]


def to_int(value, label):
    try:
        return int(value)
    except (TypeError, ValueError):
        raise ApiError(400, f"{label} is not valid")


def dec(value, label, default=None):
    """Parse a number into Decimal. Blank uses `default` if given, else errors."""
    if value is None or (isinstance(value, str) and not value.strip()):
        if default is not None:
            return default
        raise ApiError(400, f"{label} is required")
    try:
        d = Decimal(str(value).strip())
    except InvalidOperation:
        raise ApiError(400, f"{label} must be a number")
    if not d.is_finite():
        raise ApiError(400, f"{label} must be a number")
    return d


def money(d):
    return d.quantize(CENT, ROUND_HALF_UP)


def qty_round(d):
    return d.quantize(MILLI, ROUND_HALF_UP)


def status_for(grand, paid):
    if paid >= grand:
        return "paid"
    return "partial" if paid > 0 else "unpaid"


def csv_safe(value):
    """Stop spreadsheet apps from running cells that start with = + - @ as formulas."""
    s = str(value if value is not None else "")
    return "'" + s if s[:1] in ("=", "+", "-", "@") else s


def financial_year_bounds(value=None):
    if value == "all":
        return None, None
    if value in (None, ""):
        clock = datetime.now()
        year = clock.year if clock.month >= 4 else clock.year - 1
    else:
        if not re.fullmatch(r"\d{4}", str(value)):
            raise ApiError(400, "Financial year must be a four-digit starting year or 'all'")
        year = int(value)
    try:
        start = datetime(year, 4, 1).date().isoformat()
        end = datetime(year + 1, 4, 1).date().isoformat()
    except ValueError:
        raise ApiError(400, "Financial year is not valid")
    return start, end


def date_in_financial_year(stamp, bounds):
    start, end = bounds
    day = stamp[:10]
    return (start is None or day >= start) and (end is None or day < end)


def pin_digest(pin, salt):
    return hashlib.pbkdf2_hmac("sha256", pin.encode("utf-8"), salt, 200_000)


def stored_pin_matches(candidate, salt_hex, hash_hex):
    if not isinstance(candidate, str) or not salt_hex or not hash_hex:
        return False
    try:
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
    except ValueError:
        return False
    return hmac.compare_digest(pin_digest(candidate, salt), expected)


def valid_pin(pin):
    return isinstance(pin, str) and re.fullmatch(r"\d{4,12}", pin) is not None


def normalize_email(email):
    return email.strip().lower() if isinstance(email, str) else ""


def valid_email(email):
    return isinstance(email, str) and len(email) <= 254 and re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", email
    ) is not None


def password_digest(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 600_000)


def stored_password_matches(candidate, salt_hex, hash_hex):
    if not isinstance(candidate, str) or not salt_hex or not hash_hex:
        return False
    try:
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
    except ValueError:
        return False
    return hmac.compare_digest(password_digest(candidate, salt), expected)


def valid_password(password):
    return isinstance(password, str) and 8 <= len(password) <= 256


def valid_upi_id(value):
    return isinstance(value, str) and re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}@[A-Za-z][A-Za-z0-9.-]{1,62}", value
    ) is not None


def month_anniversary(day, months):
    month_index = day.month - 1 + months
    year = day.year + month_index // 12
    month = month_index % 12 + 1
    return day.replace(year=year, month=month, day=min(day.day, calendar.monthrange(year, month)[1]))


def qs(query, key, default=""):
    return (query.get(key) or [default])[0]


def make_qr_svg(data):
    """Render arbitrary text/URI data as a UTF-8 SVG QR code."""
    qr = qrcode.QRCode(box_size=8, border=4, error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(data)
    qr.make(fit=True)
    image = qr.make_image(image_factory=SvgPathImage)
    output = io.BytesIO()
    image.save(output)
    return output.getvalue()


def apply_private_permissions(path, is_dir=False):
    """Restrict local data/log files to owner-only on POSIX platforms."""
    if os.name == "nt":
        return
    try:
        os.chmod(path, 0o700 if is_dir else 0o600)
    except OSError:
        pass


def generate_recovery_key():
    """Generate a 16-character one-time recovery key grouped as XXXX-XXXX-XXXX-XXXX."""
    raw = "".join(secrets.choice(RECOVERY_ALPHABET) for _ in range(16))
    return "-".join(raw[i:i + 4] for i in range(0, 16, 4))


def normalize_recovery_key(value):
    if not isinstance(value, str):
        return ""
    return re.sub(r"[\s-]+", "", value).upper()
