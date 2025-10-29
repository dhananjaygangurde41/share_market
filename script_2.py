
# Create backtesting module
backtesting_code = '''"""
Backtesting Engine for Trading Strategies
Test your strategies on historical data before live trading
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import json

class Backtester:
    """Backtest trading strategies on historical data"""
    
    def __init__(self, initial_capital: float = 100000):
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.positions = []
        self.closed_trades = []
        self.equity_curve = []
        
    def run_strategy(self, df: pd.DataFrame, entry_signals: pd.Series, 
                     exit_signals: pd.Series, position_size: float = 0.1) -> Dict:
        """
        Run backtest with entry and exit signals
        
        Args:
            df: DataFrame with OHLCV data
            entry_signals: Boolean series (True = buy signal)
            exit_signals: Boolean series (True = sell signal)
            position_size: Fraction of capital to use per trade
        """
        in_position = False
        entry_price = 0
        entry_date = None
        
        for i in range(len(df)):
            current_price = df['close'].iloc[i]
            current_date = df.index[i] if hasattr(df.index, '__getitem__') else df['date'].iloc[i]
            
            # Check for entry signal
            if not in_position and entry_signals.iloc[i]:
                entry_price = current_price
                entry_date = current_date
                in_position = True
                
                # Calculate position size
                shares = int((self.capital * position_size) / entry_price)
                self.positions.append({
                    'entry_date': entry_date,
                    'entry_price': entry_price,
                    'shares': shares,
                    'capital_used': shares * entry_price
                })
            
            # Check for exit signal
            elif in_position and exit_signals.iloc[i]:
                exit_price = current_price
                exit_date = current_date
                
                # Calculate P&L
                position = self.positions[-1]
                shares = position['shares']
                pnl = (exit_price - entry_price) * shares
                pnl_percent = ((exit_price - entry_price) / entry_price) * 100
                
                self.closed_trades.append({
                    'entry_date': entry_date,
                    'exit_date': exit_date,
                    'entry_price': entry_price,
                    'exit_price': exit_price,
                    'shares': shares,
                    'pnl': pnl,
                    'pnl_percent': pnl_percent,
                    'holding_days': (exit_date - entry_date).days if hasattr(exit_date - entry_date, 'days') else 1
                })
                
                self.capital += pnl
                in_position = False
            
            # Track equity curve
            if in_position:
                unrealized_pnl = (current_price - entry_price) * self.positions[-1]['shares']
                self.equity_curve.append(self.capital + unrealized_pnl)
            else:
                self.equity_curve.append(self.capital)
        
        return self.generate_report()
    
    def generate_report(self) -> Dict:
        """Generate comprehensive backtest report"""
        if not self.closed_trades:
            return {'error': 'No trades executed'}
        
        trades_df = pd.DataFrame(self.closed_trades)
        
        # Calculate metrics
        total_trades = len(self.closed_trades)
        winning_trades = len(trades_df[trades_df['pnl'] > 0])
        losing_trades = len(trades_df[trades_df['pnl'] < 0])
        win_rate = (winning_trades / total_trades) * 100
        
        total_pnl = trades_df['pnl'].sum()
        avg_win = trades_df[trades_df['pnl'] > 0]['pnl'].mean() if winning_trades > 0 else 0
        avg_loss = trades_df[trades_df['pnl'] < 0]['pnl'].mean() if losing_trades > 0 else 0
        
        largest_win = trades_df['pnl'].max()
        largest_loss = trades_df['pnl'].min()
        
        avg_holding_days = trades_df['holding_days'].mean()
        
        # Risk metrics
        profit_factor = abs(avg_win * winning_trades / (avg_loss * losing_trades)) if losing_trades > 0 else float('inf')
        
        equity_series = pd.Series(self.equity_curve)
        peak = equity_series.expanding(min_periods=1).max()
        drawdown = (equity_series - peak) / peak
        max_drawdown = drawdown.min() * 100
        
        roi = ((self.capital - self.initial_capital) / self.initial_capital) * 100
        
        return {
            'summary': {
                'initial_capital': self.initial_capital,
                'final_capital': round(self.capital, 2),
                'total_pnl': round(total_pnl, 2),
                'roi': round(roi, 2),
                'max_drawdown': round(max_drawdown, 2)
            },
            'trades': {
                'total_trades': total_trades,
                'winning_trades': winning_trades,
                'losing_trades': losing_trades,
                'win_rate': round(win_rate, 2)
            },
            'performance': {
                'avg_win': round(avg_win, 2),
                'avg_loss': round(avg_loss, 2),
                'largest_win': round(largest_win, 2),
                'largest_loss': round(largest_loss, 2),
                'profit_factor': round(profit_factor, 2),
                'avg_holding_days': round(avg_holding_days, 2)
            },
            'all_trades': trades_df.to_dict('records')
        }
    
    def export_results(self, filename: str = 'backtest_results.json'):
        """Export backtest results to JSON"""
        report = self.generate_report()
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        print(f"Backtest results saved to {filename}")


# Example strategy: EMA Crossover with RSI filter
def ema_crossover_strategy(df: pd.DataFrame) -> Tuple[pd.Series, pd.Series]:
    """
    Simple EMA crossover strategy with RSI filter
    Entry: EMA 9 crosses above EMA 21 and RSI > 30
    Exit: EMA 9 crosses below EMA 21 or RSI > 70
    """
    from stock_scanner import TechnicalIndicators
    
    ti = TechnicalIndicators()
    ema_9 = ti.calculate_ema(df['close'], 9)
    ema_21 = ti.calculate_ema(df['close'], 21)
    rsi = ti.calculate_rsi(df['close'], 14)
    
    # Entry signals
    bullish_cross = (ema_9 > ema_21) & (ema_9.shift(1) <= ema_21.shift(1))
    rsi_filter = rsi > 30
    entry_signals = bullish_cross & rsi_filter
    
    # Exit signals
    bearish_cross = (ema_9 < ema_21) & (ema_9.shift(1) >= ema_21.shift(1))
    rsi_overbought = rsi > 70
    exit_signals = bearish_cross | rsi_overbought
    
    return entry_signals, exit_signals


if __name__ == "__main__":
    # Example usage
    print("Backtesting Engine Ready")
    print("Use this to test your strategies before live trading!")
'''

