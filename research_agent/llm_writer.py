from __future__ import annotations

import os
from typing import List

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - optional dependency
    OpenAI = None  # type: ignore[assignment]

from .models import SourceDocument


class LLMWriter:
    """Optional LLM report writer. Only calls the LLM when OPENAI_API_KEY is set."""

    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY", "")
        self.base_url = os.getenv("OPENAI_BASE_URL")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        self._client = None
        if self.api_key and OpenAI is not None:
            self._client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    @property
    def enabled(self) -> bool:
        return self._client is not None

    def build_context(self, sources: List[SourceDocument]) -> str:
        """TODO: Compact source context. Adjust the length limit to your model."""
        chunks = []
        for idx, src in enumerate(sources, start=1):
            content = (src.summary or src.content)[:1800]
            chunks.append(
                f"[{idx}] {src.title}\n"
                f"URL: {src.url}\n"
                f"Snippet: {src.snippet}\n"
                f"Summary: {content}"
            )
        return "\n\n".join(chunks)

    def build_prompt(self, topic: str, context: str) -> str:
        """TODO: Strengthen the prompt (role, structure, sources-only, numbered citations)."""
        return (
            "You are a research analyst. Create a markdown research report.\n"
            "\n"
            "Required sections:\n"
            "1) Executive Summary\n"
            "2) Background and Context\n"
            "3) Current Landscape\n"
            "4) Key Challenges and Risks\n"
            "5) Opportunities and Future Outlook\n"
            "6) Actionable Recommendations\n"
            "7) References\n"
            "\n"
            "Use only the provided sources. Do not invent facts.\n"
            "Use numbered citations like [1], [2], [3].\n"
            f"\nTopic: {topic}\n\n"
            f"Sources:\n{context}"
        )

    def write_report(self, topic: str, sources: List[SourceDocument]) -> str:
        if not self._client:
            return ""
        context = self.build_context(sources)
        prompt = self.build_prompt(topic, context)
        # TODO: Try changing temperature, model, or prompt structure.
        # Chat Completions is the API OpenRouter (and most OpenAI-compatible hosts) support.
        response = self._client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        return (response.choices[0].message.content or "").strip()
