# Path: c:/Users/Saravanan/Downloads/PsyNexus/backend/Dockerfile
FROM python:3.10-slim

# Install system dependencies required by Librosa (libsndfile), OpenCV (libgl1), and Whisper (ffmpeg)
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libsndfile1 \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip "setuptools<70.0.0" wheel
RUN pip install --no-cache-dir -r requirements.txt --no-build-isolation

# Copy backend codebase
COPY backend/ .

EXPOSE 5000

# Use Gunicorn for production-grade concurrency.
# Set workers=1 to prevent Out-Of-Memory crashes on free Render instances (512MB RAM).
# Use shell form for CMD so the $PORT environment variable is properly evaluated.
CMD gunicorn --workers=1 --bind=0.0.0.0:$PORT --timeout=120 run:app
