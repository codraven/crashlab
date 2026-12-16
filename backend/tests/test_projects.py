from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.projects import Base, ProjectCreate, create_project, list_projects

def test_project_persistence():
    engine = create_engine('sqlite://')
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        project = create_project(session, ProjectCreate(name=' Checkout '))
        assert project.name == 'Checkout'
    with Session(engine) as session:
        assert list_projects(session) == [project]
    engine.dispose()
