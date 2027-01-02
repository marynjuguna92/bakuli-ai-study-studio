"""Offline tests. The socket boundary is mocked, including public hosts."""
import asyncio
import socket
import unittest
from unittest.mock import AsyncMock, patch

import httpx

from bakuli.materials import read_url
from bakuli.public_web import PageError, fetch_page


def records(*ips):
    return [(socket.AF_INET6 if ":" in ip else socket.AF_INET,
             socket.SOCK_STREAM, 6, "", (ip, 443)) for ip in ips]


def response(status=200, data=b"Sample article.", **headers):
    return httpx.Response(status, headers={"content-type": "text/plain", **headers},
                          stream=httpx.ByteStream(data))


class WebTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.dns = self.enterContext(patch.object(asyncio.get_running_loop(), "getaddrinfo",
                                                   return_value=records("93.184.216.34")))
        self.send = self.enterContext(patch.object(httpx.AsyncHTTPTransport, "handle_async_request",
                                                    new_callable=AsyncMock))

    async def test_nonpublic_literals(self):
        for ip in ("127.0.0.1", "10.0.0.1", "172.16.0.1", "192.168.0.1", "0.0.0.0",
                   "169.254.169.254", "168.63.129.16", "100.64.0.1", "224.0.0.1",
                   "192.0.2.1", "240.1.1.1", "[::]", "[::1]", "[::ffff:127.0.0.1]",
                   "[fe80::1]", "[fc00::1]", "[ff02::1]", "[2001:db8::1]",
                   "[64:ff9b::1]", "[2002:7f00:1::]", "[fe80::1%25en0]"):
            with self.subTest(ip=ip), self.assertRaises(PageError):
                await read_url(f"http://{ip}/")
        self.send.assert_not_called()

    async def test_restrict_url_format(self):
        for raw in ("ftp://study.org", "file:///example", "http://study.org:81",
                    "https://study.org:80", "http://study.org:0", "http://localhost/",
                    "https://name:password@study.org/", "https://[bad", "http://printer.local"):
            with self.subTest(url=raw), self.assertRaises(PageError):
                await fetch_page(raw)
        self.send.assert_not_called()

    async def test_mixed_dns_rejected(self):
        self.dns.return_value = records("93.184.216.34", "fd00::123")
        with self.assertRaises(PageError):
            await fetch_page("https://study.example/")
        self.send.assert_not_called()

    async def test_dns_rebinding_pin_and_original_host(self):
        self.dns.side_effect = [records("93.184.216.34"), records("127.0.0.1")]
        self.send.return_value = response(data=b"<p>Research</p><script>hidden</script>",
                                          **{"content-type": "text/html; charset=utf-8"})
        with patch.dict("os.environ", HTTPS_PROXY="http://proxy.invalid"):
            self.assertEqual(await read_url("https://study.example/a?q=2"), "Research")
        request = self.send.await_args.args[0]
        self.assertEqual(str(request.url), "https://93.184.216.34/a?q=2")
        self.assertEqual(request.headers["host"], "study.example")
        self.assertEqual(request.extensions["sni_hostname"], "study.example")
        self.dns.assert_awaited_once()

    async def test_search_text_not_logged_at_info(self):
        self.send.return_value = response()
        with self.assertNoLogs(level="INFO"):
            await fetch_page("https://study.example/page?topic=sample")

    async def test_relative_redirect_rechecks_same_host(self):
        self.dns.side_effect = [records("93.184.216.34"), records("127.0.0.1")]
        self.send.return_value = response(302, location="/next")
        with self.assertRaises(PageError):
            await read_url("https://study.example/article")
        self.send.assert_awaited_once()

    async def test_unsafe_redirects(self):
        for location in ("//[::1]/", "https://10.1.2.3/", "http://study.example/", "file:///example"):
            self.send.reset_mock()
            self.send.return_value = response(307, location=location)
            with self.assertRaises(PageError):
                await read_url("https://study.example/")
            self.send.assert_awaited_once()

    async def test_public_redirect_and_ipv6(self):
        self.dns.side_effect = [records("93.184.216.34"), records("2606:4700:4700::1111")]
        self.send.side_effect = [response(301, location="https://journal.example/paper"), response()]
        self.assertEqual(await read_url("http://study.example/"), "Sample article.")
        req = self.send.await_args.args[0]
        self.assertEqual(req.url.host, "2606:4700:4700::1111")
        self.assertEqual(req.headers["host"], "journal.example")

    async def test_redirect_budget(self):
        self.send.side_effect = [response(302, location="/loop") for _ in range(4)]
        with self.assertRaisesRegex(PageError, "redirect"):
            await read_url("https://study.example/")
        self.assertEqual(self.send.await_count, 4)

    async def test_response_limits(self):
        with patch("bakuli.public_web.MAX_BYTES", 10):
            for reply in (response(), response(data=b"a", **{"content-length": "11"}),
                          response(data=b"a", **{"content-encoding": "gzip"}),
                          response(data=b"a", **{"content-type": "application/octet-stream"})):
                self.send.return_value = reply
                with self.assertRaises(PageError):
                    await read_url("https://study.example/")

    async def test_total_timeout_includes_dns(self):
        async def delayed(*args, **kwargs):
            await asyncio.sleep(2)
        self.dns.side_effect = delayed
        with patch("bakuli.public_web.PAGE_TIMEOUT", 0.01), self.assertRaisesRegex(PageError, "too long"):
            await read_url("https://study.example/")
        self.send.assert_not_called()


class TransportTests(unittest.IsolatedAsyncioTestCase):
    async def test_numeric_connection_and_certificate_name(self):
        # Use the installed HTTPX/httpcore stack but never open a socket.
        import httpcore
        import ssl
        stream = AsyncMock()
        stream.start_tls.side_effect = httpx.ConnectError("offline")
        with patch.object(asyncio.get_running_loop(), "getaddrinfo",
                          return_value=records("93.184.216.34")) as dns, patch.object(
                httpcore.AnyIOBackend, "connect_tcp", return_value=stream) as connect:
            with self.assertRaises(PageError):
                await fetch_page("https://study.example/text")
        dns.assert_awaited_once()
        connect.assert_awaited_once()
        self.assertEqual(connect.await_args.args[0], "93.184.216.34")
        tls = stream.start_tls.await_args.kwargs
        self.assertEqual(tls["server_hostname"], "study.example")
        self.assertEqual(tls["ssl_context"].verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(tls["ssl_context"].check_hostname)

    async def test_search_never_forwards_provider_token(self):
        import os
        from bakuli.discovery import discover_resources
        with patch.dict(os.environ, BRAVE_SEARCH_API_KEY="mock"), patch.object(
                httpx.AsyncHTTPTransport, "handle_async_request",
                return_value=response(302, location="https://other.example/")) as send:
            result = await discover_resources("learning methods")
        self.assertEqual(result["mode"], "curated")
        send.assert_awaited_once()
        self.assertEqual(send.await_args.args[0].url.host, "api.search.brave.com")

    async def test_safe_error_for_upstream_refusal(self):
        with patch.object(httpx.AsyncHTTPTransport, "handle_async_request", return_value=response(403)):
            with self.assertRaisesRegex(PageError, "public link"):
                await read_url("https://93.184.216.34/paper")
