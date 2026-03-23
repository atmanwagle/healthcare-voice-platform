"""General-purpose web tools for search, fetching, and utilities."""

from __future__ import annotations

import datetime as _dt
from typing import Optional

import httpx
from bs4 import BeautifulSoup
from agents import function_tool

try:
    from ddgs import DDGS
except Exception:
    from duckduckgo_search import DDGS  # type: ignore


@function_tool
def get_time(tz: Optional[str] = None) -> str:
    """Return the current time. Optionally pass an IANA timezone like 'UTC' or 'America/Los_Angeles'."""
    if tz:
        try:
            import zoneinfo
            tzinfo = zoneinfo.ZoneInfo(tz)
        except Exception:
            tzinfo = _dt.timezone.utc
    else:
        tzinfo = _dt.timezone.utc
    return _dt.datetime.now(tzinfo).isoformat()


@function_tool
def web_search(query: str, max_results: int = 5) -> str:
    """Search the web using DuckDuckGo. Useful for payer policies, drug pricing, and CMS guidelines."""
    try:
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                title = r.get("title", "")
                link = r.get("href") or r.get("link") or ""
                if link:
                    results.append(f"{title} — {link}")
        return "\n".join(results) if results else "No results found."
    except Exception as e:
        return f"Search error: {e}"


@function_tool
def web_fetch(url: str, timeout_s: float = 15.0, max_chars: int = 5000) -> str:
    """Fetch a web page and return visible text (truncated). Useful for reading payer policy pages."""
    try:
        resp = httpx.get(
            url,
            timeout=timeout_s,
            headers={"User-Agent": "healthcare-voice-platform/0.2"},
        )
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        text = " ".join(soup.get_text(separator=" ").split())
        return text[:max_chars]
    except Exception as e:
        return f"Fetch error: {e}"
