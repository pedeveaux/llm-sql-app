#!/bin/bash

if [ "$ENVIRONMENT" = "development" ]; then
  echo "Starting in development mode with auto-reload..."
  # Using uvicorn for development with auto-reload and specifying the app directory
  exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --reload-dir app
else
  echo "Starting in production mode..."
  exec fastapi run app/main.py
fi