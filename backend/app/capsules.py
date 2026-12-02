"""Portable, bounded JSON capsules for the built-in fixture."""

from typing import Literal

from pydantic import Field

from app.evidence import ExecutionEvidence
from app.schemas import Experiment, Rule, StrictModel

Observation = Literal["stock", "orders", "inventory_accounted", "compatible_responses"]


class PortableExperiment(Experiment):
    name: Literal["Checkout replay"] = "Checkout replay"
    fixture: Literal["checkout"] = "checkout"


class PortableRule(Rule):
    name: Literal["Checkout assertion"] = "Checkout assertion"
    observation: Observation
    expected: int | float | bool | None


class PortableContract(StrictModel):
    name: Literal["Checkout contract"] = "Checkout contract"
    rules: list[PortableRule] = Field(min_length=1, max_length=32)


class Capsule(StrictModel):
    version: Literal[1]
    experiment: PortableExperiment
    contract: PortableContract
    evidence: ExecutionEvidence
