"""One function that returns a chat model. The rest of the project calls
get_llm() and never cares whether it is Groq, Gemini (both cloud) or Ollama (local).

This is the 'adapter' idea: swap the provider by changing one line in .env.
"""
from langchain_core.language_models.chat_models import BaseChatModel

from app.config import settings


def _require_key(key: str, name: str, url: str) -> None:
    if not key or key.startswith("paste_") or key.startswith("gsk_paste"):
        raise RuntimeError(f"{name} is missing. Create one at {url} and put it in your .env file.")


def get_llm(temperature: float = 0.0) -> BaseChatModel:
    provider = settings.llm_provider

    if provider == "gemini":
        _require_key(settings.gemini_api_key, "GEMINI_API_KEY", "https://aistudio.google.com/apikey")
        from langchain_google_genai import ChatGoogleGenerativeAI

        extra = {}
        # Gemini 3+ models "think" before answering; thinking tokens use your
        # free quota, so keep it low. (Gemini 2.x models don't take this setting.)
        if not settings.gemini_model.startswith("gemini-2"):
            extra["thinking_level"] = "low"

        return ChatGoogleGenerativeAI(
            model=settings.gemini_model,
            api_key=settings.gemini_api_key,
            temperature=temperature,   # 0 = same question -> (almost) same answer
            max_retries=2,             # auto-retry on temporary errors such as 429
            timeout=60,
            **extra,
        )

    if provider == "groq":
        _require_key(settings.groq_api_key, "GROQ_API_KEY", "https://console.groq.com/keys")
        from langchain_groq import ChatGroq

        return ChatGroq(
            model=settings.groq_model,
            api_key=settings.groq_api_key,
            temperature=temperature,
            max_retries=2,
            timeout=60,
            reasoning_effort="low",    # gpt-oss thinking tokens count against free limits
        )

    if provider == "ollama":
        # Optional local fallback: pip install langchain-ollama
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=settings.ollama_model,
            base_url=settings.ollama_base_url,
            temperature=temperature,
        )

    raise ValueError(f"Unknown LLM_PROVIDER '{provider}'. Use 'groq', 'gemini' or 'ollama'.")
