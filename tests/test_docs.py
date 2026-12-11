"""Official docs on demand (ADR-0003): fixed list of sites, cache with date and sha256, no redirects out."""

import json

import httpx
import pytest

from adap import docs
from adap.docs import DocsError

PAGE = "https://learn.microsoft.com/en-us/azure/storage/common/storage-private-endpoints"
HTML = """<html><body><nav>menu</nav><main><h1>Private endpoints</h1>
<p>Set publicNetworkAccess to Disabled.</p><script>alert(1)</script></main></body></html>"""


def fake(calls: list, location: str | None = None):
    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        if location and "redirected" not in str(request.url):
            return httpx.Response(302, headers={"location": location})
        if request.url.path == "/api/search":
            results = [{"title": "Private endpoints", "url": PAGE}, {"title": "Blog", "url": "https://example.com/x"}]
            return httpx.Response(200, json={"results": results})
        return httpx.Response(200, text=HTML)

    return httpx.Client(transport=httpx.MockTransport(handler), follow_redirects=True)


@pytest.fixture(autouse=True)
def cache(tmp_path, monkeypatch):
    monkeypatch.setenv("ADAP_DOCS_CACHE", str(tmp_path))
    return tmp_path


@pytest.mark.parametrize(
    "url",
    [
        "http://learn.microsoft.com/en-us/azure/",
        "https://example.com/azure",
        "https://learn.microsoft.com.evil.example/x",
        "https://azure.github.io/other-project/",
    ],
)
def test_only_official_https_urls(url):
    with pytest.raises(DocsError):
        docs.read(url, client=fake([]))


def test_reads_main_text_with_date_and_sha_and_caches(cache):
    calls: list = []
    page = docs.read(PAGE, "publicNetworkAccess", client=fake(calls))
    assert page["excerpt"].startswith("Private endpoints") and "Disabled" in page["excerpt"]
    assert "menu" not in page["excerpt"] and "alert" not in page["excerpt"]
    assert page["url"] == PAGE and len(page["sha256"]) == 64 and page["fetched"]
    assert docs.read(PAGE, client=fake(calls))["sha256"] == page["sha256"]
    assert len(calls) == 1 and json.loads(next(cache.iterdir()).read_text())["url"] == PAGE


def test_redirect_outside_the_list_is_refused():
    with pytest.raises(DocsError, match="redirected"):
        docs.read(PAGE, client=fake([], location="https://example.com/redirected"))


def test_search_keeps_only_official_results():
    assert [r["url"] for r in docs.search("storage private endpoint", client=fake([]))] == [PAGE]
