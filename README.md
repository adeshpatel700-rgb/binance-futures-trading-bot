# Binance Futures Trading Bot

A production-quality Python CLI application for placing orders on Binance Futures Testnet (USDT-M).

## Features

- ✅ Place **MARKET** and **LIMIT** orders
- ✅ Support for **BUY** and **SELL** sides
- ✅ **STOP-LIMIT** orders (bonus feature)
- ✅ Input validation with detailed error messages
- ✅ Comprehensive logging to file
- ✅ Clean CLI interface with colored output
- ✅ Structured, reusable code architecture
- ✅ Proper exception handling

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py           # Package initialization
│   ├── client.py             # Binance API client wrapper
│   ├── orders.py             # Order management logic
│   ├── validators.py         # Input validation
│   └── logging_config.py     # Logging configuration
├── cli.py                    # CLI interface (main entry point)
├── requirements.txt          # Python dependencies
├── .env.example              # Example environment file
├── .gitignore               # Git ignore rules
└── README.md                # This file
```

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Binance Futures Testnet account

## Installation

### 1. Navigate to Project Directory

```bash
cd trading_bot
```

### 2. Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Getting Binance Testnet API Keys

### Step 1: Visit Binance Futures Testnet

Go to: [https://testnet.binancefuture.com](https://testnet.binancefuture.com)

### Step 2: Generate API Keys

1. Click on your **email/profile** in the top right
2. Navigate to **API Key** section
3. Click **Generate HMAC_SHA256 Key**
4. Save both the **API Key** and **Secret Key** securely

⚠️ **Important**: 
- These are testnet keys with no real funds
- Never share your API keys
- The secret key is shown only once - save it immediately

### Step 3: Configure Keys

Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env

# Windows PowerShell:
Copy-Item .env.example .env
```

Edit `.env`:

```env
BINANCE_API_KEY=your_actual_testnet_api_key_here
BINANCE_API_SECRET=your_actual_testnet_secret_key_here
```

## Usage

The CLI provides three main commands: `market`, `limit`, and `stop-limit`.

### Market Order

Place a market order (executes immediately at current market price):

```bash
python cli.py market <SYMBOL> <SIDE> <QUANTITY>
```

**Example - Buy BTC:**
```bash
python cli.py market BTCUSDT BUY 0.001
```

**Example - Sell ETH:**
```bash
python cli.py market ETHUSDT SELL 0.01
```

### Limit Order

Place a limit order (executes only at specified price or better):

```bash
python cli.py limit <SYMBOL> <SIDE> <QUANTITY> <PRICE>
```

**Example - Buy BTC at $50,000:**
```bash
python cli.py limit BTCUSDT BUY 0.001 50000
```

**Example - Sell ETH at $3,000:**
```bash
python cli.py limit ETHUSDT SELL 0.01 3000
```

### Stop-Limit Order (Bonus Feature)

Place a stop-limit order (triggers a limit order when stop price is reached):

```bash
python cli.py stop-limit <SYMBOL> <SIDE> <QUANTITY> <PRICE> <STOP_PRICE>
```

**Example - Stop loss for BTC:**
```bash
python cli.py stop-limit BTCUSDT SELL 0.001 49000 49500
```

When BTC reaches $49,500 (stop price), a limit sell order at $49,000 will be placed.

### Help

View available commands:

```bash
python cli.py --help
```

View help for specific command:

```bash
python cli.py market --help
python cli.py limit --help
python cli.py stop-limit --help
```

## Command Reference

| Command | Arguments | Description |
|---------|-----------|-------------|
| `market` | symbol, side, quantity | Place market order |
| `limit` | symbol, side, quantity, price | Place limit order |
| `stop-limit` | symbol, side, quantity, price, stop_price | Place stop-limit order |
| `version` | - | Show version info |

### Parameters

- **symbol**: Trading pair (e.g., BTCUSDT, ETHUSDT)
- **side**: BUY or SELL
- **quantity**: Amount to trade (e.g., 0.001 for BTC)
- **price**: Limit price for execution
- **stop_price**: Trigger price for stop orders

## Example Outputs

### Market Order Example

**Command:**
```bash
python cli.py market BTCUSDT BUY 0.001
```

**Console Output:**
```
═══ Binance Futures Market Order ═══

Order Summary
─────────────────────────
Symbol      BTCUSDT
Side        BUY
Type        MARKET
Quantity    0.001

Placing order...

Order Response
─────────────────────────
Order ID        12345678
Symbol          BTCUSDT
Side            BUY
Type            MARKET
Status          FILLED
Quantity        0.001
Executed Qty    0.001
Avg Price       51234.50
Update Time     1708123456789

╭───────────────────────────────────╮
│ ✓ Order placed and filled         │
│   immediately!                     │
╰───────────────────────────────────╯
```

