# Widget Analytics App

This is a web application that lets you ask business questions about your widget sales data using natural language. The app uses an LLM (Large Language Model) to generate SQL queries, executes them against a PostgreSQL database, and displays the results in a user-friendly table.

## Features
- Ask questions about customers, orders, products, and shipments
- Automatic SQL generation using LLMs (OpenAI, Groq, Together)
- Results displayed in a modern, responsive UI
- Syntax-highlighted SQL output
- Error handling and logging in JSON format

## Tech Stack
- Python 3.13
- FastAPI
- Jinja2 templates
- PostgreSQL
- LangChain (LLM integration)
- Loguru (logging)
- HTMX (dynamic UI updates)
- Docker & Dev Containers

## Getting Started

### Prerequisites
- Docker & Docker Compose
- Python 3.13 (for local development)

### Setup
1. Clone the repository:
   ```bash
   git clone <repo-url>
   cd <repo-directory>
   ```
2. Copy `template-env.txt` to `.env` and fill in your database and API keys.
3. Build and start the app:
   ```bash
   docker-compose up --build
   ```
4. Seed the database (optional):
   ```bash
   python app/db/seed_data.py
   ```

### Running Locally (without Docker)
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```

## Usage
1. Open your browser and go to `http://localhost:8000`
2. Enter a business question (e.g., "How many customers are in the North region?")
3. View the generated SQL and results table

## Testing
Run unit tests with pytest:
```bash
pytest
```

## Troubleshooting
- **CSS not updating?** Try a hard refresh (`Ctrl+Shift+R`).
- **Database errors?** Ensure your tables exist in the `widgets` schema and your connection settings are correct.
- **LLM errors?** Check your API keys and provider settings in `.env`.

## Contributing
Pull requests and issues are welcome! Please open an issue for major changes.

## License
MIT
