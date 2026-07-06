# Binance Futures Testnet Trading Bot

A production-ready, modular command-line trading bot for placing Market and Limit orders on the Binance Futures Testnet (USDT-M). This project is designed following Clean Architecture, Solid Principles, proper input validations, logging, error translation, and mock-based automated testing.

## Features

- **Binance Futures Testnet (USDT-M) Integration**: Secure execution in a simulated sandbox environment.
- **Dual execution modes**:
  - **Standard CLI Mode**: Direct parameter-driven order execution with `argparse`.
  - **Interactive CLI Menu**: Fallback shell UI guiding the user step-by-step when no CLI args are supplied (featuring ANSI colors).
- **Strict Validations**: Built-in validations for supported symbols, valid order types, sides, quantities, and price logic before hitting the API.
- **Robust Exception Translation**: Wraps underlying Binance API/network errors into clean custom exceptions.
- **Comprehensive Logging**: Formatted logging to `logs/trading_bot.log` capturing request/response lifecycle, validation errors, and runtime failures.
- **Mocked Automated Testing**: Unit tests utilizing `pytest` to fully test validators, configurations, and API requests without making real network requests.

---

## Folder Structure

```text
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py             # Creates Binance client & routes requests
│   ├── config.py             # Loads and validates env settings
│   ├── exceptions.py         # Defines custom exception classes
│   ├── logging_config.py     # Configures log rotation/format
│   ├── orders.py             # Business logic for orders
│   └── validators.py         # Reusable validation functions
├── logs/                     # Log directory (auto-created)
│   └── trading_bot.log       # Application logs
├── tests/
│   ├── __init__.py
│   ├── test_orders.py        # Config & mocked client tests
│   └── test_validators.py    # Validator-specific tests
├── cli.py                    # Main executable script
├── requirements.txt          # Python dependencies
├── .env.example              # Configuration template
├── .gitignore                # Git exclusion patterns
├── LICENSE                   # MIT License
└── README.md                 # Project documentation
```

---

## Installation & Setup

### 1. Prerequisites
- Python 3.11+
- Git

### 2. Clone the Repository
```bash
git clone https://github.com/your-username/trading_bot.git
cd trading_bot
```

### 3. Create a Virtual Environment (Recommended)
On Windows:
```powershell
python -m venv venv
venv\Scripts\activate
```
On macOS/Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## Configuration

1. Log into your [Binance Futures Testnet](https://testnet.binancefuture.com) account.
2. Generate a new API Key and Secret.
3. Create a `.env` file in the project root based on the template:
   ```bash
   cp .env.example .env
   ```
4. Edit the `.env` file and input your keys:
   ```env
   API_KEY=your_futures_testnet_api_key
   API_SECRET=your_futures_testnet_api_secret
   BINANCE_BASE_URL=https://testnet.binancefuture.com
   ```

---

## Usage Examples

### 1. Standard CLI Mode

You can trigger immediate orders by supplying standard command-line parameters.

#### Market Order:
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.001
```

#### Limit Order (Requires `--price`):
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --qty 0.001 --price 105000
```

### 2. Interactive CLI Mode

If you run the script without any arguments (or with the `-i` / `--interactive` flag), the bot initiates a colored interactive shell guide:
```bash
python cli.py
```
This guides you through:
1. Picking a symbol from the supported list (e.g. `BTCUSDT`, `ETHUSDT`, `SOLUSDT`).
2. Selecting the Order Side (`BUY` or `SELL`).
3. Selecting the Order Type (`MARKET` or `LIMIT`).
4. Supplying Quantity & Price (conditional on order type).
5. Showing a summary box and prompting for confirmation before sending the trade.

---

## Output Formatting

### Successful Market Order Output:
```text
==========================
ORDER REQUEST
=============
Symbol:    BTCUSDT
Side:      BUY
Type:      MARKET
Quantity:  0.001

==========================
ORDER RESPONSE
==============
Order ID:          987654321
Status:            FILLED
Executed Quantity: 0.001
Average Price:     107520.12
Result:            Order placed successfully.
```

### Validation Error Output:
```text
==========================================
ERROR: Validation Error
------------------------------------------
Quantity must be greater than zero.
==========================================
```

---

## Logging

All logs are written to `logs/trading_bot.log` following a clean format: `Timestamp` `Log Level` `Module` `Message`.

Example contents of `logs/trading_bot.log`:
```text
2026-07-06 12:10:05 INFO client Sending MARKET BUY BTCUSDT qty=0.001
2026-07-06 12:10:06 INFO client Response received orderId=12345
2026-07-06 12:10:07 ERROR validators Quantity must be greater than zero
```

---

## Running Tests

To run the automated tests locally (using mocked client requests):
```bash
pytest -v
```

All 16 tests should pass successfully.

---

## Common Errors & Troubleshooting

- **`API Key is missing`**: Ensure you have successfully created a `.env` file containing `API_KEY`, `API_SECRET`, and `BINANCE_BASE_URL` in the project root.
- **`APIError(code=-2008): Invalid Api-Key ID`**: The keys generated for the live Binance site do not work on the Testnet. Make sure your credentials are created inside the [Binance Futures Testnet Console](https://testnet.binancefuture.com).
- **`ValidationError: Symbol is not supported`**: By default, the bot limits trades to a pre-defined subset of highly liquid USD-M symbols (`BTCUSDT`, `ETHUSDT`, `SOLUSDT`, etc.) to prevent user mistakes. Modify `bot/validators.py`'s `SUPPORTED_SYMBOLS` set to expand this list.

---

## Future Improvements

1. **Leverage Configs**: Allow setting trade-specific leverage values dynamically via CLI parameters.
2. **Hedge Mode Integration**: Integrate hedging support using the `positionSide` parameter (`LONG`/`SHORT`).
3. **Database logs**: Save trade summaries to a SQLite database for auditing and offline position tracking.

---

## License

Distributed under the MIT License. See [LICENSE](file:///C:/TradeCLI/LICENSE) for more information.
