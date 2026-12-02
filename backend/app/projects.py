from uuid import UUID, uuid4
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import String, Uuid, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

class Base(DeclarativeBase):
    pass

class Project(Base):
    __tablename__ = 'projects'
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(100), nullable=False)

class ProjectCreate(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=100)

class ProjectView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str

def create_project(session: Session, data: ProjectCreate) -> ProjectView:
    project = Project(name=data.name)
    session.add(project)
    session.flush()
    result = ProjectView.model_validate(project)
    session.commit()
    return result

def list_projects(session: Session, limit: int = 100, offset: int = 0) -> list[ProjectView]:
    rows = session.scalars(select(Project).order_by(Project.id).offset(offset).limit(limit))
    return [ProjectView.model_validate(row) for row in rows]
