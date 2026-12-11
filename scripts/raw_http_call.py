"""Optional: the SAME LLM call without LangChain, using plain HTTP.

Purpose: to show that an LLM API is just a REST endpoint - exactly like your
Spring Boot APIs. LangChain only wraps this POST request for you.

Gemini: uses the NATIVE endpoint with the "x-goog-api-key" header, because new
AI Studio keys (they start with "AQ.") work there; the OpenAI-compatible
Gemini endpoint may reject them.

Run from the project root:   python -m scripts.raw_http_call
"""
import json

import httpx

from app.config import settings

SYSTEM = "You are OpsPilot. Answer in one sentence."
QUESTION = "What does 'reorder level' mean in inventory?"

if settings.llm_provider == "gemini":
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent"
    headers = {"x-goog-api-key": settings.gemini_api_key}
    payload = {
        "systemInstruction": {"parts": [{"text": SYSTEM}]},
        "contents": [{"role": "user", "parts": [{"text": QUESTION}]}],
        "generationConfig": {"temperature": 0},
    }
elif settings.llm_provider == "groq":
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {settings.groq_api_key}"}  # same header style as your backend!
    payload = {
        "model": settings.groq_model,
        "temperature": 0,
        "reasoning_effort": "low",   # gpt-oss "thinks" first; keep it short
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": QUESTION},
        ],
    }
else:
    raise SystemExit("This demo supports LLM_PROVIDER=gemini or groq.")

try:
    resp = httpx.post(url, json=payload, headers=headers, timeout=60)
except httpx.HTTPError as e:
    raise SystemExit(f"[NETWORK ERROR] {type(e).__name__}: {e}\nCheck your internet / proxy / firewall.")
print("HTTP status:", resp.status_code)

data = resp.json()
if resp.status_code != 200:
    print(json.dumps(data, indent=2))
elif settings.llm_provider == "gemini":
    parts = data["candidates"][0]["content"]["parts"]
    print("Answer:", "".join(p.get("text", "") for p in parts if not p.get("thought")))
    print("Usage :", data.get("usageMetadata"))
else:
    print("Answer:", data["choices"][0]["message"]["content"])
    print("Usage :", data["usage"])
