# Analytics Service Dockerfile
# Assignment: Lines 85-103 (Analytics Service - event consumer)

FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/

# Run Kafka consumer as background service
# Analytics Service is primarily a background consumer, not an API server
CMD ["python", "-m", "app.main"]
