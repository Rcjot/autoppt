from fastapi import APIRouter, HTTPException, Query
from sqlmodel import select, exists
from typing import Annotated
from ..database import SessionDep
from ..models.marriage import Marriage, MarriagePublic, MarriageCreate, MarriageUpdate
from ..models.member import Member
from ..services.Marriage import MarriageService
from datetime import date


router = APIRouter()

@router.get("/")
def read_marriages(
    session: SessionDep,
    page: int | None = None,
    limit: Annotated[int, Query(le=100)] = 3,
    date1: date | None = None,
    date2: date | None = None
) -> list[dict]:
    marriage_service = MarriageService(session)
    marriages = marriage_service.get_all(date1, date2, limit, page)
    # marriages = marriage_service.get_marriages_by_month(date1, date2)
    return marriages

@router.post("/", response_model=MarriagePublic)
def create_marriage(marriage : MarriageCreate, session : SessionDep) -> MarriagePublic :
    husband = session.get(Member, marriage.husband_id)
    if not husband :
        raise HTTPException(status_code=404, detail="member not found")

    wife = session.get(Member, marriage.wife_id)
    if not wife :
        raise HTTPException(status_code=404, detail="member not found")

    marriage_service = MarriageService(session)
    already_married = marriage_service.check_married(marriage)
    if already_married:
        raise HTTPException(status_code=400, detail="member already married")

    db_marriage = Marriage.model_validate(marriage)
    session.add(db_marriage)
    session.commit()
    session.refresh(db_marriage)
    return db_marriage

@router.patch("/", response_model=MarriagePublic)
def update_marriage(husband_id: int, wife_id: int, marriage_update: MarriageUpdate, session: SessionDep) :
    marriage_service = MarriageService(session)

    marriage_db = marriage_service.get_marriage(husband_id, wife_id)
    if not marriage_db :
        raise HTTPException(status_code=400, detail="marriage does not exist")

    marriage_db.marriage_date = marriage_update.marriage_date
    session.add(marriage_db)
    session.commit()
    session.refresh(marriage_db)

    return marriage_db

@router.delete("/")
def delete_marriage(husband_id: int, wife_id: int, session: SessionDep) :
    marriage_service = MarriageService(session)

    marriage_db = marriage_service.get_marriage(husband_id, wife_id)
    if not marriage_db :
        raise HTTPException(status_code=400, detail="marriage does not exist")
    session.delete(marriage_db)
    session.commit()
    return {"ok": True}





