from fastapi import APIRouter, HTTPException, Query
from sqlmodel import select
from typing import Annotated
from ..database import SessionDep
from ..models.marriage import Marriage, MarriagePublic, MarriageCreate, MarriageUpdate
from ..models.member import Member
router = APIRouter()


@router.post("/", response_model=MarriagePublic)
def create_marriage(marriage : MarriageCreate, session : SessionDep) -> MarriagePublic :
    husband = session.get(Member, marriage.husband_id)
    if not husband :
        raise HTTPException(status_code=404, detail="member not found")
    wife = session.get(Member, marriage.wife_id)
    if not wife :
        raise HTTPException(status_code=404, detail="member not found")

    db_marriage = Marriage.model_validate(marriage)
    session.add(db_marriage)
    session.commit()
    session.refresh(db_marriage)
    return db_marriage

