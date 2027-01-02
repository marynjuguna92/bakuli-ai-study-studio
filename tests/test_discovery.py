from tests.offline_case import OfflineCase
import os
import unittest
from unittest.mock import AsyncMock, patch

import httpx

from bakuli.app import app
from bakuli.discovery import discover_resources, parse_arxiv, rank_resources


FEED = """<feed xmlns="http://www.w3.org/2005/Atom">
<entry><id>http://arxiv.org/abs/1234.5678</id><title>Neural networks</title>
<summary>Neural networks learn representations from data.</summary>
<published>2025-01-02T00:00:00Z</published><author><name>Example Author</name></author></entry>
</feed>"""


class DiscoveryTests(OfflineCase):
    def test_parse_and_rank(self):
        results = parse_arxiv(FEED)
        self.assertEqual(results[0]["url"], "https://arxiv.org/abs/1234.5678")
        self.assertEqual(results[0]["authors"], "Example Author")
        self.assertIn("neural", rank_resources(results, "neural networks")[0]["reason"])
        self.assertEqual(rank_resources(results, "quantum physics"), [])

    async def test_live_arxiv_response(self):
        client = httpx.AsyncClient
        transport = httpx.MockTransport(lambda request: httpx.Response(200, text=FEED))
        with patch.dict(os.environ, {"BRAVE_SEARCH_API_KEY": ""}), patch(
                "bakuli.discovery.httpx.AsyncClient", side_effect=lambda **kw: client(transport=transport)):
            result = await discover_resources("neural networks")
        self.assertEqual(result["mode"], "live")
        self.assertEqual(len(result["resources"]), 1)

    async def test_live_brave_response(self):
        client = httpx.AsyncClient
        transport = httpx.MockTransport(lambda request: httpx.Response(200, json={"web": {"results": [
            {"title": "Linear algebra", "url": "https://example.org/course",
             "description": "A course on <b>linear algebra</b>."}]}}))
        with patch.dict(os.environ, {"BRAVE_SEARCH_API_KEY": "test-value"}), patch(
                "bakuli.discovery.httpx.AsyncClient", side_effect=lambda **kw: client(transport=transport)):
            result = await discover_resources("linear algebra")
        self.assertEqual(result["mode"], "live")
        self.assertNotIn("<b>", result["resources"][0]["summary"])

    async def test_unavailable_search_is_labeled(self):
        client = httpx.AsyncClient
        def unavailable(request):
            raise httpx.ConnectError("Offline", request=request)
        with patch("bakuli.discovery.httpx.AsyncClient", side_effect=lambda **kw: client(
                transport=httpx.MockTransport(unavailable))):
            result = await discover_resources("neural networks")
        self.assertEqual(result["mode"], "curated")
        self.assertIn("unavailable", result["notice"])
        self.assertTrue(result["resources"][0]["source"].startswith("Curated"))

    async def test_discovery_api_returns_mcp_result(self):
        result = {"resources": [{"title": "Example"}], "mode": "live", "notice": "Online search complete."}
        with patch("bakuli.app.call_learning_tool", new=AsyncMock(return_value=([result], {}))) as tool:
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
                response = await client.post("/api/discover", json={"topic": "linear algebra"})
        self.assertEqual(response.json(), result)
        self.assertEqual(tool.await_args.args[0], "search_study_resources")
