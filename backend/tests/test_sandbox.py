import asyncio
from urllib.parse import urlsplit

import pytest

from app.sandbox import checkout_sandbox
from app.worker import execute


@pytest.mark.parametrize(
    "fault,duration",
    [
        ("missing_field", 1),
        ("changed_type", 1),
        ("malformed_json", 1),
        ("http_error", 1),
        ("timeout", 750),
    ],
)
def test_real_http_fault_affects_checkout_compatibility(fault, duration):
    snapshot = {
        "experiment": {
            "name": "Checkout",
            "seed": 0,
            "fixture": "checkout",
            "faults": [{"target": "checkout", "type": fault, "duration_ms": duration}],
        },
        "contract": {
            "name": "Compatibility",
            "rules": [
                {
                    "name": "Response shape",
                    "observation": "compatible_responses",
                    "operator": "eq",
                    "expected": 1,
                }
            ],
        },
    }
    assert asyncio.run(execute(snapshot)).verdict == "failed"


@pytest.mark.parametrize("outcome", ["success", "cancel", "failure"])
def test_sandbox_closes_listener(outcome):
    async def scenario():
        ready = asyncio.Event()
        port = None

        async def serve():
            nonlocal port
            async with checkout_sandbox([], []) as client:
                port = urlsplit(str(client.base_url)).port
                assert (await client.get("/observations")).status_code == 200
                ready.set()
                if outcome == "failure":
                    raise RuntimeError("Workload failed")
                if outcome == "cancel":
                    await asyncio.Future()

        task = asyncio.create_task(serve())
        await asyncio.wait_for(ready.wait(), timeout=4)
        if outcome == "cancel":
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
        elif outcome == "failure":
            with pytest.raises(RuntimeError, match="Workload failed"):
                await task
        else:
            await task
        with pytest.raises(ConnectionRefusedError):
            await asyncio.open_connection("127.0.0.1", port)

    asyncio.run(scenario())


def test_toxiproxy_connection_reset_and_cleanup():
    import httpx

    from app.tcp_faults import CONTROLLER, PROXY, tcp_enabled

    if not tcp_enabled():
        pytest.skip("Dedicated loopback Toxiproxy is disabled")
    snapshot = {
        "experiment": {
            "name": "Checkout",
            "seed": 0,
            "fixture": "checkout",
            "faults": [{"target": "checkout", "type": "reset", "duration_ms": 1}],
        },
        "contract": {
            "name": "Compatibility",
            "rules": [
                {
                    "name": "Response shape",
                    "observation": "compatible_responses",
                    "operator": "eq",
                    "expected": 1,
                }
            ],
        },
    }
    evidence = asyncio.run(execute(snapshot))
    assert evidence.verdict == "failed"
    assert evidence.connection_errors == evidence.fault_hits == 1
    with httpx.Client(base_url=CONTROLLER, trust_env=False, timeout=2) as client:
        assert client.get(PROXY).status_code == 404


def test_tcp_cleanup_failure_blocks_new_proxy(monkeypatch):
    import httpx

    from app.tcp_faults import PROXY, ProxyCleanupError, reset_proxy

    attempts = []
    make_client = httpx.AsyncClient

    def respond(request):
        attempts.append((request.method, request.url.path))
        return httpx.Response(503)

    def client(**options):
        return make_client(transport=httpx.MockTransport(respond), **options)

    monkeypatch.setenv("CRASHLAB_ENABLE_LOCAL_TOXIPROXY", "1")
    monkeypatch.setattr(httpx, "AsyncClient", client)

    async def scenario():
        async with reset_proxy(httpx.URL("http://127.0.0.1:12345")):
            pytest.fail("A proxy was created following failed cleanup")

    with pytest.raises(ProxyCleanupError):
        asyncio.run(scenario())
    assert attempts == [("DELETE", PROXY)]
