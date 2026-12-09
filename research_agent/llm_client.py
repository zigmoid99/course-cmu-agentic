"""Per-role model routing for multi-agent apps, with retry and fallback.

Each agent role (planner, worker, writer) reads its model from an env var:
PLANNER_MODEL, WORKER_MODEL, WRITER_MODEL. If a role's variable is unset it uses
OPENAI_MODEL. On a rate limit or server error the call retries, then falls
through FALLBACK_MODELS (comma-separated) in order.
"""
from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Dict, List

try:
    from openai import APIConnectionError, APIStatusError, OpenAI, RateLimitError
except ImportError:  # pragma: no cover - optional dependency
    OpenAI = None  # type: ignore[assignment]

ROLES = ("planner", "worker", "writer")


def load_env(path: Path = Path(".env")) -> None:
    """Load KEY=VALUE lines from .env into os.environ (existing variables win)."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def _retryable(exc: Exception) -> bool:
    if isinstance(exc, (RateLimitError, APIConnectionError)):
        return True
    return isinstance(exc, APIStatusError) and exc.status_code >= 500


class LLMClient:
    def __init__(self, client=None, retries: int = 2, backoff: float = 2.0) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY", "")
        default = os.getenv("OPENAI_MODEL", "")
        self.models: Dict[str, str] = {
            role: os.getenv(f"{role.upper()}_MODEL") or default for role in ROLES
        }
        self.fallbacks: List[str] = [
            m.strip() for m in os.getenv("FALLBACK_MODELS", "").split(",") if m.strip()
        ]
        self.retries, self.backoff = retries, backoff
        self._client = client
        if self._client is None and self.api_key and OpenAI is not None:
            self._client = OpenAI(
                api_key=self.api_key,
                base_url=os.getenv("OPENAI_BASE_URL"),
                max_retries=0,
                timeout=120,
            )

    @property
    def enabled(self) -> bool:
        return self._client is not None

    def chat(self, role: str, messages: list, **kwargs) -> str:
        """Run a chat completion with the model assigned to `role`. Returns the text."""
        if not self._client:
            raise RuntimeError("LLM not configured: set OPENAI_API_KEY.")
        primary = self.models[role]
        candidates = [primary] + [m for m in self.fallbacks if m != primary]
        last: Exception | None = None
        for model in candidates:
            for attempt in range(self.retries):
                try:
                    response = self._client.chat.completions.create(
                        model=model, messages=messages, **kwargs
                    )
                    return (response.choices[0].message.content or "").strip()
                except Exception as exc:
                    if not _retryable(exc):
                        raise
                    last = exc
                    if attempt + 1 < self.retries:
                        time.sleep(self.backoff * (attempt + 1))
        raise RuntimeError(f"All models failed for role '{role}': {last}")
