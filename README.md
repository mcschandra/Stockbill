# StockBill

StockBill is a lightweight inventory, billing, accounting, and mobile billing application for shops and small businesses. It runs a local web server and serves a responsive browser interface, so it does not require a separate database or subscription service.

The application is written in Python and stores all business data in a JSON file. It also includes:

- A desktop-style browser interface for managing the shop
- A separate, PIN-protected mobile billing page
- Automatic stock tracking and stock adjustment history
- Cash, UPI, card, bank, and other payment methods
- Credit customers, part payments, and monthly simple interest
- Daily, monthly, yearly, and Indian financial-year reporting
- CSV exports and JSON backups
- A Windows one-file executable build

## Features

### Inventory and stock

- Add, edit, archive, restore, or remove products
- Maintain SKU, category, unit, selling price, cost price, tax rate, and opening stock
- Receive low-stock warnings on the dashboard
- Adjust stock with a reason
- Review a product's stock movement history
- Prevent sales when stock is insufficient, or optionally allow negative stock

### Billing

- Create walk-in or customer invoices
- Search products and build a cart
- Use a saved customer or a walk-in customer
- Apply the configured tax and round-off rules
- Record full or partial payments
- Print the invoice from the browser
- Generate a UPI payment QR for the configured UPI ID
- Void an invoice and automatically return sold stock
- Record additional payments against an existing invoice

The default payment methods are **Cash**, **UPI**, **Card**, **Bank**, and **Other**. The mobile billing page accepts **Cash**, **UPI**, and **Credit**.

### Customers and credit accounts

- Store customer name, phone, email, address, and GSTIN
- View outstanding principal and interest for each customer
- Assign credit bills to saved customers
- Record principal and interest payments
- Add a configured monthly simple-interest rate
- Send overdue-bill and invoice links through WhatsApp Web

### Accounts and reports

- Dashboard for today's sales, monthly and yearly sales, bill count, and receivables
- Seven-day sales chart and top-selling items
- Net sales, cost of goods sold, gross profit, and operating profit
- Cash collected and expenses grouped by payment method
- Expense tracking by category, party, reference, method, and notes
- India-style financial-year filters (`April 1` to `March 31`)
- CSV export for invoices and expenses
- JSON backup export

### Desktop and mobile access

- Secure the full application with an email and password
- Create the first account only from the computer running the server
- Configure a separate 4-12 digit mobile PIN
- Generate a LAN/mobile access QR from Settings
- Restrict mobile access to product lookup, customer lookup, and bill creation
- Support camera SKU/barcode scanning on HTTPS with a browser that provides `BarcodeDetector`
- Use search or a keyboard-style scanner when camera scanning is unavailable

## Requirements

### Source installation

- Python 3.8 or newer
- `pip`
- One of the supported browsers used to open the local web interface
- The `qrcode` package:

```text
qrcode>=7.4.2,<9
```

For Windows executable builds, Python 3.8 or newer and PyInstaller are also required.

## Installation

### Windows

Create a virtual environment and install the runtime dependency (or install from `requirements-build.txt` if you also plan to build the executable):

```powershell
cd C:\path\to\Stockbill
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install "qrcode>=7.4.2,<9"
```

Start the application:

```powershell
.venv\Scripts\python.exe stockbill.py
```

The server opens `http://localhost:8000` in the default browser.

### Linux and macOS

```bash
cd /path/to/Stockbill
python3 -m venv .venv
source .venv/bin/activate
python -m pip install "qrcode>=7.4.2,<9"
python stockbill.py
```

Open `http://localhost:8000`.

### Load sample data

To add the built-in fertilizer and pesticide demo records only when the product list is empty:

```bash
python stockbill.py --demo
```

This also creates two example customers:

- Green Fields Farm
- Agri Test Customer

## Command-line options

```text
python stockbill.py [--data PATH] [--port PORT] [--host ADDRESS]
                   [--demo] [--no-browser]
                   [--tls-cert CERT_PATH] [--tls-key KEY_PATH]
```

| Option | Description | Default |
|---|---|---|
| `--data PATH` | JSON data file to use | Platform application data directory |
| `--port PORT` | HTTP or HTTPS server port | `8000` |
| `--host ADDRESS` | Server bind address | `0.0.0.0` |
| `--demo` | Seed sample products and customers if inventory is empty | Disabled |
| `--no-browser` | Do not open the browser automatically | Disabled |
| `--tls-cert PATH` | TLS/SSL certificate file | Disabled |
| `--tls-key PATH` | TLS/SSL private key file | Disabled |

Bind only to the local computer:

```bash
python stockbill.py --host 127.0.0.1
```

Use a different port:

```bash
python stockbill.py --port 8080
```

Use a custom data file:

```bash
python stockbill.py --data /path/to/my-stockbill.json
```

All TLS options must be supplied together:

```bash
python stockbill.py --tls-cert cert.pem --tls-key key.pem
```

HTTPS is recommended on untrusted networks and is required for camera barcode scanning in browser environments that enforce secure-context rules.

## First-time setup

1. Start StockBill.
2. Open `http://localhost:8000`.
3. Enter an email and a password of at least 8 characters.
4. Confirm the password to create the first account.
5. Save or print the one-time recovery key shown after account creation (you can also generate a new one later under **Settings > Account & security**).
6. Open **Settings > Shop details** and enter the shop name, address, phone, GSTIN, currency, invoice prefix, and footer.
7. Open **Settings > Billing & tax** to configure UPI ID, monthly credit interest, round-off, and negative-stock behavior.
8. Add items and customers.
9. Create a bill from the billing screen.

