# Binance Futures Testnet Trading Bot

A clean, production-structured Python CLI for placing orders on the Binance Futures Testnet (USDT-M).

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance API client wrapper (signing, requests)
│   ├── orders.py          # Order placement logic & response formatting
│   ├── validators.py      # Input validation layer
│   └── logging_config.py  # Structured logging to file + console
├── cli.py                 # CLI entry point (argparse)
├── logs/                  # Auto-created; daily log files written here
├── README.md
└── requirements.txt
```

---

## Setup

### 1. Get Testnet Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with your GitHub account
3. Navigate to **API Key** section and generate a key pair
4. Copy your **API Key** and **Secret Key**

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Environment Variables

```bash
# Linux / macOS
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"

# Windows (PowerShell)
$env:BINANCE_API_KEY = "your_api_key_here"
$env:BINANCE_API_SECRET = "your_api_secret_here"
```

---

## Running the Bot

```
python cli.py --symbol <SYMBOL> --side <BUY|SELL> --type <MARKET|LIMIT|STOP_MARKET> --quantity <QTY> [--price <PRICE>] [--stop-price <STOP_PRICE>]
```

### Examples

**Market BUY — buy 0.001 BTC at market price:**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Limit SELL — sell 0.01 ETH at $2,250:**
```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 2250
```

**Stop-Market BUY — trigger buy when BTC hits $65,000:**
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 65000
```

---

## Sample Output

```
╔══════════════════════════════════════════╗
║   Binance Futures Testnet Trading Bot    ║
║   USDT-M Perpetual Futures               ║
╚══════════════════════════════════════════╝

── Order Request Summary ──────────────────────
  Symbol    : BTCUSDT
  Side      : BUY
  Type      : MARKET
  Quantity  : 0.001
────────────────────────────────────────────────

──────────────────────────────────────────────────
  ORDER PLACED SUCCESSFULLY
──────────────────────────────────────────────────
  Order ID     : 4751839201
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Status       : FILLED
  Quantity     : 0.001
  Executed Qty : 0.001
  Avg Price    : 42318.50
  Price        : 0
  Time In Force: GTC
──────────────────────────────────────────────────

✓ Order submitted successfully.
```

---

## Logging

Logs are written to `logs/trading_bot_YYYYMMDD.log` automatically.

- **DEBUG**: Full request params and raw API response bodies
- **INFO**: Order placements, CLI lifecycle events
- **ERROR**: Validation failures, API errors, network issues

Console output only shows `WARNING` and above to keep it clean.

---

## Assumptions

- Only USDT-M Perpetual Futures are supported (symbols must end in `USDT`)
- Testnet base URL is hardcoded: `https://testnet.binancefuture.com`
- No external libraries beyond `requests` are used — no `python-binance` dependency
- Credentials must be provided via environment variables (not CLI flags, for security)
- LIMIT orders default to `timeInForce=GTC` (Good Till Cancelled)
- STOP_MARKET uses Binance's native stop-market order type (bonus feature)

---

## Error Handling

| Scenario | Behavior |
|---|---|
| Invalid symbol format | Validation error before any API call |
| Missing price for LIMIT | Validation error with helpful message |
| Invalid quantity (≤0 or non-numeric) | Validation error |
| Binance API error (e.g. -2010 insufficient balance) | Displays error code + message |
| Network timeout / connection failure | Graceful error message |
| Unexpected exceptions | Logged with full traceback; user sees clean message |

Exit codes: `0` success, `1` unexpected error, `2` validation error, `3` API error, `4` network error
