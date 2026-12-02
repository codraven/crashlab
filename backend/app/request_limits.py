"""Bound local API writes and reject cross-origin browser submission."""

import asyncio

from starlette.datastructures import Headers
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

BODY_LIMIT = 65536


class LocalWriteLimits:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if (
            scope["type"] != "http"
            or not scope["path"].startswith("/api/")
            or scope["method"] in {"GET", "HEAD", "OPTIONS"}
        ):
            await self.app(scope, receive, send)
            return

        headers = Headers(scope=scope)
        origin = headers.get("origin")
        expected = f"{scope['scheme']}://{headers.get('host', '')}"
        if (origin is not None and origin != expected) or headers.get(
            "sec-fetch-site"
        ) == "cross-site":
            await JSONResponse({"detail": "Cross-origin write rejected"}, 403)(
                scope, receive, send
            )
            return

        payload = bytearray()
        try:
            async with asyncio.timeout(10):
                while True:
                    message = await receive()
                    if message["type"] == "http.disconnect":
                        return
                    chunk = message.get("body", b"")
                    if len(payload) + len(chunk) > BODY_LIMIT:
                        await JSONResponse({"detail": "Request exceeds 64 KiB"}, 413)(
                            scope, receive, send
                        )
                        return
                    payload.extend(chunk)
                    if not message.get("more_body", False):
                        break
        except TimeoutError:
            await JSONResponse({"detail": "Request body timed out"}, 408)(
                scope, receive, send
            )
            return

        sent = False

        async def replay_body() -> Message:
            nonlocal sent
            if sent:
                return await receive()
            sent = True
            return {"type": "http.request", "body": bytes(payload), "more_body": False}

        await self.app(scope, replay_body, send)
