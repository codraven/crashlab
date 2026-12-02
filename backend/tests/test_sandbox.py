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


@pytest.mark.parametrize("cancel", [False, True])
def test_sandbox_closes_listener(cancel):
    async def scenario():
        ready = asyncio.Event()
        port = None

        async def serve():
            nonlocal port
            async with checkout_sandbox([], []) as client:
                port = urlsplit(str(client.base_url)).port
                assert (await client.get("/observations")).status_code == 200
                ready.set()
                if cancel:
                    await asyncio.Future()

        task = asyncio.create_task(serve())
        await asyncio.wait_for(ready.wait(), timeout=4)
        if cancel:
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
        else:
            await task
        with pytest.raises(ConnectionRefusedError):
            await asyncio.open_connection("127.0.0.1", port)

    asyncio.run(scenario())
