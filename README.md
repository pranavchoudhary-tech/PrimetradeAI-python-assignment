# Binance Futures Testnet Trading Bot

A robust, production-grade, highly extensible Python-based command-line trading terminal designed to interact with the **Binance Futures Testnet (USDT-M)**.

This project was built from scratch following solid Object-Oriented Programming (OOP) and Software Engineering principles, separating API networks, business logic, validation, and presentation layers.

---

## Key Features

1. **Direct REST Client Wrapper (`bot/client.py`)**: Custom-built with cryptographic HMAC-SHA256 signature generation and automatic local-to-server time offset synchronization to prevent desynchronization errors.
2. **Modular Architecture**: Separate packages for Client/API, Order Processing, Input Validation, and dual Console/File Logging.
3. **Robust Input Validation (`bot/validators.py`)**: Checks symbols, numeric bounds, trigger levels, and parameter requirements locally to catch errors before querying the server.
4. **Enhanced CLI UX (Bonus Feature)**: Incorporates two interfaces:
   - **Direct Parameter Flags**: Ideal for automated environments (cron, automation scripts).
   - **Interactive Trading Wizard**: A beautiful menu interface built using `questionary` and `rich` that walks you through configuring and confirming orders live.
5. **Additional Order Type (Bonus Feature)**: Fully supports placing standard **MARKET**, **LIMIT**, and trigger **STOP_MARKET** orders.
6. **Detailed Audit Logs**: Appends trace details of outbound query params, signed endpoints, response structures, and stack traces to `trading_bot.log`.

---

## Directory Structure

```
trading_bot/
│
├── bot/
│   ├── __init__.py
│   ├── client.py          # REST API Client wrapper & HMAC request signing
│   ├── orders.py          # Handles business logic for MARKET, LIMIT, STOP_MARKET orders
│   ├── validators.py      # Input validation parameters (sides, types, quantities, etc.)
│   └── logging_config.py  # Dual Console (Rich) and Rotating File Logger configuration
│
├── cli.py                 # Core CLI entrypoint (Direct Args + Interactive Wizard)
├── requirements.txt       # Dependencies (requests, python-dotenv, questionary, rich)
├── .env.example           # Configuration template file
└── README.md              # Complete setup and execution documentation
```

---

## Setup Instructions

### 1. Prerequisites
- Python 3.9 or higher.
- A Binance Futures Testnet account. If you don't have one, navigate to [Binance Futures Testnet](https://testnet.binancefuture.com/) and register. Obtain your **Testnet API Key** and **API Secret**.

### 2. Install Dependencies
It is highly recommended to isolate dependencies in a virtual environment:

```bash
# Navigate to the project directory
cd trading_bot

# Create a virtual environment
python3 -m venv venv

# Activate the virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows (Command Prompt):
# venv\Scripts\activate.bat

# Install all required libraries
pip install -r requirements.txt
```

### 3. Setup Credentials
Copy the environment template and populate it with your Binance Testnet keys:

```bash
cp .env.example .env
```

Open `.env` in your editor and add your credentials:
```env
BINANCE_API_KEY=your_actual_testnet_api_key_here
BINANCE_API_SECRET=your_actual_testnet_api_secret_here
```

---

## Running Examples

The application runs in two modes:

### Mode A: Interactive Wizard Mode (Default)
If you run the CLI with no parameters, it automatically kicks off an interactive menu walking you through order configuration:

```bash
python cli.py
```

### Mode B: Direct CLI Parameters
You can supply exact parameters for automated operations.

#### 1. Place a MARKET BUY Order
Places a market order to buy 0.002 BTCUSDT:
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002
```

#### 2. Place a LIMIT SELL Order
Places a limit order to sell 0.002 BTCUSDT at a price of 95,000 USD (mandatorily utilizes Good Till Cancel - GTC):
```bash
python cli.py -s BTCUSDT -d SELL -t LIMIT -q 0.002 -p 95000
```

#### 3. Place a STOP_MARKET BUY Order (Bonus Third Order Type)
Places a stop market order to buy 0.002 BTCUSDT when the price triggers at 75,000 USD:
```bash
python cli.py -s BTCUSDT -d BUY -t STOP_MARKET -q 0.002 -sp 75000
```

---

## Logging Behavior

- **Console Output**: Uses the beautiful `rich` layout engine. It yields highly formatted status cards and error panels for instant readability:
  - Success orders print clear summaries including `orderId`, execution status, filled quantities, and fill prices.
  - Failures print detailed rejection details from Binance (HTTP status, error codes, suggestions).
- **Audit File Logging (`trading_bot.log`)**: Appends comprehensive details of the entire request-response lifecycle. This includes:
  - Cryptographic signatures, query strings, server-time synchronization offsets.
  - Raw JSON strings returned by the server.
  - Complete python error exceptions and stack traces.

---

## Assumptions & Design Choices

1. **Direct REST Call Security**: We chose to implement a direct HTTP wrapper (`requests`) with custom SHA256 HMAC encryption rather than loading a pre-built third-party Python-Binance SDK. This provides complete control over signatures, custom API/Network exception grouping, and demonstrates a deep knowledge of custom network request architecture.
2. **Server Time Synchronization**: The client automatically requests `/fapi/v1/time` to calculate the server's time offset relative to the local machine. This guarantees requests never fail with `timestamp is ahead of server time` even if the user's computer clock is out of sync.
3. **Limit Order Rules**: We automatically append `timeInForce=GTC` to LIMIT orders as mandated by the Binance Futures platform requirements.
