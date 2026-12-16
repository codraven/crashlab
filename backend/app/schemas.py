from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.business import Fixture, Scenario


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class Fault(StrictModel):
    target: str = Field(pattern=r"^[a-zA-Z0-9_-]+$", max_length=80)
    type: Literal[
        "timeout",
        "latency",
        "reset",
        "http_error",
        "missing_field",
        "changed_type",
        "malformed_json",
    ]
    duration_ms: int = Field(ge=1, le=120000)


class Experiment(StrictModel):
    fixture: Fixture | None = None
    scenario: Scenario | None = None
    seeded_defect: bool = False
    name: str = Field(min_length=1, max_length=100)
    seed: int = Field(ge=0, le=4294967295)
    timeout_seconds: int = Field(default=120, ge=1, le=120)
    concurrency: int = Field(default=1, ge=1, le=20)
    faults: list[Fault] = Field(default_factory=list, max_length=2)


class Rule(StrictModel):
    name: str = Field(min_length=1, max_length=100)
    observation: str = Field(pattern=r"^[a-zA-Z0-9_-]+$", max_length=80)
    operator: Literal["eq", "ne", "ge", "le", "gt", "lt"]
    expected: int | float | str | bool | None


class Contract(StrictModel):
    name: str = Field(min_length=1, max_length=100)
    rules: list[Rule] = Field(min_length=1, max_length=32)
