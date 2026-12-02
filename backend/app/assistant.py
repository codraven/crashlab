"""Optional local-model suggestions. Model output is data and cannot enqueue a run."""

import asyncio
import json
import os
from typing import Literal

import httpx
from pydantic import Field

from app.capsules import PortableContract, PortableExperiment
from app.schemas import StrictModel


class ProposalRequest(StrictModel):
    objective: str = Field(min_length=1, max_length=1000)


class Proposal(StrictModel):
    experiment: PortableExperiment
    contract: PortableContract
    approval_required: Literal[True] = True


def local_model() -> str | None:
    return os.environ.get("CRASHLAB_LOCAL_AI_MODEL") or None


async def suggest(model: str, objective: str) -> Proposal:
    async with (
        asyncio.timeout(50),
        httpx.AsyncClient(
            base_url="http://127.0.0.1:11434",
            trust_env=False,
            follow_redirects=False,
            timeout=45,
        ) as client,
        client.stream(
            "POST",
            "/api/chat",
            json={
                "model": model,
                "stream": False,
                "format": Proposal.model_json_schema(),
                "options": {"num_predict": 800, "temperature": 0},
                "messages": [
                    {
                        "role": "system",
                        "content": "Suggest one CrashLab experiment on a built-in isolated checkout or wallet fixture and one scalar contract using the supplied JSON schema. Only use the known fixture observations.",
                    },
                    {"role": "user", "content": objective},
                ],
            },
        ) as response,
    ):
        response.raise_for_status()
        data = bytearray()
        async for chunk in response.aiter_bytes():
            if len(data) + len(chunk) > 16384:
                raise ValueError("Local model exceeded the response size bound")
            data.extend(chunk)
        envelope = json.loads(data)
        return Proposal.model_validate_json(envelope["message"]["content"])
