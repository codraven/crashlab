import asyncio
from collections.abc import AsyncIterator
from datetime import UTC, datetime
from typing import Annotated, Literal
from uuid import UUID

import httpx
from fastapi import APIRouter, Header, HTTPException, Query, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, ValidationError
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.assistant import Proposal, ProposalRequest, local_model, suggest
from app.business import WORKLOADS, Scenario
from app.capsules import Capsule, PortableContract, PortableExperiment
from app.database import get_engine
from app.evidence import ExecutionEvidence
from app.exploration import Exploration, ExplorationRequest, plan_exploration
from app.project_api import DB
from app.projects import Project
from app.records import Definition, Run
from app.schemas import Contract, Experiment, Rule, StrictModel
from app.tcp_faults import tcp_enabled
from app.worker import QUEUE_LOCK

router = APIRouter(prefix="/api/v1/projects/{project_id}", tags=["control plane"])
Kind = Literal["experiment", "contract"]
Offset = Annotated[int, Query(ge=0)]
Limit = Annotated[int, Query(ge=1, le=100)]


class DefinitionView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    project_id: UUID
    kind: Kind
    document: dict


class RunView(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    project_id: UUID
    experiment_id: UUID
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    status: str
    verdict: str | None
    cancel_requested: bool


def require_project(db: DB, project_id: UUID) -> None:
    if db.get(Project, project_id) is None:
        raise HTTPException(404, "Project not found")


def save_definition(
    db: DB, project_id: UUID, kind: Kind, body: Contract | Experiment
) -> DefinitionView:
    require_project(db, project_id)
    definition = Definition(
        project_id=project_id, kind=kind, document=body.model_dump(mode="json")
    )
    db.add(definition)
    db.flush()
    result = DefinitionView.model_validate(definition)
    db.commit()
    return result


def list_definitions(
    db: DB, project_id: UUID, kind: Kind, offset: int, limit: int
) -> list[DefinitionView]:
    require_project(db, project_id)
    query = (
        select(Definition)
        .where(Definition.project_id == project_id, Definition.kind == kind)
        .order_by(Definition.id)
        .offset(offset)
        .limit(limit)
    )
    return [DefinitionView.model_validate(row) for row in db.scalars(query)]


@router.post("/experiments", status_code=201)
def create_experiment(project_id: UUID, body: Experiment, db: DB) -> DefinitionView:
    return save_definition(db, project_id, "experiment", body)


@router.get("/experiments")
def experiments(
    project_id: UUID, db: DB, offset: Offset = 0, limit: Limit = 100
) -> list[DefinitionView]:
    return list_definitions(db, project_id, "experiment", offset, limit)


@router.post("/contracts", status_code=201)
def create_contract(project_id: UUID, body: Contract, db: DB) -> DefinitionView:
    return save_definition(db, project_id, "contract", body)


@router.get("/contracts")
def contracts(
    project_id: UUID, db: DB, offset: Offset = 0, limit: Limit = 100
) -> list[DefinitionView]:
    return list_definitions(db, project_id, "contract", offset, limit)


@router.get("/runs")
def runs(
    project_id: UUID, db: DB, offset: Offset = 0, limit: Limit = 100
) -> list[RunView]:
    require_project(db, project_id)
    query = (
        select(Run)
        .where(Run.project_id == project_id)
        .order_by(Run.created_at.desc(), Run.id)
        .offset(offset)
        .limit(limit)
    )
    return [RunView.model_validate(run) for run in db.scalars(query)]


@router.get("/runs/{run_id}")
def get_run(project_id: UUID, run_id: UUID, db: DB) -> RunView:
    run = db.scalar(select(Run).where(Run.id == run_id, Run.project_id == project_id))
    if run is None:
        raise HTTPException(404, "Run not found")
    return RunView.model_validate(run)


@router.get("/runs/{run_id}/evidence")
def run_evidence(project_id: UUID, run_id: UUID, db: DB) -> ExecutionEvidence | None:
    run = db.scalar(select(Run).where(Run.id == run_id, Run.project_id == project_id))
    if run is None:
        raise HTTPException(404, "Run not found")
    return (
        ExecutionEvidence.model_validate(run.evidence)
        if run.evidence is not None
        else None
    )


def load_run(project_id: UUID, run_id: UUID) -> RunView:
    with Session(get_engine()) as db:
        return get_run(project_id, run_id, db)


async def run_events(run: RunView, after: int) -> AsyncIterator[str]:
    while True:
        terminal = run.status in {"completed", "cancelled", "error"}
        if after < 1:
            yield f'id: 1\nevent: queued\ndata: "{run.created_at.isoformat()}"\n\n'
            after = 1
        if after < 2 and run.started_at is not None:
            yield f'id: 2\nevent: running\ndata: "{run.started_at.isoformat()}"\n\n'
            after = 2
        if terminal:
            if after < 3:
                yield f"id: 3\nevent: finished\ndata: {run.model_dump_json()}\n\n"
            return
        await asyncio.sleep(0.5)
        run = await asyncio.to_thread(load_run, run.project_id, run.id)


@router.get("/runs/{run_id}/events")
async def stream_run(
    project_id: UUID,
    run_id: UUID,
    last_event_id: Annotated[int, Header(ge=0, le=3)] = 0,
) -> StreamingResponse:
    run = await asyncio.to_thread(load_run, project_id, run_id)
    return StreamingResponse(
        run_events(run, last_event_id),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.post("/runs/{run_id}/cancel")
def cancel_run(project_id: UUID, run_id: UUID, db: DB) -> RunView:
    run = db.scalar(
        select(Run)
        .where(Run.id == run_id, Run.project_id == project_id)
        .with_for_update()
    )
    if run is None:
        raise HTTPException(404, "Run not found")
    if run.status == "queued":
        run.status = "cancelled"
        run.finished_at = datetime.now(UTC)
        run.verdict = "inconclusive"
        run.cancel_requested = True
    if run.status == "running":
        run.cancel_requested = True
    result = RunView.model_validate(run)
    db.commit()
    return result


class RunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    contract_id: UUID


@router.post("/experiments/{experiment_id}/runs", status_code=202)
def queue_run(
    project_id: UUID, experiment_id: UUID, body: RunRequest, db: DB
) -> RunView:
    experiment = db.get(Definition, experiment_id)
    contract = db.get(Definition, body.contract_id)
    if (
        experiment is None
        or experiment.project_id != project_id
        or experiment.kind != "experiment"
        or contract is None
        or contract.project_id != project_id
        or contract.kind != "contract"
    ):
        raise HTTPException(404, "Experiment or contract not found")
    configuration = Experiment.model_validate(experiment.document)
    validate_fixture(configuration)
    return enqueue(db, project_id, experiment, contract.document)


def validate_fixture(configuration: Experiment) -> None:
    if configuration.scenario is not None:
        if (
            WORKLOADS[configuration.scenario].fixture != configuration.fixture
            or configuration.faults
        ):
            raise HTTPException(
                422,
                "Select a matching built-in business fixture without transport faults",
            )
        return
    if configuration.seeded_defect:
        raise HTTPException(
            422, "Select a business scenario before enabling a seeded defect"
        )
    if configuration.fixture != "checkout":
        raise HTTPException(422, "Select the built-in checkout fixture")
    if len(configuration.faults) > 1 or any(
        fault.target != "checkout"
        or fault.type
        not in {
            "http_error",
            "reset",
            "missing_field",
            "changed_type",
            "malformed_json",
            "latency",
            "timeout",
        }
        or not 1 <= fault.duration_ms <= 5000
        or (fault.type == "timeout" and fault.duration_ms < 750)
        or (fault.type == "latency" and fault.duration_ms >= 500)
        for fault in configuration.faults
    ):
        raise HTTPException(
            422, "Fault is outside the checkout fixture's supported bounds"
        )
    if (
        any(fault.type == "reset" for fault in configuration.faults)
        and not tcp_enabled()
    ):
        raise HTTPException(503, "The dedicated local TCP controller is disabled")


def reserve_queue_capacity(db: DB, count: int) -> None:
    if db.get_bind().dialect.name != "postgresql":
        raise HTTPException(503, "Execution requires PostgreSQL")
    db.execute(select(func.pg_advisory_xact_lock(QUEUE_LOCK)))
    pending = db.scalar(
        select(func.count()).select_from(Run).where(Run.status == "queued")
    )
    if pending + count > 100:
        raise HTTPException(429, "Execution queue is full")


def create_run(
    db: DB, project_id: UUID, experiment: Definition, contract: dict
) -> RunView:
    run = Run(
        project_id=project_id,
        experiment_id=experiment.id,
        snapshot={"experiment": experiment.document, "contract": contract},
    )
    db.add(run)
    db.flush()
    return RunView.model_validate(run)


def enqueue(
    db: DB, project_id: UUID, experiment: Definition, contract: dict
) -> RunView:
    reserve_queue_capacity(db, 1)
    result = create_run(db, project_id, experiment, contract)
    db.commit()
    return result


@router.post("/explorations/preview")
def preview_exploration(
    project_id: UUID, matrix: Exploration, db: DB
) -> list[Experiment]:
    require_project(db, project_id)
    experiments = plan_exploration(matrix)
    for experiment in experiments:
        validate_fixture(experiment)
    return experiments


@router.post("/explorations", status_code=202)
def queue_exploration(
    project_id: UUID, matrix: ExplorationRequest, db: DB
) -> list[RunView]:
    contract = db.get(Definition, matrix.contract_id)
    if (
        contract is None
        or contract.kind != "contract"
        or contract.project_id != project_id
    ):
        raise HTTPException(404, "Contract not found")
    configurations = plan_exploration(matrix)
    for configuration in configurations:
        validate_fixture(configuration)
    reserve_queue_capacity(db, len(configurations))
    runs = []
    for configuration in configurations:
        experiment = Definition(
            project_id=project_id,
            kind="experiment",
            document=configuration.model_dump(mode="json"),
        )
        db.add(experiment)
        db.flush()
        runs.append(create_run(db, project_id, experiment, contract.document))
    db.commit()
    return runs


@router.get("/business-scenarios")
def business_scenarios(project_id: UUID, db: DB) -> list[dict]:
    require_project(db, project_id)
    return [
        {
            "scenario": scenario,
            "fixture": workload.fixture,
            "observation": workload.observation,
            "operator": workload.operator,
            "expected": workload.expected,
        }
        for scenario, workload in WORKLOADS.items()
    ]


class BusinessRunRequest(StrictModel):
    seeded_defect: bool = False


@router.post("/business-scenarios/{scenario}/runs", status_code=202)
def queue_business_scenario(
    project_id: UUID, scenario: Scenario, configuration: BusinessRunRequest, db: DB
) -> RunView:
    require_project(db, project_id)
    reserve_queue_capacity(db, 1)
    workload = WORKLOADS[scenario]
    experiment = Experiment(
        name=scenario.replace("_", " ").capitalize(),
        fixture=workload.fixture,
        seed=0,
        scenario=scenario,
        seeded_defect=configuration.seeded_defect,
        timeout_seconds=10,
    )
    contract = Contract(
        name=experiment.name,
        rules=[
            Rule(
                name=workload.observation,
                observation=workload.observation,
                operator=workload.operator,
                expected=workload.expected,
            )
        ],
    )
    definition = Definition(
        project_id=project_id,
        kind="experiment",
        document=experiment.model_dump(mode="json"),
    )
    db.add(definition)
    db.flush()
    result = create_run(db, project_id, definition, contract.model_dump(mode="json"))
    db.commit()
    return result


@router.get("/runs/{run_id}/capsule")
def export_capsule(project_id: UUID, run_id: UUID, db: DB) -> Capsule:
    run = db.scalar(select(Run).where(Run.id == run_id, Run.project_id == project_id))
    if run is None:
        raise HTTPException(404, "Run not found")
    if run.status != "completed" or run.evidence is None:
        raise HTTPException(409, "A completed run with evidence is required")
    label = (
        "Wallet"
        if run.snapshot["experiment"].get("fixture") == "wallet"
        else "Checkout"
    )
    experiment = {**run.snapshot["experiment"], "name": f"{label} replay"}
    contract = {
        "name": f"{label} contract",
        "rules": [
            {**rule, "name": f"{label} assertion"}
            for rule in run.snapshot["contract"]["rules"]
        ],
    }
    try:
        return Capsule(
            version=1,
            experiment=PortableExperiment.model_validate(experiment),
            contract=PortableContract.model_validate(contract),
            evidence=ExecutionEvidence.model_validate(run.evidence),
        )
    except ValidationError:
        raise HTTPException(
            409, "This contract contains non-portable assertions"
        ) from None


class ImportedCapsule(BaseModel):
    experiment_id: UUID
    contract_id: UUID


def store_pair(
    db: DB,
    project_id: UUID,
    experiment: Experiment,
    contract: Contract | PortableContract,
) -> ImportedCapsule:
    require_project(db, project_id)
    definitions = [
        Definition(
            project_id=project_id, kind=kind, document=body.model_dump(mode="json")
        )
        for kind, body in (("experiment", experiment), ("contract", contract))
    ]
    db.add_all(definitions)
    db.flush()
    result = ImportedCapsule(
        experiment_id=definitions[0].id, contract_id=definitions[1].id
    )
    db.commit()
    return result


def store_capsule(project_id: UUID, capsule: Capsule) -> ImportedCapsule:
    with Session(get_engine()) as db:
        return store_pair(db, project_id, capsule.experiment, capsule.contract)


@router.post("/capsules/import", status_code=201)
async def import_capsule(project_id: UUID, request: Request) -> ImportedCapsule:
    if request.headers.get("content-type", "").split(";", 1)[0] != "application/json":
        raise HTTPException(415, "Capsules use application/json")
    payload = bytearray()
    async for chunk in request.stream():
        if len(payload) + len(chunk) > 16384:
            raise HTTPException(413, "Capsule exceeds 16 KiB")
        payload.extend(chunk)
    try:
        capsule = Capsule.model_validate_json(payload)
    except ValidationError:
        raise HTTPException(422, "Invalid capsule schema") from None
    validate_fixture(capsule.experiment)
    return await asyncio.to_thread(store_capsule, project_id, capsule)


@router.get("/assistant")
def assistant_status(project_id: UUID, db: DB) -> dict[str, bool]:
    require_project(db, project_id)
    return {"enabled": local_model() is not None}


@router.post("/assistant/propose")
async def propose(project_id: UUID, request: ProposalRequest) -> Proposal:
    model = local_model()
    if model is None:
        raise HTTPException(503, "The optional local model is disabled")

    def check_project() -> None:
        with Session(get_engine()) as db:
            require_project(db, project_id)

    await asyncio.to_thread(check_project)
    try:
        proposal = await suggest(model, request.objective)
        validate_fixture(proposal.experiment)
    except (
        httpx.HTTPError,
        HTTPException,
        KeyError,
        TimeoutError,
        TypeError,
        ValueError,
    ) as error:
        raise HTTPException(
            502, "The local model did not return a valid proposal"
        ) from error
    return proposal


@router.post("/assistant/approve", status_code=201)
def approve_proposal(project_id: UUID, proposal: Proposal, db: DB) -> ImportedCapsule:
    validate_fixture(proposal.experiment)
    return store_pair(db, project_id, proposal.experiment, proposal.contract)
