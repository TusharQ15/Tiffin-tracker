# 🍱 Tiffin Tracker

An **Operations & Order Management tool** built for small local tiffin businesses in Mumbai to stop losing track of daily deliveries and monthly billing on WhatsApp.

## Why Tiffin Tracker?

Local tiffin services often juggle dozens of daily lunch/dinner orders, address changes, and end-of-month payment tallies across scattered WhatsApp chats. Tiffin Tracker centralizes customer orders, delivery schedules, and order statuses in one simple web dashboard.

## Features

- **Customer & Staff Accounts** — Secure registration and login with password hashing
- **Centralized Order Intake** — Capture meal type, quantity, delivery slot, and Mumbai delivery address without digging through WhatsApp messages
- **Delivery & Order History** — Track every customer's daily orders and fulfillment status
- **Admin Operations Dashboard** — View all customers and daily deliveries in one place, and update order statuses in real time

## Tech Stack

- Python / Flask
- SQLite
- Tailwind CSS (via CDN)

## Quick Start

```bash
# Clone the repo
git clone https://github.com/TusharQ15/Tiffin-tracker.git
cd Tiffin-tracker

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Run the app
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

## Default Admin Login

- **Username:** `admin`
- **Password:** `admin123`

## Project Structure

```
Tiffin-tracker/
├── app.py              # Main application (models, routes, forms)
├── wsgi.py             # WSGI entry point
├── requirements.txt    # Python dependencies
├── templates/          # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── order.html
│   ├── profile.html
│   └── admin.html
└── README.md
```

## License

MIT
