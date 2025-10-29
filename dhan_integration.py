"""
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
