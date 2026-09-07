from fastapi import APIRouter, HTTPException, Query
from sqlmodel import select
from typing import Annotated
from ..database import SessionDep
from ..models.member import Member, MemberPublic, MemberCreate, MemberUpdate
from datetime import date
from sqlalchemy import func
from ..services.Member import MemberService

router = APIRouter()

@router.post("/", response_model=MemberPublic)
def create_member(member : MemberCreate, session : SessionDep) -> MemberPublic :
    db_member = Member.model_validate(member)
    session.add(db_member)
    session.commit()
    session.refresh(db_member)
    return db_member

@router.get("/")
def read_members(
    session: SessionDep,
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(le=100)] = 10,
    date1: date | None = None,
    date2: date | None = None,
    search: str | None = None
) -> dict:
    member_service = MemberService(session)
    result = member_service.get_all(date1, date2, limit, page, search)
    return result

@router.get("/{member_id}", response_model=MemberPublic)
def read_member(member_id: int, session: SessionDep):
    member = session.get(Member, member_id)
    if not member:
        raise HTTPException(status_code=404, detail="member not found")
    return member

@router.patch("/{member_id}", response_model=MemberPublic)
def update_member(member_id: int, member: MemberUpdate, session: SessionDep):
    member_db = session.get(Member, member_id)
    if not member_db:
        raise HTTPException(status_code=404, detail="member not found")
    member_dadta = member.model_dump(exclude_unset=True)
    member_db.sqlmodel_update(member_dadta)
    session.add(member_db)
    session.commit()
    session.refresh(member_db)
    return member_db


@router.delete("/{member_id}")
def delete_member(member_id: int, session: SessionDep):
    member = session.get(Member, member_id)
    if not member:
        raise HTTPException(status_code=404, detail="member not found")
    session.delete(member)
    session.commit()
    return {"ok": True}
