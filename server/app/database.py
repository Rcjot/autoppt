from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, SQLModel, Session, create_engine, select
from config import settings
from .models import *

psql_url = settings.DATABASE_URL

engine = create_engine(psql_url, echo=True)

async def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
    
def get_session() :
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]


