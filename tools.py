from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import trafilatura
from ddgs import DDGS
from langchain_core.tools import StructuredTool

from config import BASE_DIR, get_settings


settings = get_settings()


def _truncate(text: str, limit: int) -> str:
    text = (text or "").strip()
    if len(text) <= limit:
        return text
    return f"{text[:limit].rstrip()}\n\n[truncated to {limit} characters]"


def _safe_filename(filename: str) -> str:
    candidate = Path(filename).name.strip() or settings.default_report_name
    return candidate if candidate.endswith(".md") else f"{candidate}.md"


def write_report(filename: str, content: str) -> str:
    """Save the final Markdown report into the output directory and return the full path."""
    output_dir = BASE_DIR / settings.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    safe_name = _safe_filename(filename)
    target = output_dir / safe_name
    markdown = content.strip()
    if not markdown:
        return "Error: empty report content. Nothing was written."

    print(f"\n🔧 [write_report] {safe_name}")
    target.write_text(markdown + "\n", encoding="utf-8")
    print(f"✅ [write_report] -> {target}")
    return f"Report saved to: {target}"


def web_search(query: str) -> list[dict[str, str]]:
    """Search the web with DuckDuckGo and return a concise list of relevant results."""
    cleaned_query = query.strip()
    if not cleaned_query:
        return [{"error": "Query must not be empty."}]

    print(f"\n🔧 [web_search] {cleaned_query}")
    try:
        results = DDGS().text(cleaned_query, max_results=settings.max_search_results)
        normalized: list[dict[str, str]] = []
        for item in results:
            normalized.append(
                {
                    "title": item.get("title", ""),
                    "url": item.get("href", ""),
                    "snippet": item.get("body", ""),
                }
            )

        serialized = json.dumps(normalized, ensure_ascii=False, indent=2)
        truncated = _truncate(serialized, settings.max_search_content_length)
        payload: list[dict[str, Any]] = json.loads(truncated.split("\n\n[truncated", 1)[0]) if truncated.startswith("[") and "[truncated" in truncated else normalized
        if truncated != serialized:
            payload.append({"note": f"Search results were truncated to {settings.max_search_content_length} characters."})

        result_json = json.dumps(payload, ensure_ascii=False)
        print(f"✅ [web_search] -> {len(result_json)} chars")
        return payload
    except Exception as exc:
        message = f"Search failed: {exc}"
        print(f"❌ [web_search] {message}")
        return [{"error": message}]


def read_url(url: str) -> str:
    """Read the main content of a web page and return a truncated plain-text extract."""
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return "Error: invalid URL. Please provide a full http(s) URL."

    print(f"\n🔧 [read_url] {url}")
    try:
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            message = "Error: failed to download the URL content."
            print(f"❌ [read_url] {message}")
            return message

        extracted = trafilatura.extract(
            downloaded,
            include_links=True,
            include_formatting=False,
            favor_precision=True,
            deduplicate=True,
        )
        if not extracted:
            message = "Error: could not extract readable text from the URL."
            print(f"❌ [read_url] {message}")
            return message

        result = _truncate(extracted, settings.max_url_content_length)
        print(f"✅ [read_url] -> {len(result)} chars")
        return result
    except Exception as exc:
        message = f"Error while reading URL: {exc}"
        print(f"❌ [read_url] {message}")
        return message


TOOLS = [
    StructuredTool.from_function(write_report),
    StructuredTool.from_function(web_search),
    StructuredTool.from_function(read_url),
]
