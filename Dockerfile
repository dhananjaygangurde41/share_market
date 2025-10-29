FROM python:3.11-slim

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
