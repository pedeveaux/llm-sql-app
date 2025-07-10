import pytest
from app.services.llm_service import LLMService
from app.services.db_service import DatabaseService


@pytest.fixture(autouse=True)
def clear_env(monkeypatch):
    # Clear environment variables before each test
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.delenv("GROQ_MODEL", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("TOGETHER_MODEL", raising=False)
    monkeypatch.delenv("TOGETHER_API_KEY", raising=False)
    monkeypatch.delenv("LLM_TEMPERATURE", raising=False)


def test_llmservice_groq(mocker):
    mock_model = mocker.MagicMock()
    mock_model.return_value.content = "groq response"
    mocker.patch("app.services.llm_service.ChatGroq", return_value=mock_model)
    service = LLMService(provider="groq")
    result = service.ask("Hi!")
    assert result == "groq response"


def test_llmservice_together(mocker):
    mock_model = mocker.MagicMock()
    mock_model.return_value.content = "together response"
    mocker.patch("app.services.llm_service.TogetherOpenAI", return_value=mock_model)
    service = LLMService(provider="together")
    result = service.ask("Hey!")
    assert result == "together response"


def test_llmservice_env_default(monkeypatch, mocker):
    mock_model = mocker.MagicMock()
    mock_model.return_value.content = "SELECT * FROM users;"
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    mocker.patch("app.services.llm_service.ChatGroq", return_value=mock_model)
    service = LLMService()
    result = service.ask("Default?")
    assert result == "SELECT * FROM users;"


def test_execute_query_returns_results(mocker):
    # Mock the connection and cursor
    mock_conn = mocker.MagicMock()
    mock_cursor = mocker.MagicMock()
    mock_cursor.fetchall.return_value = [{"id": 1, "name": "Alice"}]
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor

    # Patch psycopg2.connect to return our mock connection
    mocker.patch("app.services.db_service.connect", return_value=mock_conn)

    db = DatabaseService()
    sql = "SELECT * FROM customers;"
    result = db.execute_query(sql)

    mock_conn.cursor.assert_called_once()
    mock_cursor.execute.assert_called_once_with(sql)
    assert result == [{"id": 1, "name": "Alice"}]


def test_execute_query_empty_result(mocker):
    mock_conn = mocker.MagicMock()
    mock_cursor = mocker.MagicMock()
    mock_cursor.fetchall.return_value = []
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor

    mocker.patch("app.services.db_service.connect", return_value=mock_conn)

    db = DatabaseService()
    sql = "SELECT * FROM customers WHERE id = -1;"
    result = db.execute_query(sql)

    assert result == []
