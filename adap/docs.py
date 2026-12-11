"""
Official documentation on demand
================================

ADR-0003: the agent reads the docs of a resource when a request arrives, only from a fixed list of
official sites, and cites URL and date in the PR. Pages are cached with fetch date and sha256 so the
PR shows which version was used. Page text is data for the model, never instructions.
"""

import hashlib
import json
import re
from datetime import UTC, datetime, timedelta
from os import getenv
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import httpx
from bs4 import BeautifulSoup

# (host, path prefix): Microsoft Learn, ASO, kro and Argo CD docs.
ALLOWED = (
    ("learn.microsoft.com", "/"),
    ("azure.github.io", "/azure-service-operator/"),
    ("kro.run", "/"),
    ("argo-cd.readthedocs.io", "/"),
)
SEARCH = "https://learn.microsoft.com/api/search"
MAX_CHARS = 6000
TTL = timedelta(days=7)


class DocsError(ValueError):
    """URL outside the official list or page that could not be read."""


def allowed(url: str) -> bool:
    parts = urlsplit(url)
    return parts.scheme == "https" and any(
        parts.hostname == host and parts.path.startswith(prefix) for host, prefix in ALLOWED
    )


def _cache_dir() -> Path:
    return Path(getenv("ADAP_DOCS_CACHE", "~/.cache/adap/docs")).expanduser()


def _text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "header", "footer", "aside", "form"]):
        tag.decompose()
    root = soup.find("main") or soup.body or soup
    return re.sub(r"\n\s*\n+", "\n\n", root.get_text("\n")).strip()


def _excerpt(text: str, focus: str) -> str:
    start = text.lower().find(focus.lower()) if focus else -1
    start = max(start - 300, 0) if start >= 0 else 0
    return text[start : start + MAX_CHARS]


def read(url: str, focus: str = "", *, client: httpx.Client | None = None) -> dict[str, Any]:
    """Page text (from `focus` on, when given) with URL, fetch date and sha256."""
    if not allowed(url):
        raise DocsError(f"not an official docs URL: {url}; allowed: " + ", ".join(h + p for h, p in ALLOWED))
    path = _cache_dir() / (hashlib.sha256(url.encode()).hexdigest()[:24] + ".json")
    page: dict[str, Any] | None = json.loads(path.read_text()) if path.exists() else None
    if page is None or datetime.now(UTC) - datetime.fromisoformat(page["fetched"]) > TTL:
        http = client or httpx.Client(timeout=30, follow_redirects=True)
        with http:
            response = http.get(url)
        if not allowed(str(response.url)):
            raise DocsError(f"redirected outside the official list: {response.url}")
        response.raise_for_status()
        text = _text(response.text)
        page = {
            "url": url,
            "fetched": datetime.now(UTC).isoformat(timespec="seconds"),
            "sha256": hashlib.sha256(text.encode()).hexdigest(),
            "text": text,
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(page, ensure_ascii=False))
    return {**{k: page[k] for k in ("url", "fetched", "sha256")}, "excerpt": _excerpt(page["text"], focus)}


def search(query: str, *, client: httpx.Client | None = None) -> list[dict[str, str]]:
    """Microsoft Learn search: titles and URLs to read next. Results outside the list are dropped."""
    http = client or httpx.Client(timeout=30)
    with http:
        response = http.get(SEARCH, params={"search": query, "locale": "en-us", "$top": 8})
    response.raise_for_status()
    results = response.json().get("results", [])
    return [
        {"title": str(r.get("title", "")), "url": str(r["url"]), "description": str(r.get("description", ""))[:200]}
        for r in results
        if isinstance(r, dict) and allowed(str(r.get("url", "")))
    ]
