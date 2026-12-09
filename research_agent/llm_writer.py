from __future__ import annotations

from typing import List

from .llm_client import LLMClient
from .models import SourceDocument


class LLMWriter:
    """Optional LLM report writer. Only calls the LLM when OPENAI_API_KEY is set."""

    def __init__(self, llm: LLMClient | None = None) -> None:
        self.llm = llm or LLMClient()

    @property
    def enabled(self) -> bool:
        return self.llm.enabled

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
        if not self.enabled:
            return ""
        context = self.build_context(sources)
        prompt = self.build_prompt(topic, context)
        # TODO: Try changing temperature, model (WRITER_MODEL), or prompt structure.
        return self.llm.chat("writer", [{"role": "user", "content": prompt}], temperature=0.2)
