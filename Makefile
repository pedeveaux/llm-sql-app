# Start the application in development mode
dev:
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --reload-dir app

# Stop the application gracefully
stop:
	pkill -INT -f "uvicorn app.main:app"

seed:
	python app/db/seed_data.py