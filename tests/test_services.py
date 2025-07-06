import pytest
from app.services.llm_service import LLMService

@pytest.fixture(autouse=True)
def clear_env(monkeypatch):
    # Clear environment variables before each test
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_MODEL", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("TOGETHER_MODEL", raising=False)
    monkeypatch.delenv("TOGETHER_API_KEY", raising=False)
    monkeypatch.delenv("LLM_TEMPERATURE", raising=False)

def test_llmservice_openai(mocker):
    mock_model = mocker.MagicMock()
    mock_model.return_value.content = "openai response"
    mocker.patch("app.services.llm_service.ChatOpenAI", return_value=mock_model)
    service = LLMService(provider="openai")
    result = service.ask("Hello?")
    assert result == "openai response"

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
    mock_model.return_value.content = "default response"
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    mocker.patch("app.services.llm_service.ChatOpenAI", return_value=mock_model)
    service = LLMService()
    result = service.ask("Default?")
    assert result == "default response"