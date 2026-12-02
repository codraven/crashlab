"""Measure the supported checkout compatibility and transport cases end to end."""

import json
import time
from uuid import uuid4

from app.cli import local_client

CASES = (
    ("missing_field", 1),
    ("changed_type", 1),
    ("malformed_json", 1),
    ("http_error", 1),
    ("timeout", 750),
    ("reset", 1),
)


def benchmark(api: str = "http://127.0.0.1:4200") -> dict:
    with local_client(api) as http:

        def call(method: str, path: str, body: dict | None = None) -> dict:
            response = http.request(method, path, json=body)
            response.raise_for_status()
            return response.json()

        project_id = call(
            "POST",
            "/api/v1/projects",
            {"name": f"Compatibility benchmark {uuid4().hex[:8]}"},
        )["id"]
        project = f"/api/v1/projects/{project_id}"
        contract = call(
            "POST",
            f"{project}/contracts",
            {
                "name": "Checkout compatibility",
                "rules": [
                    {
                        "name": "Response shape",
                        "observation": "compatible_responses",
                        "operator": "eq",
                        "expected": 1,
                    }
                ],
            },
        )

        def create(faults: list[dict]) -> str:
            return call(
                "POST",
                f"{project}/experiments",
                {
                    "name": faults[0]["type"] if faults else "Control",
                    "fixture": "checkout",
                    "seed": 42,
                    "timeout_seconds": 10,
                    "faults": faults,
                },
            )["id"]

        def execute(experiment: str, contract_id: str) -> tuple[dict, dict]:
            run = call(
                "POST",
                f"{project}/experiments/{experiment}/runs",
                {"contract_id": contract_id},
            )
            url = f"{project}/runs/{run['id']}"
            deadline = time.monotonic() + 15
            while run["status"] in {"queued", "running"}:
                if time.monotonic() > deadline:
                    raise TimeoutError("Run missed the benchmark deadline")
                time.sleep(0.15)
                run = call("GET", url)
            return run, call("GET", url + "/evidence")

        control_id = create([])
        cases = []
        for fault, duration in CASES:
            control, _ = execute(control_id, contract["id"])
            experiment = create(
                [{"target": "checkout", "type": fault, "duration_ms": duration}]
            )
            run, evidence = execute(experiment, contract["id"])
            capsule = call("GET", f"{project}/runs/{run['id']}/capsule")
            imported = call("POST", f"{project}/capsules/import", capsule)
            replay, replay_evidence = execute(
                imported["experiment_id"], imported["contract_id"]
            )
            cases.append(
                {
                    "case": fault,
                    "control": control["verdict"],
                    "detected": run["verdict"] == "failed"
                    and evidence["fault_hits"] == 1,
                    "replayed": replay["status"] == "completed"
                    and replay_evidence == evidence,
                }
            )
        return {"cases": cases}


if __name__ == "__main__":
    print(json.dumps(benchmark(), indent=2))
