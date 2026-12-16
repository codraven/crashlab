"""Pure, deterministic evaluation of scalar business contracts."""
from typing import Literal
from pydantic import BaseModel, ConfigDict

Scalar = int | float | str | bool | None

class AssertionResult(BaseModel):
    model_config = ConfigDict(strict=True)
    verdict: Literal['passed', 'failed', 'inconclusive']
    reason: str

def evaluate(actual: Scalar, expected: Scalar, operator: str) -> AssertionResult:
    if operator not in {'eq', 'ne', 'ge', 'le', 'gt', 'lt'}:
        return AssertionResult(verdict='inconclusive', reason='Unsupported operator')
    if operator in {'eq', 'ne'}:
        equal = type(actual) is type(expected) and actual == expected
        passed = equal if operator == 'eq' else not equal
    else:
        if type(actual) not in (int, float) or type(expected) not in (int, float):
            return AssertionResult(verdict='inconclusive', reason='Numeric operands required')
        import math
        if not math.isfinite(actual) or not math.isfinite(expected):
            return AssertionResult(verdict='inconclusive', reason='Non-finite operand')
        passed = {'ge': actual >= expected, 'le': actual <= expected, 'gt': actual > expected, 'lt': actual < expected}[operator]
    return AssertionResult(verdict='passed' if passed else 'failed', reason='Comparison evaluated')
