FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt . 
RUN pip install --no-cache-dir -r requirements.txt

# Copy application and templates
COPY stock_scanner.py .
COPY app.py .
COPY config.json .
COPY backtester.py .
COPY templates/ ./templates/

# (Optional) Copy any static files if you have /static
# COPY static/ ./static/

# Expose the Flask web port
EXPOSE 8000

# Default command to run Flask app
CMD ["python", "app.py"]
