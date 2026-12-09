from __future__ import annotations

import base64
from urllib.parse import parse_qs, quote_plus, urlparse

import requests

try:
    from bs4 import BeautifulSoup
except ImportError:  # pragma: no cover
    BeautifulSoup = None  # type: ignore[assignment]

from .models import SearchResult, SourceDocument


HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept-Language": "en-US,en;q=0.9",
}


def resolve_bing_url(href: str) -> str:
    """Bing wraps result links as bing.com/ck/a?...&u=a1<base64url of real URL>. Unwrap them."""
    parsed = urlparse(href)
    if parsed.netloc.endswith("bing.com") and parsed.path.startswith("/ck/"):
        token = parse_qs(parsed.query).get("u", [""])[0]
        if token.startswith("a1"):
            encoded = token[2:]
            try:
                return base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4)).decode()
            except Exception:
                pass
    return href


class WebResearchClient:
    """Searches the web and converts pages into SourceDocument objects.

    TODO: Improve search and retrieval strategy.
    """

    def __init__(self, timeout: int = 15) -> None:
        self.timeout = timeout

    def search(self, query: str, limit: int = 8) -> list[SearchResult]:
        """TODO: Try Bing, DuckDuckGo, Tavily, SerpAPI, news APIs, custom providers."""
        if BeautifulSoup is None:
            raise RuntimeError("beautifulsoup4 is required for web search parsing.")
        return self._search_bing(query, limit=limit)

    def _search_bing(self, query: str, limit: int = 8) -> list[SearchResult]:
        url = f"https://www.bing.com/search?q={quote_plus(query)}&count={max(limit, 10)}"
        response = requests.get(url, headers=HEADERS, timeout=self.timeout)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        results: list[SearchResult] = []
        for node in soup.select("li.b_algo"):
            link = node.select_one("h2 a")
            if not link:
                continue
            caption = node.select_one(".b_caption p") or node.select_one("p")
            results.append(
                SearchResult(
                    title=link.get_text(" ", strip=True),
                    url=resolve_bing_url(link.get("href", "")),
                    snippet=caption.get_text(" ", strip=True) if caption else "",
                    query=query,
                )
            )
            if len(results) >= limit:
                break
        return results

    def fetch_source(self, result: SearchResult, max_chars: int = 12000) -> SourceDocument:
        """TODO: Strip navigation, keep structure, extract dates/authors, readability libs."""
        text = ""
        try:
            if BeautifulSoup is None:
                raise RuntimeError("beautifulsoup4 is required.")
            response = requests.get(result.url, headers=HEADERS, timeout=self.timeout)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            paragraphs = []
            for node in soup.find_all("p"):
                content = node.get_text(" ", strip=True)
                if content:
                    paragraphs.append(content)
            text = "\n".join(paragraphs)
            if len(text) > max_chars:
                text = text[:max_chars]
        except Exception as exc:
            text = f"Could not retrieve source content. Error: {exc}"

        return SourceDocument(
            title=result.title,
            url=result.url,
            snippet=result.snippet,
            query=result.query,
            content=text,
        )


def deduplicate_results(results: list[SearchResult], keep: int) -> list[SearchResult]:
    """TODO: URL normalization, domain diversity, similarity scoring, ranking."""
    seen_urls = set()
    deduped: list[SearchResult] = []
    for result in results:
        if result.url in seen_urls:
            continue
        seen_urls.add(result.url)
        deduped.append(result)
        if len(deduped) >= keep:
            break
    return deduped