### Limit Order Example

**Command:**
```bash
python cli.py limit ETHUSDT SELL 0.01 3000
```

**Console Output:**
```
═══ Binance Futures Limit Order ═══

Order Summary
─────────────────────────
Symbol      ETHUSDT
Side        SELL
Type        LIMIT
Quantity    0.01
Price       3000

Placing order...

Order Response
─────────────────────────
Order ID        87654321
Symbol          ETHUSDT
Side            SELL
Type            LIMIT
Status          NEW
Quantity        0.01
Executed Qty    0
Price           3000.00
Time in Force   GTC
Update Time     1708123456789

╭───────────────────────────────────╮
│ ✓ Order placed successfully!      │
╰───────────────────────────────────╯
```

### Stop-Limit Order Example

**Command:**
```bash
python cli.py stop-limit BTCUSDT SELL 0.001 49000 49500
```

**Console Output:**
```
═══ Binance Futures Stop-Limit Order ═══

Order Summary
─────────────────────────
Symbol          BTCUSDT
Side            SELL
Type            STOP_LIMIT
Quantity        0.001
Price           49000
Stop Price      49500

Placing order...

Order Response
─────────────────────────
Order ID        11223344
Symbol          BTCUSDT
Side            SELL
Type            STOP_LIMIT
Status          NEW
Quantity        0.001
Price           49000.00
Stop Price      49500.00
Time in Force   GTC
Update Time     1708123456789

╭───────────────────────────────────╮
│ ✓ Order placed successfully!      │
╰───────────────────────────────────╯
```

## Example Log Output

Logs are automatically saved to `logs/trading_bot_YYYYMMDD.log`.

**Sample Log File (logs/trading_bot_20260216.log):**

```
2026-02-16 15:30:22 | trading_bot | INFO | setup_logging:48 | Logging initialized. Log file: logs/trading_bot_20260216.log
2026-02-16 15:30:22 | trading_bot.client | INFO | __init__:30 | Initializing Binance Futures client...
2026-02-16 15:30:22 | trading_bot.client | INFO | __init__:37 | Using Binance Futures Testnet: https://testnet.binancefuture.com
2026-02-16 15:30:22 | trading_bot.client | DEBUG | _test_connectivity:50 | Testing API connectivity...
2026-02-16 15:30:23 | trading_bot.client | DEBUG | _test_connectivity:52 | Server time: 1739712623456
2026-02-16 15:30:23 | trading_bot.client | INFO | _test_connectivity:53 | API connectivity test successful
2026-02-16 15:30:23 | trading_bot.client | INFO | __init__:42 | Binance Futures client initialized successfully
2026-02-16 15:30:23 | trading_bot.orders | INFO | __init__:22 | OrderManager initialized
2026-02-16 15:30:23 | trading_bot.orders | INFO | place_market_order:33 | Preparing MARKET order: BUY 0.001 BTCUSDT
2026-02-16 15:30:23 | trading_bot.validators | INFO | validate_order:204 | Validating order parameters...
2026-02-16 15:30:23 | trading_bot.validators | DEBUG | validate_symbol:39 | Symbol validated: BTCUSDT
2026-02-16 15:30:23 | trading_bot.validators | DEBUG | validate_side:63 | Side validated: BUY
2026-02-16 15:30:23 | trading_bot.validators | DEBUG | validate_order_type:83 | Order type validated: MARKET
2026-02-16 15:30:23 | trading_bot.validators | DEBUG | validate_quantity:111 | Quantity validated: 0.001 for BTCUSDT
2026-02-16 15:30:23 | trading_bot.validators | INFO | validate_order:214 | All order parameters validated successfully
2026-02-16 15:30:23 | trading_bot.client | INFO | place_order:122 | Placing MARKET BUY order for BTCUSDT
2026-02-16 15:30:23 | trading_bot.client | DEBUG | place_order:123 | Order params: quantity=0.001, price=None, stop_price=None
2026-02-16 15:30:23 | trading_bot.client | DEBUG | place_order:148 | Sending order request with params: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': '0.001'}
2026-02-16 15:30:24 | trading_bot.client | INFO | place_order:153 | Order placed successfully. Order ID: 98765432
2026-02-16 15:30:24 | trading_bot.client | DEBUG | place_order:154 | Full order response: {'orderId': 98765432, 'symbol': 'BTCUSDT', 'status': 'FILLED', 'clientOrderId': 'web_market123', 'price': '0', 'avgPrice': '51567.80', 'origQty': '0.001', 'executedQty': '0.001', 'cumQty': '0.001', 'cumQuote': '51.56780', 'timeInForce': 'GTC', 'type': 'MARKET', 'reduceOnly': False, 'closePosition': False, 'side': 'BUY', 'positionSide': 'BOTH', 'stopPrice': '0', 'workingType': 'CONTRACT_PRICE', 'priceProtect': False, 'origType': 'MARKET', 'updateTime': 1739712624123}
```

