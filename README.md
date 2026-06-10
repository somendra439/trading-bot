# Trading Bot — Binance Futures Testnet

A lightweight Python CLI application to place orders on Binance Futures Testnet (USDT-M). Built as part of a Python Developer application task.

---

## Features

- Place **Market** and **Limit** orders on Binance Futures Testnet
- Bonus: **Stop-Market** order support
- Supports both **BUY** and **SELL** sides
- Clean CLI using `argparse` with input validation
- Structured code: separate client, order logic, and validation layers
- Logging to file (`logs/`) and console
- `.env`-based credential management (no hardcoded keys)

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper
│   ├── orders.py          # Order placement logic
│   ├── validators.py      # Input validation
│   └── logging_config.py  # Logger setup
├── cli.py                 # CLI entry point
├── .env.example           # Sample environment file
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/trading-bot.git
cd trading-bot
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API credentials

Copy the example env file and fill in your Binance Futures Testnet API keys:

```bash
cp .env.example .env
```

Edit `.env`:

```
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
```

Get your keys from: https://testnet.binancefuture.com

---

## How to Run

### Market Order (BUY)

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Market Order (SELL)

```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

### Limit Order (BUY)

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000
```

### Limit Order (SELL)

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 100000
```

### Stop-Market Order (Bonus)

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 95000
```

---

## Sample Output

```
==================================================
  ORDER REQUEST
==================================================
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001
==================================================

==================================================
  ORDER RESPONSE
==================================================
  Order ID     : 3275552052
  Status       : FILLED
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Orig Qty     : 0.001
  Executed Qty : 0.001
  Avg Price    : 96430.50
==================================================
  SUCCESS: Order placed on Binance Futures Testnet!
```

---

## Logging

Logs are saved to `logs/trading_bot_YYYYMMDD.log`. Each log includes:
- Timestamps on all entries
- Full request parameters (DEBUG level)
- API responses (DEBUG level)
- Order summaries and results (INFO level)
- Errors and exceptions (ERROR level)

---

## Assumptions

- Only **USDT-M** perpetual futures are targeted (not coin-margined).
- `timeInForce` defaults to `GTC` (Good Till Cancelled) for Limit orders.
- Testnet base URL is hardcoded as `https://testnet.binancefuture.com` — no real funds are used.
- Quantity precision is passed as entered; Binance will reject if it violates the symbol's step size rules.

---

## Requirements

- Python 3.10+
- Binance Futures Testnet account
