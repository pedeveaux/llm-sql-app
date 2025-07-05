#!/bin/bash

if [ "$ENVIRONMENT" = "development" ]; then
  echo "Starting in development mode with auto-reload..."
  exec fastapi dev app/main.py --port ${APP_PORT:-8086}
else
  echo "Starting in production mode..."
  exec fastapi run app/main.py 
fi