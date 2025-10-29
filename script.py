
# Create a comprehensive stock scanner for Indian markets
# This will include technical indicators: EMA, Bollinger Bands, VWAP, RSI

scanner_code = '''
"""
Indian Stock Market Scanner with Technical Indicators
Supports: NSE/BSE stocks with EMA, Bollinger Bands, VWAP, RSI
Author: Custom Trading Tool
Date: October 2025
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import requests
from typing import Dict, List, Tuple
import time

class TechnicalIndicators:
    """Calculate technical indicators for stock analysis"""
    
    @staticmethod
    def calculate_ema(data: pd.Series, period: int) -> pd.Series:
        """Calculate Exponential Moving Average"""
        return data.ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def calculate_bollinger_bands(data: pd.Series, period: int = 20, std_dev: int = 2) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Calculate Bollinger Bands (Upper, Middle, Lower)"""
        middle_band = data.rolling(window=period).mean()
        std = data.rolling(window=period).std()
        upper_band = middle_band + (std * std_dev)
        lower_band = middle_band - (std * std_dev)
        return upper_band, middle_band, lower_band
    
    @staticmethod
    def calculate_vwap(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series) -> pd.Series:
        """Calculate Volume Weighted Average Price"""
        typical_price = (high + low + close) / 3
        return (typical_price * volume).cumsum() / volume.cumsum()
    
    @staticmethod
    def calculate_rsi(data: pd.Series, period: int = 14) -> pd.Series:
        """Calculate Relative Strength Index"""
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def calculate_atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        """Calculate Average True Range"""
        high_low = high - low
        high_close = np.abs(high - close.shift())
        low_close = np.abs(low - close.shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = np.max(ranges, axis=1)
        atr = pd.Series(true_range).rolling(period).mean()
        return atr


class StockScanner:
    """Main scanner class for identifying trading opportunities"""
    
    def __init__(self, symbols: List[str]):
        self.symbols = symbols
        self.ti = TechnicalIndicators()
        self.scan_results = []
    
    def fetch_stock_data(self, symbol: str, days: int = 100) -> pd.DataFrame:
        """
        Fetch historical stock data
        In production: Connect to NSE API, yfinance, or your broker's API (Dhan)
        For now: Returns sample structure
        """
        # This is a placeholder - you'll need to integrate with actual data source
        # Options: NSE API, yfinance with .NS suffix, or Dhan broker API
        
        print(f"Fetching data for {symbol}...")
        # Sample data structure you'll receive from API
        return pd.DataFrame({
            'date': pd.date_range(end=datetime.now(), periods=days),
            'open': np.random.randn(days).cumsum() + 1000,
            'high': np.random.randn(days).cumsum() + 1010,
            'low': np.random.randn(days).cumsum() + 990,
            'close': np.random.randn(days).cumsum() + 1000,
            'volume': np.random.randint(100000, 10000000, days)
        })
    
    def analyze_stock(self, df: pd.DataFrame, symbol: str) -> Dict:
        """Analyze stock with multiple technical indicators"""
        
        # Calculate indicators
        ema_9 = self.ti.calculate_ema(df['close'], 9)
        ema_21 = self.ti.calculate_ema(df['close'], 21)
        ema_50 = self.ti.calculate_ema(df['close'], 50)
        
        bb_upper, bb_middle, bb_lower = self.ti.calculate_bollinger_bands(df['close'])
        vwap = self.ti.calculate_vwap(df['high'], df['low'], df['close'], df['volume'])
        rsi = self.ti.calculate_rsi(df['close'])
        atr = self.ti.calculate_atr(df['high'], df['low'], df['close'])
        
        # Get latest values
        latest_close = df['close'].iloc[-1]
        latest_ema_9 = ema_9.iloc[-1]
        latest_ema_21 = ema_21.iloc[-1]
        latest_ema_50 = ema_50.iloc[-1]
        latest_vwap = vwap.iloc[-1]
        latest_rsi = rsi.iloc[-1]
        latest_bb_upper = bb_upper.iloc[-1]
        latest_bb_lower = bb_lower.iloc[-1]
        latest_atr = atr.iloc[-1]
        
        # Generate signals
        signals = []
        
        # EMA Crossover Signal
        if ema_9.iloc[-1] > ema_21.iloc[-1] and ema_9.iloc[-2] <= ema_21.iloc[-2]:
            signals.append("EMA 9/21 Bullish Crossover")
        elif ema_9.iloc[-1] < ema_21.iloc[-1] and ema_9.iloc[-2] >= ema_21.iloc[-2]:
            signals.append("EMA 9/21 Bearish Crossover")
        
        # VWAP Signal
        if latest_close > latest_vwap:
            signals.append("Price Above VWAP (Bullish)")
        else:
            signals.append("Price Below VWAP (Bearish)")
        
        # RSI Signal
        if latest_rsi < 30:
            signals.append("RSI Oversold (<30)")
        elif latest_rsi > 70:
            signals.append("RSI Overbought (>70)")
        
        # Bollinger Band Signal
        if latest_close > latest_bb_upper:
            signals.append("Price Above Upper BB (Overbought)")
        elif latest_close < latest_bb_lower:
            signals.append("Price Below Lower BB (Oversold)")
        
        # BB Squeeze Detection
        bb_width = ((latest_bb_upper - latest_bb_lower) / bb_middle.iloc[-1]) * 100
        if bb_width < 5:  # Narrow bands indicate squeeze
            signals.append("Bollinger Squeeze (Breakout Expected)")
        
        return {
            'symbol': symbol,
            'price': round(latest_close, 2),
            'ema_9': round(latest_ema_9, 2),
            'ema_21': round(latest_ema_21, 2),
            'ema_50': round(latest_ema_50, 2),
            'vwap': round(latest_vwap, 2),
            'rsi': round(latest_rsi, 2),
            'bb_upper': round(latest_bb_upper, 2),
            'bb_lower': round(latest_bb_lower, 2),
            'atr': round(latest_atr, 2),
            'signals': signals,
            'signal_strength': len(signals)
        }
    
    def scan_all_stocks(self) -> List[Dict]:
        """Scan all stocks in the watchlist"""
        results = []
        
        for symbol in self.symbols:
            try:
                df = self.fetch_stock_data(symbol)
                analysis = self.analyze_stock(df, symbol)
                results.append(analysis)
            except Exception as e:
                print(f"Error scanning {symbol}: {e}")
        
        # Sort by signal strength (most signals = most interesting)
        results.sort(key=lambda x: x['signal_strength'], reverse=True)
        self.scan_results = results
        return results
    
    def filter_by_criteria(self, min_rsi: float = None, max_rsi: float = None, 
                          price_above_vwap: bool = None) -> List[Dict]:
        """Filter scan results by specific criteria"""
        filtered = self.scan_results
        
        if min_rsi is not None:
            filtered = [r for r in filtered if r['rsi'] >= min_rsi]
        
        if max_rsi is not None:
            filtered = [r for r in filtered if r['rsi'] <= max_rsi]
        
        if price_above_vwap is not None:
            filtered = [r for r in filtered if (r['price'] > r['vwap']) == price_above_vwap]
        
        return filtered
    
    def export_to_csv(self, filename: str = 'scan_results.csv'):
        """Export scan results to CSV"""
        df = pd.DataFrame(self.scan_results)
        df.to_csv(filename, index=False)
        print(f"Results exported to {filename}")


class OptionsScanner:
    """Scanner specifically for Nifty/BankNifty options"""
    
    def __init__(self, index: str = 'NIFTY'):
        self.index = index  # NIFTY or BANKNIFTY
    
    def get_option_chain(self) -> pd.DataFrame:
        """
        Fetch option chain data
        Connect to NSE Option Chain API or broker API
        """
        # Placeholder - integrate with NSE API
        print(f"Fetching {self.index} option chain...")
        return pd.DataFrame()
    
    def find_high_oi_strikes(self) -> Dict:
        """Find strikes with highest open interest (support/resistance)"""
        # This identifies max pain and key support/resistance levels
        pass
    
    def scan_for_iv_percentile(self) -> List[Dict]:
        """Find stocks with high IV percentile for premium selling"""
        pass


# Example Usage
if __name__ == "__main__":
    # NSE Nifty 50 stocks (sample)
    nifty50_stocks = [
        'RELIANCE', 'TCS', 'HDFCBANK', 'INFY', 'ICICIBANK',
        'HINDUNILVR', 'ITC', 'SBIN', 'BHARTIARTL', 'KOTAKBANK',
        'LT', 'AXISBANK', 'ASIANPAINT', 'MARUTI', 'TITAN',
        'SUNPHARMA', 'ULTRACEMCO', 'NESTLEIND', 'BAJFINANCE', 'WIPRO'
    ]
    
    # Initialize scanner
    print("=" * 60)
    print("INDIAN STOCK MARKET SCANNER")
    print("Technical Indicators: EMA, Bollinger Bands, VWAP, RSI, ATR")
    print("=" * 60)
    print()
    
    scanner = StockScanner(nifty50_stocks[:5])  # Test with 5 stocks
    
    # Run scan
    print("Starting scan...")
    results = scanner.scan_all_stocks()
    
    # Display results
    print("\\nSCAN RESULTS:")
    print("-" * 60)
    for result in results:
        print(f"\\n{result['symbol']} | Price: ₹{result['price']} | RSI: {result['rsi']}")
        print(f"EMA9: {result['ema_9']} | VWAP: {result['vwap']}")
        print(f"Signals ({result['signal_strength']}):")
        for signal in result['signals']:
            print(f"  • {signal}")
    
    # Export results
    scanner.export_to_csv('market_scan_' + datetime.now().strftime('%Y%m%d') + '.csv')
    
    print("\\n" + "=" * 60)
    print("Scan complete!")
'''

# Save the scanner code
with open('stock_scanner.py', 'w') as f:
    f.write(scanner_code)

print("✓ Stock scanner code created: stock_scanner.py")
print("\nFile contains:")
print("- TechnicalIndicators class (EMA, Bollinger Bands, VWAP, RSI, ATR)")
print("- StockScanner class (main scanning engine)")
print("- OptionsScanner class (for Nifty/BankNifty options)")
print("- Signal generation logic")
print("- CSV export functionality")
