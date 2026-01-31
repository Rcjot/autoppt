from fastapi import Depends, FastAPI, HTTPException, Query
from typing import Annotated
from contextlib import asynccontextmanager
from .routers import members, marriages, ppts
from .database import create_db_and_tables
from sqlmodel import select
from fastapi.middleware.cors import CORSMiddleware
from config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db_and_tables()
    yield
    
app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins= [settings.CLIENT_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]

)


app.include_router(
    members.router,
    prefix="/members",
    tags=["member"]
)
app.include_router(
    marriages.router,
    prefix="/marriages",
    tags=["marriage"]
)

app.include_router(
    ppts.router,
    prefix="/downloads",
    tags=["download"]
)

@app.get("/")
async def root():
    return {"message": "Hello World"}


