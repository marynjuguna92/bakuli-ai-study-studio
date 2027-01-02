"""Public study pages only. Resolve each hop once and connect to a checked IP."""
import asyncio
import ipaddress
import logging
import socket

import httpx

# MCP can enable root INFO logging. HTTPX otherwise logs study URLs and search terms.
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

MAX_BYTES = 5_000_000
MAX_REDIRECTS = 3
PAGE_TIMEOUT = 20
BLOCKED = "Use a public HTTP or HTTPS page on its standard port, without login details."
V6_UNICAST = ipaddress.ip_network("2000::/3")
# Exclude transition mechanisms, protocol assignments and documentation ranges,
# including on Python versions with older special-purpose address tables.
EXCLUDED = tuple(map(ipaddress.ip_network, (
    "192.0.0.0/24", "192.88.99.0/24", "168.63.129.16/32",
    "2001::/23", "2002::/16", "3fff::/20",
)))


class PageError(ValueError):
    """A safe, user-facing ingestion error."""


def public_ip(address):
    return (address.is_global and not address.is_multicast and not address.is_reserved
            and not address.is_loopback and not address.is_link_local
            and not address.is_unspecified and not address.is_private
            and (address.version == 4 or address in V6_UNICAST)
            and not any(address in network for network in EXCLUDED))


async def resolve_page(url: httpx.URL) -> list[str]:
    port = {"https": 443, "http": 80}.get(url.scheme)
    host = url.raw_host.decode("ascii")
    if (not port or url.port not in (None, port) or url.userinfo or not host
            or "%" in host or "\\" in host or len(host) > 253
            or host.rstrip(".").lower().endswith((".local", ".localhost", ".internal"))
            or host.rstrip(".").lower() == "localhost"):
        raise PageError(BLOCKED)
    try:
        addresses = [ipaddress.ip_address(host)]
    except ValueError:
        if "." not in host.rstrip("."):
            raise PageError(BLOCKED)
        answers = await asyncio.get_running_loop().getaddrinfo(
            host, port, type=socket.SOCK_STREAM, proto=socket.IPPROTO_TCP)
        addresses = [ipaddress.ip_address(item[4][0]) for item in answers]
    if not addresses or not all(map(public_ip, addresses)):
        raise PageError(BLOCKED)
    # Prefer IPv4 on hosts without outbound IPv6. Never retry with the hostname.
    return sorted(dict.fromkeys(map(str, addresses)), key=lambda ip: ":" in ip)


async def bounded_body(response: httpx.Response) -> bytes:
    """Require identity encoding to cap bytes before decompression."""
    if response.headers.get("content-encoding", "identity").strip().lower() != "identity":
        raise PageError("This page requires compression. Upload the text instead.")
    if int(response.headers.get("content-length", "0")) > MAX_BYTES:
        raise PageError("The web page is larger than 5 MB.")
    data = bytearray()
    async for chunk in response.aiter_bytes():
        if len(data) + len(chunk) > MAX_BYTES:
            raise PageError("The web page is larger than 5 MB.")
        data.extend(chunk)
    return bytes(data)


async def _fetch(raw: str) -> tuple[bytes, str]:
    url = httpx.URL(raw)
    for hop in range(MAX_REDIRECTS + 1):
        if len(str(url)) > 2048:
            raise PageError("The page address is too long. Try a shorter direct link.")
        addresses = await resolve_page(url)
        headers = {"Host": url.netloc.decode("ascii"), "Accept-Encoding": "identity"}
        # A fresh client per hop prevents cookie and TLS connection reuse across origins.
        async with httpx.AsyncClient(trust_env=False, follow_redirects=False,
                                     timeout=httpx.Timeout(8, connect=4)) as client:
            candidates = addresses[:2]
            for ip in candidates:
                try:
                    async with client.stream(
                        "GET", url.copy_with(host=ip), headers=headers,
                        extensions={"sni_hostname": url.raw_host.decode("ascii")},
                    ) as response:
                        if response.status_code in (301, 302, 303, 307, 308):
                            location = response.headers.get("location")
                            if not location or hop == MAX_REDIRECTS:
                                raise PageError("Too many or invalid redirects. Use a direct page link.")
                            target = url.join(location)
                            if url.scheme == "https" and target.scheme != "https":
                                raise PageError("Use a direct HTTPS link without an insecure redirect.")
                            url = target
                            break
                        response.raise_for_status()
                        mime = response.headers.get("content-type", "").split(";")[0].strip().lower()
                        if mime not in ("text/html", "text/plain"):
                            raise PageError("Use an HTML or plain-text page.")
                        return await bounded_body(response), mime
                except (httpx.ConnectError, httpx.ConnectTimeout):
                    if ip == candidates[-1]:
                        raise
    raise PageError("Use a direct public page link.")


async def fetch_page(raw: str) -> tuple[bytes, str]:
    try:
        async with asyncio.timeout(PAGE_TIMEOUT):
            return await _fetch(raw)
    except (PageError, httpx.HTTPStatusError):
        raise
    except (TimeoutError, httpx.TimeoutException) as exc:
        raise PageError("The page took too long. Try again or upload the text.") from exc
    except (ValueError, OSError, httpx.InvalidURL, httpx.HTTPError) as exc:
        raise PageError("Could not read this address. Try another public page.") from exc
