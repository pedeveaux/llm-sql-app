import os
from typing import Literal
from langchain_community.chat_models import ChatOpenAI
from langchain_groq import ChatGroq
from langchain_community.chat_models import ChatOpenAI as TogetherOpenAI
from langchain.schema import HumanMessage


class LLMService:
    def __init__(self, provider: Literal["openai", "groq", "together"] = None):
        self.provider = provider or os.getenv("LLM_PROVIDER", "openai").lower()

        match self.provider:
            case "groq":
                self.model = ChatGroq(
                    model_name=os.getenv("GROQ_MODEL", "mixtral-8x7b-32768"),
                    temperature=float(os.getenv("LLM_TEMPERATURE", 0)),
                    groq_api_key=os.getenv("GROQ_API_KEY"),
                )
            case "together":
                self.model = TogetherOpenAI(
                    model_name=os.getenv(
                        "TOGETHER_MODEL",
                        "mistralai/Mixtral-8x7B-Instruct-v0.1",
                    ),
                    openai_api_key=os.getenv("TOGETHER_API_KEY"),
                    base_url="https://api.together.xyz/v1",
                    temperature=float(os.getenv("LLM_TEMPERATURE", 0)),
                )
            case _:
                self.model = ChatOpenAI(
                    model_name=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
                    temperature=float(os.getenv("LLM_TEMPERATURE", 0)),
                    openai_api_key=os.getenv("OPENAI_API_KEY"),
                )

    def ask(self, prompt: str) -> str:
        messages = [HumanMessage(content=prompt)]
        response = self.model(messages)
        return response.content
