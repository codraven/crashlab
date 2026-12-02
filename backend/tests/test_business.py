import asyncio

import pytest

from app.business import WORKLOADS
from app.worker import execute


@pytest.mark.parametrize("scenario", list(WORKLOADS))
def test_seeded_business_invariant_and_corrected_control(scenario):
    workload = WORKLOADS[scenario]
    snapshot = {
        "experiment": {
            "name": scenario,
            "seed": 0,
            "fixture": workload.fixture,
            "scenario": scenario,
        },
        "contract": {
            "name": scenario,
            "rules": [
                {
                    "name": workload.observation,
                    "observation": workload.observation,
                    "operator": workload.operator,
                    "expected": workload.expected,
                }
            ],
        },
    }
    assert asyncio.run(execute(snapshot)).verdict == "passed"
    snapshot["experiment"]["seeded_defect"] = True
    evidence = asyncio.run(execute(snapshot))
    assert evidence.verdict == "failed"
    assert evidence.response_count == len(workload.requests)
