<div align="center">

# OpsPilot AI

**An AI operations assistant for small shop owners: ask questions in plain English and get answers grounded in your own inventory data.**

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1.x-1C3C3C?logo=langchain&logoColor=white)
![Status](https://img.shields.io/badge/status-Phase%200%20complete-orange)
[![Last commit](https://img.shields.io/github/last-commit/daryappa8018/opspilot-ai)](https://github.com/daryappa8018/opspilot-ai/commits)
[![Stars](https://img.shields.io/github/stars/daryappa8018/opspilot-ai?style=social)](https://github.com/daryappa8018/opspilot-ai)

[Report Bug](https://github.com/daryappa8018/opspilot-ai/issues) · [Request Feature](https://github.com/daryappa8018/opspilot-ai/issues)

</div>

---

## Table of Contents

- [About](#about)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Environment Variables](#environment-variables)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [FAQ](#faq)
- [Contact](#contact)
- [Acknowledgements](#acknowledgements)

---

## About

Small shop owners already have the data they need (stock levels, sales, expiry dates) locked inside an inventory system. OpsPilot AI puts an LLM in front of that system so the owner can simply ask *"what should I reorder this week?"* instead of reading dashboards.

The project is being built in phases. **Phase 0 (done)** sets up the foundation: a provider-agnostic LLM layer, safe config handling, and a verified, authenticated connection to a Spring Boot inventory backend.

What makes it different: the LLM layer is a small adapter, so the same code runs on **Groq, Google Gemini or a local Ollama model**. Switching is a one-line change in `.env`, which matters when you're living on free-tier quotas.

## Features

- ✅ **One `get_llm()` for three providers.** Groq (default), Gemini or Ollama, chosen from `.env`.
- ✅ **Free-tier aware.** Keeps reasoning/thinking effort low so hidden thinking tokens don't burn the quota.
- ✅ **Model discovery script.** Lists the models *your* key can use right now, since provider model names get retired.
- ✅ **Backend connectivity check.** Calls the inventory dashboard API with a JWT and explains 401/404/timeouts in plain English.
- ✅ **Raw HTTP demo.** The same LLM call without LangChain, to show an LLM API is just another REST endpoint.
- ✅ **Secrets never printed.** Keys and tokens are masked in all output.
- 🚧 **Retrieval over shop documents (RAG)**: in progress (Phase 1)

## Tech Stack

| Layer          | Technology                                         |
|----------------|----------------------------------------------------|
| Language       | Python                                             |
| LLM framework  | LangChain (`langchain-core`, `-groq`, `-google-genai`) |
| LLM providers  | Groq (`openai/gpt-oss-120b`), Gemini, Ollama (local) |
| HTTP           | httpx                                              |
| Config         | python-dotenv                                      |
| Data source    | Spring Boot inventory REST API (JWT auth)          |

## Getting Started

### Prerequisites

- [Python >= 3.11](https://www.python.org/)
- A free [Groq API key](https://console.groq.com/keys) (or a [Gemini key](https://aistudio.google.com/apikey), or [Ollama](https://ollama.com/) installed locally)
- *(Optional)* the Spring Boot inventory backend running locally, for `check_backend`

### Installation

1. **Clone the repo**
   ```bash
   git clone https://github.com/daryappa8018/opspilot-ai.git
   cd opspilot-ai
   ```

2. **Create a virtual environment and install dependencies**
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Set up environment variables** (see below)
   ```bash
   cp .env.example .env
   ```

4. **Make your first LLM call**
   ```bash
   python -m scripts.hello_llm
   ```

### Environment Variables

| Variable                 | Description                                    | Required            | Default                 |
|--------------------------|------------------------------------------------|---------------------|-------------------------|
| `LLM_PROVIDER`           | `groq`, `gemini` or `ollama`                   | No                  | `groq`                  |
| `GROQ_API_KEY`           | Groq key (starts with `gsk_`)                  | If provider = groq  | —                       |
| `GROQ_MODEL`             | Groq model ID                                  | No                  | `openai/gpt-oss-120b`   |
| `GEMINI_API_KEY`         | Google AI Studio key                           | If provider = gemini| —                       |
| `GEMINI_MODEL`           | Gemini model ID                                | No                  | `gemini-3.1-flash-lite` |
| `OLLAMA_MODEL`           | Local Ollama model                             | No                  | `qwen3:4b`              |
| `OLLAMA_BASE_URL`        | Ollama server URL                              | No                  | `http://localhost:11434`|
| `INVENTORY_API_BASE_URL` | Spring Boot backend URL                        | No                  | `http://localhost:8080` |
| `INVENTORY_API_TOKEN`    | JWT for the backend (without `Bearer`)         | For `check_backend` | —                       |

> ⚠️ Never commit your `.env` file. It is already in `.gitignore`.

## Usage

All scripts run from the project root:

```bash
python -m scripts.list_models     # which models can my key use right now?
python -m scripts.hello_llm       # first LLM call, with latency and token stats
python -m scripts.raw_http_call   # the same call with plain HTTP, no LangChain
python -m scripts.check_backend   # can Python reach my inventory API with my JWT?
```

Using the LLM from your own code:

```python
from langchain_core.messages import HumanMessage, SystemMessage
from app.llm import get_llm

llm = get_llm(temperature=0)          # Groq, Gemini or Ollama, from .env
reply = llm.invoke([
    SystemMessage(content="You are OpsPilot, an assistant for small shop owners."),
    HumanMessage(content="What is FIFO and why does it matter for perishable stock?"),
])
print(reply.text)
```

## Project Structure

```
opspilot-ai/
├── app/
│   ├── config.py          # loads .env into one frozen Settings object; masks secrets
│   └── llm.py             # get_llm(): provider adapter for Groq / Gemini / Ollama
├── scripts/
│   ├── hello_llm.py       # first LLM call + friendly error hints
│   ├── list_models.py     # list models available to your key
│   ├── raw_http_call.py   # same call over plain HTTP
│   └── check_backend.py   # JWT-authenticated call to the inventory dashboard API
├── data/docs/             # documents for retrieval (Phase 1)
├── eval/                  # evaluation sets (later phase)
├── .env.example           # sample environment variables
└── requirements.txt
```

## Roadmap

- [x] Phase 0: provider-agnostic LLM layer, config, backend connectivity check
- [ ] Phase 1: retrieval over shop documents (`data/docs/`) with a local vector store
- [ ] Let the assistant call the inventory API as tools (stock, low-stock, expiring items)
- [ ] Evaluation set in `eval/` to measure answer quality
- [ ] Docker packaging

See the [open issues](https://github.com/daryappa8018/opspilot-ai/issues) for the full list of proposed features and known issues.

## Contributing

Contributions are welcome! 🎉

1. Fork the project
2. Create your feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m "feat: add amazing feature"`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

## FAQ

**Which provider should I start with?**
Groq. It's fast and the free tier is generous. Use Gemini as a backup, or Ollama if you want to stay fully offline.

**I get "model not found" or "decommissioned".**
Model names change often. Run `python -m scripts.list_models` and copy a valid ID into `.env`.

**I get a 429 / rate-limit error.**
You hit a free-tier limit. Wait about a minute (per-minute limit) or until the next day (daily limit).

## Contact

**Daryappa Mane**: [@daryappa8018](https://github.com/daryappa8018)

Project link: [https://github.com/daryappa8018/opspilot-ai](https://github.com/daryappa8018/opspilot-ai)

## Acknowledgements

- [LangChain](https://www.langchain.com/)
- [Groq](https://groq.com/), [Google AI Studio](https://aistudio.google.com/) and [Ollama](https://ollama.com/)
- [Shields.io](https://shields.io/) for badges

---

<div align="center">

If you found this project helpful, please give it a ⭐!

</div>
