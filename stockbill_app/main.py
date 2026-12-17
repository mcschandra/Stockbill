"""Command-line startup and optional demo-data initialization."""
import argparse
import os
import ssl
import sys
import threading
import traceback
import webbrowser

from .common import APP_NAME, application_data_dir
from .store import Store
from .web import Server, lan_ip, make_handler


DEMO_ITEMS = [
    # name, category, unit, price, cost, tax %, stock, low-stock alert
    ("NPK 19:19:19 water-soluble fertilizer 1 kg", "Fertilizer", "pack", 420, 340, 5, 35, 8),
    ("Urea fertilizer 45 kg", "Fertilizer", "bag", 270, 240, 5, 20, 5),
    ("DAP fertilizer 50 kg", "Fertilizer", "bag", 1350, 1200, 5, 16, 4),
    ("Organic compost 5 kg", "Fertilizer", "bag", 180, 130, 5, 42, 10),
    ("Micronutrient mixture 1 kg", "Fertilizer", "pack", 260, 195, 5, 28, 6),
    ("Neem-based insecticide 1 L", "Pesticide", "btl", 350, 245, 18, 24, 6),
    ("Imidacloprid 17.8% SL 100 ml", "Pesticide", "btl", 190, 132, 18, 30, 8),
    ("Mancozeb 75% WP 500 g", "Pesticide", "pack", 240, 170, 18, 26, 6),
    ("Glyphosate 41% SL 1 L", "Pesticide", "btl", 520, 390, 18, 18, 5),
]


def seed_demo(store):
    if store.data["products"]:
        return
    for name, cat, unit, price, cost, tax, stock, low in DEMO_ITEMS:
        store.save_product({"name": name, "category": cat, "unit": unit, "price": price, "cost": cost,
                            "tax_rate": tax, "stock": stock, "low_stock": low})
    store.save_customer({"name": "Green Fields Farm", "phone": "9811000001"})
    store.save_customer({"name": "Agri Test Customer", "phone": "9811000002"})

def main():
    ap = argparse.ArgumentParser(description=f"{APP_NAME}: inventory and billing (JSON file storage)")
    ap.add_argument("--data", default=os.path.join(application_data_dir(), "stockbill_data.json"), help="path of the JSON data file")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--host", default="0.0.0.0", help="0.0.0.0 = reachable from phones on your Wi-Fi; 127.0.0.1 = this computer only")
    ap.add_argument("--demo", action="store_true", help="add sample items and customers if the data file is empty")
    ap.add_argument("--no-browser", action="store_true", help="don't open a browser window on start")
    ap.add_argument("--tls-cert", help="TLS certificate file (enables HTTPS and mobile camera scanning)")
    ap.add_argument("--tls-key", help="TLS private key file (required with --tls-cert)")
    args = ap.parse_args()
    if bool(args.tls_cert) != bool(args.tls_key):
        ap.error("--tls-cert and --tls-key must be provided together")

    store = Store(args.data)
    if args.demo:
        seed_demo(store)
    ip = lan_ip() if args.host in ("0.0.0.0", "") else None
    scheme = "https" if args.tls_cert else "http"
    store.info = {
        "data_file": store.path,
        "lan_url": f"{scheme}://{ip}:{args.port}" if ip else None,
        "account_email": store.data["security"].get("account_email", ""),
        "mobile_pin_enabled": bool(store.data["security"]["mobile_pin_hash"]),
        "recovery_key_configured": store.has_recovery_key(),
        "recovery_key_generated_at": store.data["security"].get("recovery_key_generated_at", ""),
    }

    try:
        server = Server((args.host, args.port), make_handler(store))
        if args.tls_cert:
            tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            tls.minimum_version = ssl.TLSVersion.TLSv1_2
            tls.load_cert_chain(args.tls_cert, args.tls_key)
            server.socket = tls.wrap_socket(server.socket, server_side=True)
    except ssl.SSLError as e:
        store.log_activity("technical", "HTTPS startup failed", str(e), 500)
        sys.exit(f"Could not configure HTTPS: {e}")
    except OSError as e:
        store.log_activity("technical", "Server startup failed", str(e), 500)
        sys.exit(f"Could not start on port {args.port}: {e}\nTry another port, e.g.  --port 8080")

    store.log_activity("technical", "Server started", f"Listening on {args.host}:{args.port}", 200)
    local = f"{scheme}://localhost:{args.port}"
    print(f"\n{APP_NAME} is running")
    print(f"  This computer : {local}")
    if store.info["lan_url"]:
        print(f"  Phone/tablet  : {store.info['lan_url']}   (same Wi-Fi)")
    print(f"  Data file     : {store.path}")
    if not store.info["account_email"]:
        print("\n  On first open, create an account with your email and password.")
    if store.info["lan_url"]:
        print("  Mobile billing uses its own PIN. Only share the mobile URL/QR on a trusted Wi-Fi network.")
    print("  Support: Chandra: 9182395594")
    print("\n  Press Ctrl+C to stop.\n")
    if not args.no_browser:
        threading.Timer(0.8, lambda: webbrowser.open(local)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped. Your data is saved.")
    except Exception:
        store.log_activity("technical", "Server stopped unexpectedly", traceback.format_exc(), 500)
        raise
    finally:
        store.log_activity("technical", "Server stopped", "HTTP server closed")
        server.server_close()
