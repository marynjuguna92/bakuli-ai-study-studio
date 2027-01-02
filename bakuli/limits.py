"""Small, single-event-loop pilot limits, applied before request parsing."""
import asyncio
from collections import deque
from time import monotonic

from starlette.datastructures import Headers
from starlette.responses import JSONResponse

from bakuli.public_web import MAX_BYTES


class PilotLimits:
    def __init__(self, app, *, per_client=40, total=120, concurrent=4):
        self.app = app
        self.per_client = per_client
        self.total = total
        self.concurrent = concurrent
        self.recent = deque()
        self.active = 0

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "POST":
            return await self.app(scope, receive, send)

        async def reject(status, message, retry=None):
            headers = {"Retry-After": str(retry)} if retry else {}
            response = JSONResponse({"detail": message}, status_code=status, headers=headers)
            await response(scope, receive, send)

        # Use only the server's client address. Do not parse forwarding headers here.
        client = (scope.get("client") or ("unknown",))[0]
        now = monotonic()
        while self.recent and self.recent[0][0] <= now - 60:
            self.recent.popleft()
        if (len(self.recent) >= self.total
                or sum(addr == client for _, addr in self.recent) >= self.per_client):
            return await reject(429, "Too many requests. Please wait one minute and try again.", 60)
        self.recent.append((now, client))
        if self.active >= self.concurrent:
            return await reject(503, "The study studio is busy. Please retry in a few seconds.", 5)

        path = scope["path"].rstrip("/")
        limit = {"/api/materials/file": MAX_BYTES + 65536,
                 "/api/materials/restore": 2500000,
                 "/api/recall/answer": 160000}.get(path, 32768)
        length = Headers(scope=scope).get("content-length")
        too_large = "This request is too large. Use a smaller file or shorter text."
        if length is not None:
            if len(length) > 16 or not length.isascii() or not length.isdigit():
                return await reject(400, "Invalid request size.")
            if int(length) > limit:
                return await reject(413, too_large)

        self.active += 1
        try:
            # Count actual bytes even for chunked uploads before multipart parsing.
            body = bytearray()
            try:
                async with asyncio.timeout(30):
                    while True:
                        message = await receive()
                        if message["type"] == "http.disconnect":
                            return
                        chunk = message.get("body", b"")
                        if len(body) + len(chunk) > limit:
                            return await reject(413, too_large)
                        body.extend(chunk)
                        if not message.get("more_body"):
                            break
            except TimeoutError:
                return await reject(408, "Upload took too long. Please retry with a smaller request.")

            async def replay():
                nonlocal body
                if body is None:
                    return await receive()
                data, body = bytes(body), None
                return {"type": "http.request", "body": data, "more_body": False}

            await self.app(scope, replay, send)
        finally:
            self.active -= 1
