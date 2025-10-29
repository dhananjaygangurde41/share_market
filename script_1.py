
# Create Dockerfile for the trading scanner
dockerfile_content = '''FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY stock_scanner.py .
COPY config.json .

# Create volume for results
VOLUME ["/app/results"]

# Run scanner
CMD ["python", "stock_scanner.py"]
'''

# Create requirements.txt
requirements_content = '''pandas==2.1.0
numpy==1.24.3
requests==2.31.0
yfinance==0.2.28
ta==0.11.0
redis==5.0.0
schedule==1.2.0
python-dotenv==1.0.0
'''

# Create docker-compose.yml for complete setup
docker_compose_content = '''version: '3.8'

services:
  scanner:
    build: .
    container_name: stock_scanner
    environment:
      - TZ=Asia/Kolkata
      - SCAN_INTERVAL=300  # Scan every 5 minutes
    volumes:
      - ./results:/app/results
      - ./config.json:/app/config.json
    networks:
      - trading_network
    restart: unless-stopped
  
  redis:
    image: redis:7-alpine
    container_name: trading_redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    networks:
      - trading_network
    restart: unless-stopped
  
  postgres:
    image: postgres:15-alpine
    container_name: trading_db
    environment:
      POSTGRES_DB: trading_data
      POSTGRES_USER: trader
      POSTGRES_PASSWORD: change_this_password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - trading_network
    restart: unless-stopped

networks:
  trading_network:
    driver: bridge

volumes:
  redis_data:
  postgres_data:
'''

# Create configuration file
config_content = '''{
  "watchlist": {
    "nifty50": [
      "RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK",
      "HINDUNILVR", "ITC", "SBIN", "BHARTIARTL", "KOTAKBANK",
      "LT", "AXISBANK", "ASIANPAINT", "MARUTI", "TITAN",
      "SUNPHARMA", "ULTRACEMCO", "NESTLEIND", "BAJFINANCE", "WIPRO",
      "HCLTECH", "TECHM", "POWERGRID", "NTPC", "M&M"
    ],
    "banknifty": [
      "HDFCBANK", "ICICIBANK", "SBIN", "KOTAKBANK", "AXISBANK",
      "INDUSINDBK", "BANKBARODA", "AUBANK", "BANDHANBNK", "FEDERALBNK"
    ],
    "custom": []
  },
  "indicators": {
    "ema_periods": [9, 21, 50, 200],
    "rsi_period": 14,
    "rsi_oversold": 30,
    "rsi_overbought": 70,
    "bb_period": 20,
    "bb_std_dev": 2,
    "atr_period": 14
  },
  "filters": {
    "min_volume": 100000,
    "min_price": 10,
    "max_price": 50000,
    "liquid_stocks_only": true
  },
  "alerts": {
    "enable_telegram": false,
    "telegram_bot_token": "YOUR_BOT_TOKEN",
    "telegram_chat_id": "YOUR_CHAT_ID",
    "enable_email": false,
    "email_to": "your_email@example.com"
  },
  "data_source": {
    "provider": "yfinance",
    "nse_suffix": ".NS",
    "bse_suffix": ".BO",
    "preferred_exchange": "NSE"
  },
  "scanning": {
    "interval_seconds": 300,
    "trading_hours_only": true,
    "market_open": "09:15",
    "market_close": "15:30"
  }
}
'''

# Save all files
with open('Dockerfile', 'w') as f:
    f.write(dockerfile_content)

with open('requirements.txt', 'w') as f:
    f.write(requirements_content)

with open('docker-compose.yml', 'w') as f:
    f.write(docker_compose_content)

with open('config.json', 'w') as f:
    f.write(config_content)

print("✓ Docker setup files created:")
print("  - Dockerfile")
print("  - docker-compose.yml")
print("  - requirements.txt")
print("  - config.json")
print("\n" + "="*60)
