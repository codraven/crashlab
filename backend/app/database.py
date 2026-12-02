import os
from functools import lru_cache
from collections.abc import Iterator
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session
from fastapi import HTTPException

@lru_cache(maxsize=1)
def get_engine() -> Engine:
    url = os.environ.get('CRASHLAB_DATABASE_URL')
    if not url:
        raise HTTPException(503, 'Database not configured')
    return create_engine(url, pool_pre_ping=True)

def get_session() -> Iterator[Session]:
    with Session(get_engine()) as session:
        yield session
