FROM python:3.11-slim

WORKDIR /app

# System dependencies for lxml, faiss, etc.
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libxml2-dev \
    libxslt-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create data directories
RUN mkdir -p data/faiss_index data/exports

EXPOSE 8000

CMD ["python", "run.py"]
