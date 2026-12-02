"""Ephemeral checkout service reachable only through a run-owned loopback port."""

import asyncio
import socket
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, nullcontext

import httpx
import uvicorn
from fastapi import FastAPI, HTTPException, Response

from app.schemas import Fault


def checkout_service() -> FastAPI:
    app = FastAPI(openapi_url=None)
    stock = 10
    orders: set[int] = set()
    lock = asyncio.Lock()

    @app.post("/orders/{number}")
    async def order(number: int) -> dict:
        nonlocal stock
        async with lock:
            if stock and number not in orders:
                stock -= 1
                orders.add(number)
            return {"accepted": number in orders, "number": number}

    @app.get("/observations")
    async def observations() -> dict:
        async with lock:
            return {
                "stock": stock,
                "orders": len(orders),
                "inventory_accounted": stock + len(orders),
            }

    return app


def http_fault_proxy(
    upstream: httpx.AsyncClient, fault: Fault, observed: list[str]
) -> FastAPI:
    app = FastAPI(openapi_url=None)

    @app.post("/orders/{number}", response_model=None)
    async def order(number: int) -> dict | Response:
        if fault.type == "http_error":
            observed.append(fault.type)
            raise HTTPException(503, "Injected fixture failure")
        if fault.type in {"latency", "timeout"}:
            observed.append(fault.type)
            await asyncio.sleep(fault.duration_ms / 1000)
            if fault.type == "timeout":
                raise HTTPException(504, "Injected fixture timeout")

        reply = await upstream.post(f"/orders/{number}")
        reply.raise_for_status()
        if fault.type == "malformed_json":
            observed.append(fault.type)
            return Response(content="{", media_type="application/json")
        body = reply.json()
        if fault.type == "missing_field":
            observed.append(fault.type)
            del body["accepted"]
        if fault.type == "changed_type":
            observed.append(fault.type)
            body["accepted"] = str(body["accepted"])
        return body

    @app.get("/observations")
    async def observe() -> dict:
        reply = await upstream.get("/observations")
        reply.raise_for_status()
        return reply.json()

    return app


class FixtureServer(uvicorn.Server):
    # This server shares the worker process. Signal ownership stays with the worker.
    @asynccontextmanager
    async def fixture_client(
        self, listener: socket.socket
    ) -> AsyncIterator[httpx.AsyncClient]:
        server = asyncio.create_task(self.serve(sockets=[listener]))
        port = listener.getsockname()[1]
        try:
            async with asyncio.timeout(3):
                while not self.started:
                    if server.done():
                        await server
                        raise RuntimeError("Fixture failed to start")
                    await asyncio.sleep(0.01)
            async with httpx.AsyncClient(
                base_url=f"http://127.0.0.1:{port}",
                trust_env=False,
                follow_redirects=False,
                timeout=2,
            ) as client:
                yield client
        finally:
            self.should_exit = True
            try:
                async with asyncio.timeout(3):
                    await server
            finally:
                listener.close()

    def capture_signals(self):
        return nullcontext()


@asynccontextmanager
async def checkout_sandbox(
    faults: list[Fault], observed: list[str]
) -> AsyncIterator[httpx.AsyncClient]:
    async with fixture_sandbox(checkout_service()) as client:
        if not faults:
            yield client
            return
        async with fixture_sandbox(
            http_fault_proxy(client, faults[0], observed)
        ) as proxy:
            yield proxy


@asynccontextmanager
async def fixture_sandbox(app: FastAPI) -> AsyncIterator[httpx.AsyncClient]:
    server = FixtureServer(
        uvicorn.Config(
            app,
            lifespan="off",
            access_log=False,
            log_config=None,
            timeout_graceful_shutdown=1,
        )
    )
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(socket.SOMAXCONN)
        listener.setblocking(False)
        async with server.fixture_client(listener) as client:
            yield client