The first account can only be created from the computer running StockBill. Later sign-ins are available to other browsers only after supplying the account credentials.

## Mobile billing

1. Run StockBill with the default `0.0.0.0` host or a reachable local interface.
2. Connect the phone to the same Wi-Fi network as the server computer.
3. Open **Settings > Mobile access** on the main application.
4. Set a 4-12 digit mobile PIN.
5. Scan the displayed **Mobile access** QR code or open the LAN URL shown in the terminal.
6. Enter the mobile PIN to access the billing-only page.

Mobile access supports creating bills, but it does not expose shop settings, accounts, reports, invoice voiding, or payment management APIs.

Use mobile access only on a trusted private network. Plain HTTP does not encrypt credentials or transaction data. Use HTTPS when transmitting data over a network you do not trust.

## Keyboard shortcuts

| Action | Shortcut |
|---|---|
| Navigate to sections | `1`-`6` |
| New bill | `N` |
| New item | `I` |
| New customer | `C` |
| New expense | `E` |
| Save bill | `F2` |
| Clear bill cart | `F3` |
| Save settings | `F4` |
| Pay with Cash | `F5` |
| Pay with UPI | `F6` |
| Pay with Credit | `F7` |
| Log out | `O` |

Additional actions such as print, payment, void, CSV download, and backup download may show contextual shortcuts in the interface.

## Data storage

### Linux and source mode

By default, source execution stores data next to the project:

- `stockbill_data.json`
- `stockbill.log`

If no data file exists, it is created automatically.

### Windows executable mode

The packaged executable stores data in:

```text
%LOCALAPPDATA%\StockBill\
```

Typical files and folders include:

- `stockbill_data.json`: current business data
- `stockbill_data.json.bak`: backup copy from the most recent write
- `backups\`: one dated JSON snapshot per day for up to 30 days
- `stockbill.log`: application and security activity log

The snapshot and `.bak` files are created automatically as data changes.

To use a different location:

```powershell
StockBill.exe --data "D:\Business\StockBill\data.json"
```

## Backups and exports

In the application:

- **Settings > Data & integrations** provides a full JSON backup download, backup restore, and an in-app activity log viewer
- Invoice exports are available as UTF-8 CSV with a BOM for Excel compatibility
- Expense exports are available as CSV
- Daily JSON snapshots are maintained in the `backups` folder

For critical business data, keep offline copies of the JSON backup and verify that it can be restored before deleting or replacing the original data file.

The application refuses to start when the JSON data file contains invalid JSON. It asks the operator to restore from the `.bak` file or a dated backup rather than overwriting corrupted data.

## Building a Windows executable

From the project directory in Windows, run:

```powershell
package_windows.bat
```

The batch file creates `.venv`, installs build dependencies, and runs PyInstaller. It produces:

```text
dist\StockBill.exe
```

The executable is a one-file build and includes the application dependencies. See [BUILDING.md](BUILDING.md) for build details.

## Project structure

```text
Stockbill/
├── .github/workflows/
│   └── ci.yml                   # Automated compile and test workflow
├── stockbill.py                 # Command-line entry point
├── stockbill_app/
│   ├── __init__.py
│   ├── main.py                  # Argument parsing and server startup
│   ├── common.py                # Constants, validation, and shared helpers
│   ├── store.py                 # JSON persistence and business operations
│   ├── web.py                   # Authentication, mobile routes, and HTTP API
│   └── ui.py                    # Embedded desktop and mobile browser pages
├── tests/
│   └── test_stockbill.py        # Unit and HTTP API tests
├── requirements-build.txt       # Runtime plus PyInstaller dependencies
├── package_windows.bat          # Windows executable build script
├── BUILDING.md                  # Windows build instructions
├── stockbill_data.json          # Local business data
└── stockbill.log                # Activity and diagnostic log
```

## Troubleshooting

### Port already in use

Another process is probably using port `8000`. Start StockBill on another port:

```bash
python stockbill.py --port 8080
```

### Phone cannot connect

- Ensure the server is running with `--host 0.0.0.0`
- Ensure the phone and server computer are on the same Wi-Fi
- Use the LAN URL or mobile access QR shown by StockBill
- Allow StockBill/Python through the computer firewall for the selected port
- Do not share mobile access on an untrusted public network

### Camera scanner is unavailable

Camera scanning generally requires HTTPS, a supported browser, and camera permission. Use HTTPS with `--tls-cert` and `--tls-key`, or enter the product SKU in the mobile search field. A keyboard-style scanner should also work.

### Invalid JSON startup error

Stop StockBill and restore a working copy of `stockbill_data.json`. The application documents the `.bak` file and `backups` folder in the startup error. Do not edit or overwrite the JSON file while the server is running.

### Account password forgotten

Click **Forgot password?** on the sign-in screen from the computer running StockBill, then enter your account email, your one-time recovery key, and a new password. Each recovery key works once and is replaced with a new key after use.

If you did not save a recovery key, stop the server, make a data backup, and reset or clear the account security fields in `stockbill_data.json` carefully (password and recovery-key hashes are not reversible).

## Security notes

- Desktop pages require an account session token (12-hour idle expiration)
- Mobile billing requires a separate PIN and issues a mobile session token
- Failed desktop and mobile sign-in attempts are rate-limited per client IP
- Passwords, mobile PINs, and recovery keys are stored as salted PBKDF2 hashes
- Browser sessions are in memory and are lost when the server process restarts
- Plain HTTP sends business data and authentication data without encryption
- Use a private network, bind to `127.0.0.1` when LAN access is unnecessary, and configure HTTPS for remote or untrusted connections
