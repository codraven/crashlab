from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select

from app.project_api import DB
from app.projects import Project
from app.records import Definition, Run
from app.schemas import Contract, Experiment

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
    if db.get_bind().dialect.name != "postgresql":
        raise HTTPException(503, "Execution requires PostgreSQL")
    configuration = Experiment.model_validate(experiment.document)
    if configuration.fixture != "checkout":
        raise HTTPException(422, "Select the built-in checkout fixture")
    if len(configuration.faults) > 1 or any(
        fault.target != "checkout"
        or fault.type
        not in {
            "http_error",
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
    run = Run(
        project_id=project_id,
        experiment_id=experiment_id,
        snapshot={"experiment": experiment.document, "contract": contract.document},
    )
    db.add(run)
    db.flush()
    result = RunView.model_validate(run)
    db.commit()
    return result
