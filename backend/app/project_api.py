from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_session
from app.projects import Project, ProjectCreate, ProjectView, create_project, list_projects

router = APIRouter(prefix='/api/v1/projects', tags=['projects'])
DB = Annotated[Session, Depends(get_session)]

@router.post('', response_model=ProjectView, status_code=201)
def create(data: ProjectCreate, db: DB):
    return create_project(db, data)

@router.get('', response_model=list[ProjectView])
def listing(db: DB, limit: Annotated[int, Query(ge=1, le=100)] = 100, offset: Annotated[int, Query(ge=0)] = 0):
    return list_projects(db, limit, offset)

@router.get('/{project_id}', response_model=ProjectView)
def detail(project_id: UUID, db: DB):
    project = db.get(Project, project_id)
    if project is None:
        raise HTTPException(404, 'Project not found')
    return ProjectView.model_validate(project)
