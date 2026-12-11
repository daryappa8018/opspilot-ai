"""Phase 0 test: can Python reach your Spring Boot backend with your token?

Start your Spring Boot app first, then run from the project root:
    python -m scripts.check_backend
"""
import json
import sys

import httpx

from app.config import mask, settings

ENDPOINT = "/api/inventory/dashboard"


def main() -> None:
    url = settings.inventory_api_base_url + ENDPOINT
    print("=== OpsPilot AI - backend check ===")
    print(f"URL   : {url}")
    print(f"Token : {mask(settings.inventory_api_token)}")

    if not settings.inventory_api_token or settings.inventory_api_token.startswith("paste_"):
        print("\n[CONFIG ERROR] INVENTORY_API_TOKEN is empty. Log in to your backend, copy the JWT into .env.")
        sys.exit(1)

    headers = {"Authorization": f"Bearer {settings.inventory_api_token}"}
    try:
        resp = httpx.get(url, headers=headers, timeout=10)
    except httpx.ConnectError:
        print("\n[ERROR] Could not connect. Is Spring Boot running on that port?")
        sys.exit(1)
    except httpx.TimeoutException:
        print("\n[ERROR] Backend took more than 10 s to answer.")
        sys.exit(1)

    print(f"\nHTTP status: {resp.status_code}")
    if resp.status_code == 200:
        body = resp.json()
        preview = json.dumps(body, indent=2)
        print("SUCCESS. Response preview (first 800 chars):")
        print(preview[:800])
    elif resp.status_code in (401, 403):
        print("Token rejected - it is probably expired or for the wrong user. Log in again and update .env.")
    elif resp.status_code == 404:
        print(f"Endpoint not found. Check the exact path of the dashboard API in your controller ({ENDPOINT}).")
    else:
        print("Unexpected response:", resp.text[:500])


if __name__ == "__main__":
    main()
