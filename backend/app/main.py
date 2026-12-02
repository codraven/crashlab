from fastapi import FastAPI
from app.schemas import Experiment

app = FastAPI(title="CrashLab", version="0.1.0")

@app.get("/api/v1/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

@app.post("/api/v1/experiments/validate")
def validate_experiment(experiment: Experiment) -> dict[str, str]:
    return {"status": "schema_valid", "name": experiment.name}

from app.project_api import router as project_router
app.include_router(project_router)
