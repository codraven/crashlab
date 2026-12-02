from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

class Fault(StrictModel):
    target: str = Field(pattern=r"^[a-zA-Z0-9_-]+$", max_length=80)
    type: Literal["timeout", "latency", "reset", "http_error", "missing_field"]
    duration_ms: int = Field(ge=1, le=120000)

class Experiment(StrictModel):
    name: str = Field(min_length=1, max_length=100)
    seed: int = Field(ge=0, le=4294967295)
    timeout_seconds: int = Field(default=120, ge=1, le=120)
    concurrency: int = Field(default=1, ge=1, le=20)
    faults: list[Fault] = Field(default_factory=list, max_length=2)
