"""Bounded seeded coverage of the checkout workload/fault matrix."""

from itertools import product
from random import Random
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field

from app.schemas import Experiment, Fault, StrictModel

Mode = Literal[
    "control",
    "missing_field",
    "changed_type",
    "malformed_json",
    "http_error",
    "latency",
    "timeout",
    "reset",
]


class Exploration(StrictModel):
    seed: int = Field(ge=0, le=4294967295)
    concurrency_levels: list[Annotated[int, Field(ge=1, le=20)]] = Field(
        min_length=1, max_length=8
    )
    faults: list[Mode] = Field(min_length=1, max_length=8)
    max_scenarios: int = Field(default=12, ge=1, le=24)


class ExplorationRequest(Exploration):
    contract_id: UUID = Field(strict=False)


def plan_exploration(matrix: Exploration) -> list[Experiment]:
    combinations = list(
        product(dict.fromkeys(matrix.concurrency_levels), dict.fromkeys(matrix.faults))
    )
    Random(matrix.seed).shuffle(combinations)
    durations = {"latency": 150, "timeout": 1000}
    return [
        Experiment(
            name=f"Checkout · {concurrency} concurrent · {mode}",
            seed=matrix.seed,
            fixture="checkout",
            concurrency=concurrency,
            timeout_seconds=10,
            faults=[]
            if mode == "control"
            else [
                Fault(target="checkout", type=mode, duration_ms=durations.get(mode, 1))
            ],
        )
        for concurrency, mode in combinations[: matrix.max_scenarios]
    ]
