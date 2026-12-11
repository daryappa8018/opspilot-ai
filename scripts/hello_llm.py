"""Phase 0 test: your first LLM call through LangChain.

Run from the project root:   python -m scripts.hello_llm
"""
import sys
import time

from langchain_core.messages import HumanMessage, SystemMessage

from app.config import mask, settings
from app.llm import get_llm


def main() -> None:
    print("=== OpsPilot AI - first LLM call ===")
    print(f"Provider : {settings.llm_provider}")
    print(f"Model    : {settings.active_model}")
    print(f"API key  : {mask(settings.active_key)}")

    try:
        llm = get_llm(temperature=0)
    except RuntimeError as e:
        print(f"\n[CONFIG ERROR] {e}")
        sys.exit(1)

    # A chat call is a LIST of messages with roles:
    #   system = the rules / persona (written by you, the developer)
    #   human  = what the user typed
    messages = [
        SystemMessage(content=(
            "You are OpsPilot, an assistant for small shop owners. "
            "Answer in at most 3 short bullet points."
        )),
        HumanMessage(content="What is FIFO in inventory management, and why does it matter for products that expire?"),
    ]

    start = time.perf_counter()
    try:
        response = llm.invoke(messages)
    except Exception as e:  # turn library errors into plain-English hints
        print(f"\n[LLM ERROR] {type(e).__name__}: {e}")
        print("\nHint:", explain_error(e))
        sys.exit(1)
    latency = time.perf_counter() - start

    print("\n--- Answer ---")
    # .text joins the text parts. (Gemini 3 can return content as a list of parts,
    # so response.content is not always a plain string.)
    print(response.text)

    usage = response.usage_metadata or {}
    print("\n--- Stats ---")
    print(f"Latency       : {latency:.2f} s")
    print(f"Input tokens  : {usage.get('input_tokens', '?')}")
    print(f"Output tokens : {usage.get('output_tokens', '?')}  (includes hidden thinking tokens)")
    print(f"Total tokens  : {usage.get('total_tokens', '?')}")


def explain_error(e: Exception) -> str:
    name = type(e).__name__
    text = str(e).lower()
    if "access_token_type_unsupported" in text:
        return ("Gemini rejected the key type. Check that you pasted the WHOLE 'AQ.' key, "
                "and use a model listed by: python -m scripts.list_models. If it still fails, create a new key.")
    if "api_key_invalid" in text or "api key not valid" in text or name == "AuthenticationError" or "401" in text:
        return "Your API key is wrong or revoked. Copy it again (no quotes, no spaces) into .env."
    if "resource_exhausted" in text or "429" in text or name == "RateLimitError":
        return "Free-tier rate limit hit. Wait ~1 minute (per-minute limit) or until tomorrow (daily limit)."
    if "not found" in text or "404" in text or "decommissioned" in text or "does not exist" in text:
        return "Model name is wrong or retired. Run: python -m scripts.list_models  and copy a valid ID into .env."
    if any(w in text for w in ("connect", "timeout", "timed out", "proxy", "network")) or "Proxy" in name:
        return "No network connection to the LLM. Check internet / college proxy / firewall (or that Ollama is running)."
    return "Unexpected error - read the message above, it usually says exactly what is wrong."


if __name__ == "__main__":
    main()
