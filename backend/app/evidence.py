from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.verification import AssertionResult

Verdict = Literal["passed", "failed", "inconclusive"]


class CheckEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    rule_index: int = Field(ge=0, le=31)
    observed_value: int | None = None
    result: AssertionResult


class ExecutionEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    verdict: Verdict = "inconclusive"
    fault_type: (
        Literal[
            "timeout",
            "latency",
            "reset",
            "http_error",
            "missing_field",
            "changed_type",
            "malformed_json",
        ]
        | None
    ) = None
    fixture_reachable_after_fault: bool | None = None
    cleanup_failed: bool = False
    fault_hits: int = Field(default=0, ge=0, le=20)
    response_count: int = Field(default=0, ge=0, le=20)
    connection_errors: int = Field(default=0, ge=0, le=20)
    response_timeouts: int = Field(default=0, ge=0, le=20)
    assertions: list[CheckEvidence] = Field(default_factory=list, max_length=32)
