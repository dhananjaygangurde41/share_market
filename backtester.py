"""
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