## Error Handling

The application handles various error scenarios:

### Invalid Input
```bash
$ python cli.py market BTCUSDT BUY invalid_qty

Validation Error: Invalid quantity 'invalid_qty': must be a valid number
```

### Missing API Keys
```bash
Error: API credentials not found!

Please set your API credentials in a .env file:
  BINANCE_API_KEY=your_api_key
  BINANCE_API_SECRET=your_api_secret
```

### API Errors
```bash
Binance API Error: Invalid symbol (code: -1121)
```

### Network Issues
```bash
Error: Failed to connect to Binance Futures API: Connection timeout
```

## Logging

- **Location**: `logs/trading_bot_YYYYMMDD.log`
- **Format**: Timestamped with module, function, and line number
- **Levels**: DEBUG (file) and INFO (console)
- **Content**: 
  - API requests and responses
  - Validation steps
  - Error details with stack traces
  - Order placement confirmations

## Architecture

### Separation of Concerns

1. **client.py**: Low-level API communication
2. **orders.py**: Business logic for order management
3. **validators.py**: Input validation rules
4. **logging_config.py**: Centralized logging setup
5. **cli.py**: User interface layer

### Design Principles

- ✅ Single Responsibility Principle
- ✅ Dependency Injection
- ✅ Comprehensive error handling
- ✅ Detailed logging at all levels
- ✅ Type hints for clarity
- ✅ Docstrings for all public functions
- ✅ No hardcoded values

## Security Best Practices

1. **Never commit `.env` file** - it contains your API keys
2. **Use `.gitignore`** - already configured to exclude sensitive files
3. **Testnet only** - this app is for testnet, never use mainnet keys
4. **Environment variables** - keys loaded from environment, not code
5. **Log sanitization** - sensitive data is not logged

## Assumptions

1. **Testnet Environment**: This application is designed exclusively for Binance Futures Testnet
2. **USDT-M Futures**: Targets USDT-margined futures contracts
3. **Active Symbols**: Assumes trading pairs like BTCUSDT, ETHUSDT are active
4. **Sufficient Balance**: Assumes testnet account has adequate balance
5. **Network Connectivity**: Requires stable internet connection
6. **Python 3.8+**: Modern Python features are used
7. **Decimal Precision**: Quantities and prices limited to 8 decimal places

## Troubleshooting

### "API credentials not found"
- Ensure `.env` file exists in project root
- Verify API keys are correctly set in `.env`
- Check for typos in variable names

### "Symbol not found"
- Verify symbol is available on Futures Testnet
- Use format: BTCUSDT (no spaces, all caps)
- Check Binance documentation for available pairs

### "Insufficient balance"
- Log into [Binance Futures Testnet](https://testnet.binancefuture.com)
- Request testnet funds from the faucet

### "Connection timeout"
- Check internet connectivity
- Verify testnet is operational
- Review firewall/proxy settings

## Testing

### Test Market Order
```bash
python cli.py market BTCUSDT BUY 0.001
```

### Test Limit Order
```bash
python cli.py limit ETHUSDT SELL 0.01 3000
```

### Test Stop-Limit Order
```bash
python cli.py stop-limit BTCUSDT SELL 0.001 49000 49500
```

### Verify Logs
```bash
# Windows
type logs\trading_bot_20260216.log

# Linux/Mac
cat logs/trading_bot_20260216.log
```

## Extending the Application

### Adding New Order Types

1. Add validation in `validators.py`
2. Implement method in `orders.py`
3. Create CLI command in `cli.py`

### Adding New Features

- **Cancel orders**: Implement in `client.py` and expose via CLI
- **Query positions**: Add position management module
- **Risk management**: Add position size calculators
- **WebSocket**: Real-time price feeds

## Dependencies

- **python-binance**: Official Binance API wrapper
- **python-dotenv**: Environment variable management
- **typer**: Modern CLI framework
- **rich**: Beautiful terminal output
- **requests**: HTTP library

## License

This project is provided as-is for educational and testing purposes.

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review Binance Futures API documentation
3. Verify testnet status

## Disclaimer

⚠️ **IMPORTANT**: 
- This application is for **TESTNET ONLY**
- Uses **virtual funds** with no real value
- Not intended for production trading
- No warranty or liability for losses
- Use at your own risk

---

**Happy Testing! 🚀**
