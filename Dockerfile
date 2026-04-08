FROM python:3.11-slim

# Install system dependencies for OpenCV
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements first (Docker caches this layer)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application
COPY . .

# Download YOLO model on build (so it's cached in the image)
RUN python3 -c "from ultralytics import YOLO; YOLO('yolo11n.pt')"

# Expose port
EXPOSE 8443

# Generate self-signed SSL cert if not present
RUN mkdir -p certs && \
    (test -f certs/cert.pem || \
    openssl req -x509 -newkey rsa:2048 \
    -keyout certs/key.pem -out certs/cert.pem \
    -days 365 -nodes -subj "/CN=sightline")

CMD ["python3", "server.py"]
