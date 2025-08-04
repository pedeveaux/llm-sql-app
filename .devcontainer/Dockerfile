FROM python:3.13-slim

# Install system packages
RUN apt-get update && apt-get install -y --no-install-recommends\
    make curl gnupg lsb-release \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install application dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the start script into the container
COPY . .

