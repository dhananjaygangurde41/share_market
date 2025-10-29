from flask import Flask, render_template, request, jsonify
from stock_scanner import StockScanner
from backtester import Backtester, ema_crossover_strategy  # Import your backtesting components

app = Flask(__name__)

nifty50_stocks = [
    'RELIANCE', 'TCS', 'HDFCBANK', 'INFY', 'ICICIBANK',
    'HINDUNILVR', 'ITC', 'SBIN', 'BHARTIARTL', 'KOTAKBANK'
]

@app.route('/')
def scan_index():
    scanner = StockScanner(nifty50_stocks)
    results = scanner.scan_all_stocks()
    return render_template('scanner.html', results=results)

@app.route('/backtest', methods=['GET', 'POST'])
def run_backtest():
    report = None
    error = None
    symbol = None

    if request.method == 'POST':
        symbol = request.form['symbol'].strip().upper()
        scanner = StockScanner([symbol])
        df = scanner.fetch_stock_data(symbol, days=365)
        entry, exit = ema_crossover_strategy(df)
        bt = Backtester(initial_capital=10000)
        report = bt.run_strategy(df, entry, exit, position_size=0.1)
        if 'error' in report:
            error = report['error']

    return render_template('backtest.html', report=report, error=error, symbol=symbol)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8000)
