# Indian Stock Market Scanner & Trading System

Complete algorithmic trading system for NSE/BSE with technical analysis, backtesting, and automated execution.

## Features

✅ **Technical Indicators**
- EMA (9, 21, 50, 200)
- Bollinger Bands
- VWAP
- RSI
- ATR

✅ **Stock Scanner**
- Real-time scanning of Nifty 50 stocks
- Custom watchlists
- Multiple signal generation
- CSV export

✅ **Backtesting Engine**
- Test strategies on historical data
- Comprehensive performance metrics
- Risk analysis (drawdown, profit factor)

✅ **Dhan Broker Integration**
- Live order placement
- Position tracking
- Risk management (2% per trade)
- Automated trading

✅ **Containerized Deployment**
- Docker & Docker Compose
- Redis for caching
- PostgreSQL for data storage
- Easy scaling

## Quick Start

### 1. Clone and Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Configure your settings
nano config.json
```

### 2. Run Scanner
```bash
# Simple run
python stock_scanner.py

# Or with Docker
docker-compose up -d
```

### 3. Backtest Strategy
```python
from backtester import Backtester, ema_crossover_strategy
from stock_scanner import StockScanner

# Load data
scanner = StockScanner(['RELIANCE'])
df = scanner.fetch_stock_data('RELIANCE', days=365)

# Generate signals
entry, exit = ema_crossover_strategy(df)

# Run backtest
bt = Backtester(initial_capital=100000)
results = bt.run_strategy(df, entry, exit, position_size=0.1)

print(f"ROI: {results['summary']['roi']}%")
print(f"Win Rate: {results['trades']['win_rate']}%")
```

### 4. Live Trading (Paper Trade First!)
```python
from dhan_integration import DhanAPI, AutoTrader

# Initialize
dhan = DhanAPI(client_id='YOUR_ID', access_token='YOUR_TOKEN')
trader = AutoTrader(dhan, risk_per_trade=0.02)

# Execute signal
signal = {
    'symbol': 'RELIANCE',
    'action': 'BUY',
    'price': 2500,
    'stop_loss': 2450
}
trader.execute_signal(signal)
```

## Configuration

Edit `config.json` to customize:
- Watchlists (Nifty 50, BankNifty, custom)
- Indicator parameters
- Scanning intervals
- Alert settings (Telegram, Email)

## Risk Warning

⚠️ **IMPORTANT**: 
- This is for educational purposes
- Always paper trade first
- Never risk more than 2% per trade
- Past performance ≠ future results
- Trading involves risk of loss

## Project Structure

```
.
├── stock_scanner.py       # Main scanner with indicators
├── backtester.py          # Backtesting engine
├── dhan_integration.py    # Broker API integration
├── config.json            # Configuration file
├── docker-compose.yml     # Container orchestration
├── Dockerfile             # Container definition
└── requirements.txt       # Python dependencies
```

## Next Steps

1. **Enhance Data Source**: Integrate NSE API or paid data provider
2. **Add More Strategies**: MACD, Supertrend, Ichimoku
3. **Machine Learning**: Price prediction models
4. **Options Analytics**: Greeks calculation, IV analysis
5. **Risk Management**: Portfolio heat map, correlation analysis

## Support

For issues or questions:
- Test thoroughly before live trading
- Use paper trading accounts first
- Start with small position sizes

---
Built for Indian markets (NSE/BSE) with ₹5,000+ capital
