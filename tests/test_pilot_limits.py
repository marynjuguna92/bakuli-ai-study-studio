import asyncio
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
from bs4 import BeautifulSoup
from PIL import Image
from starlette.responses import JSONResponse

from bakuli.app import app
from bakuli.limits import PilotLimits
from bakuli.materials import passages_from_text, read_file
from bakuli.storage import SessionStore


async def ok(scope, receive, send):
    await JSONResponse({})(scope, receive, send)


class LimitTests(unittest.IsolatedAsyncioTestCase):
    async def client(self, application):
        client = httpx.AsyncClient(transport=httpx.ASGITransport(app=application), base_url="http://test")
        return await self.enterAsyncContext(client)

    async def asyncSetUp(self):
        directory = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch("bakuli.app.sessions", SessionStore(Path(directory) / "test.sqlite3")))

    async def test_sliding_window_and_health(self):
        limited = PilotLimits(ok, per_client=2)
        client = await self.client(limited)
        with patch("bakuli.limits.monotonic", side_effect=[0, 10, 59, 60]):
            for code in (200, 200, 429, 200):
                result = await client.post("/api/sample")
                self.assertEqual(result.status_code, code)
                if code == 429:
                    self.assertEqual(result.headers["retry-after"], "60")
                    self.assertEqual((await client.get("/api/health")).status_code, 200)

    async def test_global_limit(self):
        limited = PilotLimits(ok, total=1)
        client = await self.client(limited)
        await client.post("/api/sample")
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=limited, client=("other", 1)),
                                     base_url="http://test") as second:
            self.assertEqual((await second.post("/api/sample")).status_code, 429)

    async def test_busy_and_recovery(self):
        started, release = asyncio.Event(), asyncio.Event()

        async def slow(scope, receive, send):
            started.set()
            await release.wait()
            await JSONResponse({})(scope, receive, send)

        client = await self.client(PilotLimits(slow, concurrent=1))
        task = asyncio.create_task(client.post("/api/learn"))
        await asyncio.wait_for(started.wait(), 2)
        busy = await client.post("/api/learn")
        release.set()
        self.assertEqual((await task).status_code, 200)
        self.assertEqual(busy.status_code, 503)
        self.assertEqual(busy.headers["retry-after"], "5")
        self.assertEqual((await client.post("/api/learn")).status_code, 200)

    async def test_chunked_body_and_declared_length(self):
        client = await self.client(app)
        async def large():
            yield b"x" * 32000
            yield b"x" * 1000
        for content in (large(), b"x" * 33000):
            self.assertEqual((await client.post("/api/learn", content=content)).status_code, 413)

    async def test_upload_boundaries(self):
        client = await self.client(app)
        with patch("bakuli.app.read_file", return_value="Example text.") as read:
            for size, code in ((5000000, 200), (5000001, 413), (5100000, 413)):
                result = await client.post("/api/materials/file", files={"file": ("a.txt", b"t" * size)})
                self.assertEqual(result.status_code, code)
            read.assert_called_once()

    async def test_extraction_limits(self):
        with self.assertRaises(ValueError):
            passages_from_text("x" + "\f" * 500, "demo")
        with io.BytesIO() as data:
            Image.new("1", (4001, 3000)).save(data, format="PNG")
            with self.assertRaisesRegex(ValueError, "megapixels"):
                read_file(data.getvalue(), "study.png")

    async def test_url_import_off_before_network(self):
        client = await self.client(app)
        with patch.dict("os.environ", clear=True), patch("bakuli.app.read_url") as read:
            for url in ("https://example.org/article", "http://127.0.0.1/"):
                result = await client.post("/api/materials/url", json={"url": url})
                self.assertEqual(result.status_code, 403)
                self.assertIn("disabled", result.json()["detail"])
            read.assert_not_called()

    async def test_import_requires_exact_operator_opt_in(self):
        client = await self.client(app)
        with patch.dict("os.environ", BAKULI_ALLOW_URL_IMPORT="false"), patch("bakuli.app.read_url") as read:
            result = await client.post("/api/materials/url", json={"url":"https://example.org/"})
            self.assertEqual(result.status_code, 403)
            read.assert_not_called()
        with patch.dict("os.environ", BAKULI_ALLOW_URL_IMPORT="1"), patch(
                "bakuli.app.read_url", return_value="A sample study page.") as read:
            result = await client.post("/api/materials/url", json={"url":"https://example.org/"})
            self.assertEqual(result.status_code, 200)
            read.assert_awaited_once()

    async def test_forwarded_header_does_not_split_asgi_quota(self):
        client = await self.client(PilotLimits(ok, per_client=1))
        for addr, code in (("192.0.2.1", 200), ("192.0.2.2", 429)):
            result = await client.post("/api/sample", headers={"X-Forwarded-For":addr})
            self.assertEqual(result.status_code, code)

    @patch.dict("os.environ", BAKULI_ALLOW_URL_IMPORT="1")
    async def test_prohibited_page_error(self):
        client = await self.client(app)
        with patch("httpx.AsyncHTTPTransport.handle_async_request") as send:
            result = await client.post("/api/materials/url", json={"url": "http://[::1]/"})
            self.assertEqual(result.status_code, 400)
            self.assertIn("public", result.json()["detail"])
            send.assert_not_called()

    async def test_learner_notice(self):
        client = await self.client(app)
        page = BeautifulSoup((await client.get("/")).text, "html.parser")
        notice = page.select_one('aside[aria-labelledby="privacy-title"]')
        self.assertTrue(notice.find_next(id="upload"))
        self.assertIn("non-sensitive", notice.p.text)
        self.assertTrue(notice.details.summary.text)
        for term in ("OpenAI", "recall answers", "remote MCP", "browser profile",
                     "24 hours", "cleanup", "My progress", "server sessions"):
            self.assertIn(term.lower(), notice.get_text().lower())

    async def test_body_timeout_releases_capacity(self):
        limited = PilotLimits(ok, concurrent=1)
        client = await self.client(limited)
        async def delayed():
            await asyncio.sleep(2)
            yield b"hello"
        timeout = asyncio.timeout
        with patch("bakuli.limits.asyncio.timeout", side_effect=lambda _: timeout(0.01)):
            result = await client.post("/api/sample", content=delayed())
        self.assertEqual(result.status_code, 408)
        self.assertEqual(limited.active, 0)
        self.assertEqual((await client.post("/api/sample")).status_code, 200)

    async def test_model_deadline_falls_back(self):
        from bakuli.agent import model_explain
        from bakuli.recall import compare_recall
        text = "A model uses evidence."
        source = {"id": "S1", "text": text}
        state = {"question": "What is evidence?", "sources": [source], "ideas": [source], "trace": []}
        with patch.dict("os.environ", OPENAI_API_KEY="mock", BAKULI_RECALL_MODEL=""), patch(
                "httpx.AsyncClient.post", side_effect=TimeoutError):
            self.assertEqual((await model_explain(state))["sections"][0]["quote"], text)
            self.assertEqual((await compare_recall(text, state))["verdict"], "Self-review")
