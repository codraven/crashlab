"""Ephemeral checkout service reachable only through a run-owned loopback port."""

import asyncio
import socket
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, nullcontext

import httpx
import uvicorn
from fastapi import FastAPI, HTTPException, Response

from app.schemas import Fault


def checkout_service(faults: list[Fault], observed: list[str]) -> FastAPI:
    app = FastAPI(openapi_url=None)
    stock = 10
    orders: set[int] = set()
    lock = asyncio.Lock()
    fault = faults[0] if faults else None

    @app.post("/orders/{number}", response_model=None)
    async def order(number: int) -> dict | Response:
        nonlocal stock
        if fault is not None:
            if fault.type == "http_error":
                observed.append(fault.type)
                raise HTTPException(503, "Injected fixture failure")
            if fault.type in {"latency", "timeout"}:
                observed.append(fault.type)
                await asyncio.sleep(fault.duration_ms / 1000)
                if fault.type == "timeout":
                    raise HTTPException(504, "Injected fixture timeout")
        async with lock:
            if stock and number not in orders:
                stock -= 1
                orders.add(number)
            response = {"accepted": number in orders, "number": number}
        if fault is not None and fault.type == "missing_field":
            observed.append(fault.type)
            del response["accepted"]
        if fault is not None and fault.type == "changed_type":
            observed.append(fault.type)
            response["accepted"] = str(response["accepted"])
        if fault is not None and fault.type == "malformed_json":
            observed.append(fault.type)
            return Response(content="{", media_type="application/json")
        return response

    @app.get("/observations")
    async def observations() -> dict:
        async with lock:
            return {
                "stock": stock,
                "orders": len(orders),
                "inventory_accounted": stock + len(orders),
            }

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
    app = checkout_service(faults, observed)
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
