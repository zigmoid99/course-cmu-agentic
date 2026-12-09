# CMU Agentic AI course project

At the start of every session: read `PROGRESS.md`, then brief Amol in a few lines on where things stand and the suggested next step. At the end of a session (or after any milestone): update `PROGRESS.md` and commit.

Rules
- Be terse. Never commit `.env` or print the API key.
- Run tests with `python -m pytest tests -q` inside `.venv` (`source .venv/bin/activate`).
- Models are free OpenRouter models, configured per agent role in `.env` (see `research_agent/llm_client.py`). Don't hardcode model names in code.
- Course starter template was `research-agent-starter.zip`; its TODOs are part of the coursework.
- The repo is public: no secrets, personal data, or course-paywalled material in commits.
