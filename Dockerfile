FROM python:3.12-slim

# System dependencies
RUN apt-get update -y && \
    apt-get install -y --no-install-recommends \
    build-essential \
    ffmpeg \
    curl \
    git && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Python env — critical for Railway logs and Unicode support
ENV PYTHONUNBUFFERED=1 \
    PYTHONIOENCODING=utf-8 \
    LANG=en_US.UTF-8

WORKDIR /app

# Install Python dependencies (cached layer)
COPY requirements.txt ./
RUN pip install --upgrade pip && \
    pip install --no-cache-dir --prefer-binary -r requirements.txt

# Copy project files
COPY . .

# Create runtime directories (ignored in git but needed at runtime)
RUN mkdir -p downloads cache cookies

CMD ["python3", "-m", "AlexaMusic"]