# Create Dhan broker integration
dhan_integration = '''"""
Dhan Broker Integration for Live Trading
Connect your scanner to Dhan for automated trading
"""

import requests
import json
from datetime import datetime
from typing import Dict, List

class DhanAPI:
    """Dhan broker API integration"""
    
    def __init__(self, client_id: str, access_token: str):
        self.client_id = client_id
        self.access_token = access_token
        self.base_url = "https://api.dhan.co"
        self.headers = {
            'access-token': access_token,
            'Content-Type': 'application/json'
        }
    
    def get_positions(self) -> List[Dict]:
        """Get current positions"""
        endpoint = f"{self.base_url}/v2/positions"
        response = requests.get(endpoint, headers=self.headers)
        return response.json() if response.status_code == 200 else []
    
    def get_holdings(self) -> List[Dict]:
        """Get holdings"""
        endpoint = f"{self.base_url}/v2/holdings"
        response = requests.get(endpoint, headers=self.headers)
        return response.json() if response.status_code == 200 else []
    
    def get_funds(self) -> Dict:
        """Get available funds"""
        endpoint = f"{self.base_url}/v2/fundlimit"
        response = requests.get(endpoint, headers=self.headers)
        return response.json() if response.status_code == 200 else {}
    
    def place_order(self, symbol: str, quantity: int, order_type: str = 'MARKET',
                   transaction_type: str = 'BUY', product_type: str = 'INTRADAY') -> Dict:
        """
        Place order
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE')
            quantity: Number of shares
            order_type: MARKET, LIMIT
            transaction_type: BUY, SELL
            product_type: INTRADAY, DELIVERY
        """
        endpoint = f"{self.base_url}/v2/orders"
        
        order_data = {
            'dhanClientId': self.client_id,
            'transactionType': transaction_type,
            'exchangeSegment': 'NSE_EQ',
            'productType': product_type,
            'orderType': order_type,
            'validity': 'DAY',
            'tradingSymbol': symbol,
            'securityId': '',  # Get from security master
            'quantity': quantity,
            'disclosedQuantity': 0,
            'price': 0,  # For market orders
            'triggerPrice': 0,
            'afterMarketOrder': False
        }
        
        response = requests.post(endpoint, headers=self.headers, json=order_data)
        return response.json()
    
    def get_order_status(self, order_id: str) -> Dict:
        """Get order status"""
        endpoint = f"{self.base_url}/v2/orders/{order_id}"
        response = requests.get(endpoint, headers=self.headers)
        return response.json() if response.status_code == 200 else {}
    
    def cancel_order(self, order_id: str) -> Dict:
        """Cancel pending order"""
        endpoint = f"{self.base_url}/v2/orders/{order_id}"
        response = requests.delete(endpoint, headers=self.headers)
        return response.json()


class AutoTrader:
    """Automated trading based on scanner signals"""
    
    def __init__(self, dhan_api: DhanAPI, risk_per_trade: float = 0.02):
        self.api = dhan_api
        self.risk_per_trade = risk_per_trade  # 2% risk per trade
        self.active_positions = {}
    
    def calculate_position_size(self, entry_price: float, stop_loss: float) -> int:
        """Calculate position size based on risk management"""
        funds = self.api.get_funds()
        available_capital = funds.get('availabelBalance', 0)
        
        risk_amount = available_capital * self.risk_per_trade
        risk_per_share = abs(entry_price - stop_loss)
        
        if risk_per_share == 0:
            return 0
        
        quantity = int(risk_amount / risk_per_share)
        return quantity
    
    def execute_signal(self, signal: Dict):
        """Execute trading signal from scanner"""
        symbol = signal['symbol']
        action = signal['action']  # BUY or SELL
        price = signal['price']
        stop_loss = signal.get('stop_loss', price * 0.98)
        
        if action == 'BUY':
            quantity = self.calculate_position_size(price, stop_loss)
            
            if quantity > 0:
                order = self.api.place_order(
                    symbol=symbol,
                    quantity=quantity,
                    transaction_type='BUY',
                    product_type='INTRADAY'
                )
                
                print(f"Order placed: {order}")
                
                # Track position
                self.active_positions[symbol] = {
                    'entry_price': price,
                    'quantity': quantity,
                    'stop_loss': stop_loss,
                    'target': price * 1.03,  # 3% target
                    'order_id': order.get('orderId')
                }
        
        elif action == 'SELL':
            if symbol in self.active_positions:
                position = self.active_positions[symbol]
                order = self.api.place_order(
                    symbol=symbol,
                    quantity=position['quantity'],
                    transaction_type='SELL',
                    product_type='INTRADAY'
                )
                print(f"Exit order placed: {order}")
                del self.active_positions[symbol]


# Usage example
if __name__ == "__main__":
    # Initialize Dhan API (use environment variables in production)
    # dhan = DhanAPI(client_id='YOUR_CLIENT_ID', access_token='YOUR_ACCESS_TOKEN')
    # trader = AutoTrader(dhan)
    
    print("Dhan Integration Module Ready")
    print("⚠️ IMPORTANT: Test thoroughly in paper trading before live trading!")
'''

# Save files
with open('backtester.py', 'w') as f:
    f.write(backtesting_code)

with open('dhan_integration.py', 'w') as f:
    f.write(dhan_integration)

# Create README
readme = '''# Indian Stock Market Scanner & Trading System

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
'''

with open('README.md', 'w') as f:
    f.write(readme)

print("\n" + "="*60)
print("COMPLETE TRADING SYSTEM CREATED!")
print("="*60)
print("\nFiles created:")
print("✓ stock_scanner.py - Main scanner with technical indicators")
print("✓ backtester.py - Backtest your strategies")
print("✓ dhan_integration.py - Live trading integration")
print("✓ docker-compose.yml - Container orchestration")
print("✓ config.json - Configuration")
print("✓ README.md - Complete documentation")
print("\n" + "="*60)
print("\nYou now have a complete system with:")
print("1. Technical Analysis Scanner")
print("2. Backtesting Engine")
print("3. Dhan Broker Integration")
print("4. Docker Deployment")
print("5. Risk Management")
print("\n⚠️  Remember: Test thoroughly before live trading!")
