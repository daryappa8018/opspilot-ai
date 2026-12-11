"""Ask your LLM provider which chat models YOUR key can use right now.

Model names change often (Groq retired its Llama models in 2026), so don't
trust tutorials - trust this list.
Run from the project root:   python -m scripts.list_models
"""
import sys

import httpx

from app.config import settings


def list_groq() -> None:
    key = settings.groq_api_key
    if not key or key.startswith("paste_"):
        sys.exit("[CONFIG ERROR] Put your GROQ_API_KEY in .env first.")

    # Same idea as your Spring Boot APIs: GET + "Authorization: Bearer <key>"
    try:
        resp = httpx.get(
            "https://api.groq.com/openai/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=20,
        )
    except httpx.HTTPError as e:
        sys.exit(f"[NETWORK ERROR] {type(e).__name__}: {e}\nCheck your internet / proxy / firewall.")

    if resp.status_code == 401:
        sys.exit("[ERROR] 401 Unauthorized: the key is wrong or revoked. Copy it again into .env.")
    resp.raise_for_status()

    skip = ("whisper", "guard", "orpheus", "tts")  # speech / safety models, not chat
    print(f"{'MODEL ID (put this in GROQ_MODEL)':45} CONTEXT WINDOW")
    for m in sorted(resp.json()["data"], key=lambda m: m["id"]):
        if any(word in m["id"] for word in skip) or not m.get("active", True):
            continue
        print(f"{m['id']:45} {m.get('context_window', '?')}")
    print("\nTip: prefer the 'Production' models listed at https://console.groq.com/docs/models")


def list_gemini() -> None:
    key = settings.gemini_api_key
    if not key or key.startswith("paste_"):
        sys.exit("[CONFIG ERROR] Put your GEMINI_API_KEY in .env first.")

    from google import genai  # installed together with langchain-google-genai

    try:
        models = list(genai.Client(api_key=key).models.list())
    except Exception as e:
        sys.exit(f"[ERROR] {type(e).__name__}: {e}\nIf it says API_KEY_INVALID, copy the key again.")

    print(f"{'MODEL ID (put this in GEMINI_MODEL)':45} INPUT TOKEN LIMIT")
    for m in models:
        model_id = (m.name or "").removeprefix("models/")
        if "generateContent" in (m.supported_actions or []) and "gemini" in model_id:
            print(f"{model_id:45} {m.input_token_limit}")
    print("\nTip: pick a stable 'flash' or 'flash-lite' model (no 'preview' in the name).")


if __name__ == "__main__":
    print(f"Provider: {settings.llm_provider}\n")
    if settings.llm_provider == "groq":
        list_groq()
    elif settings.llm_provider == "gemini":
        list_gemini()
    else:
        print("For Ollama, run:  ollama list")
