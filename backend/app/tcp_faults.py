"""Dedicated localhost Toxiproxy controller for the built-in checkout."""

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from urllib.parse import urlsplit

import httpx

CONTROLLER = "http://127.0.0.1:8474"
PROXY = "/proxies/crashlab-checkout"


def tcp_enabled() -> bool:
    return os.environ.get("CRASHLAB_ENABLE_LOCAL_TOXIPROXY") == "1"


class ProxyCleanupError(RuntimeError):
    """The controller could not prove that the reserved listener was removed."""


async def clear_proxy(controller: httpx.AsyncClient) -> None:
    try:
        response = await controller.delete(PROXY)
        if response.status_code not in {204, 404}:
            raise ProxyCleanupError("Unexpected proxy cleanup response")
        if (await controller.get(PROXY)).status_code != 404:
            raise ProxyCleanupError("Could not verify proxy cleanup")
    except httpx.HTTPError as error:
        raise ProxyCleanupError(
            "Could not reach the dedicated proxy controller"
        ) from error


@asynccontextmanager
async def reset_proxy(upstream: httpx.URL) -> AsyncIterator[httpx.AsyncClient]:
    if not tcp_enabled() or upstream.host != "127.0.0.1" or upstream.port is None:
        raise RuntimeError("TCP faults require the dedicated local controller")
    async with httpx.AsyncClient(
        base_url=CONTROLLER, trust_env=False, follow_redirects=False, timeout=2
    ) as controller:
        # Reconcile the reserved proxy before the next TCP run, including after a crash.
        await clear_proxy(controller)
        try:
            created = await controller.post(
                "/proxies",
                json={
                    "name": "crashlab-checkout",
                    "listen": "127.0.0.1:0",
                    "upstream": f"127.0.0.1:{upstream.port}",
                    "enabled": True,
                },
            )
            created.raise_for_status()
            address = urlsplit(f"http://{created.json()['listen']}")
            if address.hostname != "127.0.0.1" or not address.port:
                raise RuntimeError("Proxy listener is outside the fixture boundary")
            toxic = await controller.post(
                f"{PROXY}/toxics",
                json={
                    "name": "checkout-reset",
                    "type": "reset_peer",
                    "stream": "upstream",
                    "toxicity": 1,
                    "attributes": {"timeout": 0},
                },
            )
            toxic.raise_for_status()
            async with httpx.AsyncClient(
                base_url=f"http://127.0.0.1:{address.port}",
                trust_env=False,
                follow_redirects=False,
                timeout=0.5,
            ) as client:
                yield client
        finally:
            await clear_proxy(controller)
