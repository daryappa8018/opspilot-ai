"""Central place for settings. Every other module imports `settings` from here.

Why: secrets (API keys, JWT) live in .env, not in code. If you ever push to
GitHub, .env is git-ignored, so your keys stay private.
"""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Project root = the folder that contains app/, scripts/, .env
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Read .env into environment variables. Real environment variables win over
# .env values (override=False) - this matters later inside Docker.
load_dotenv(PROJECT_ROOT / ".env", override=False)


@dataclass(frozen=True)
class Settings:
    llm_provider: str
    gemini_api_key: str
    gemini_model: str
    groq_api_key: str
    groq_model: str
    ollama_model: str
    ollama_base_url: str
    inventory_api_base_url: str
    inventory_api_token: str

    @property
    def active_model(self) -> str:
        return {
            "gemini": self.gemini_model,
            "groq": self.groq_model,
            "ollama": self.ollama_model,
        }.get(self.llm_provider, "?")

    @property
    def active_key(self) -> str:
        return {"gemini": self.gemini_api_key, "groq": self.groq_api_key}.get(self.llm_provider, "")


def _get(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


settings = Settings(
    llm_provider=_get("LLM_PROVIDER", "groq").lower(),
    gemini_api_key=_get("GEMINI_API_KEY"),
    gemini_model=_get("GEMINI_MODEL", "gemini-3.1-flash-lite"),
    groq_api_key=_get("GROQ_API_KEY"),
    groq_model=_get("GROQ_MODEL", "openai/gpt-oss-120b"),
    ollama_model=_get("OLLAMA_MODEL", "qwen3:4b"),
    ollama_base_url=_get("OLLAMA_BASE_URL", "http://localhost:11434"),
    inventory_api_base_url=_get("INVENTORY_API_BASE_URL", "http://localhost:8080").rstrip("/"),
    inventory_api_token=_get("INVENTORY_API_TOKEN"),
)


def mask(secret: str) -> str:
    """Show only the first/last 4 chars of a secret, for safe printing."""
    if len(secret) <= 10:
        return "(not set)" if not secret else "****"
    return f"{secret[:4]}...{secret[-4:]}"
