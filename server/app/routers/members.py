from fastapi import APIRouter, HTTPException, Query
from sqlmodel import select
from typing import Annotated
from ..database import SessionDep
from ..models.member import Member, MemberPublic, MemberCreate, MemberUpdate
from datetime import date
from sqlalchemy import func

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
    page: int | None = None,
    limit: Annotated[int, Query(le=100)] = 3,
    date1: date | None = None,
    date2: date | None = None
) -> list[Member]:

    stmt = select(Member)

    offset = (page - 1) * limit if page else 0

    # Only filter if both dates are provided
    if date1 and date2:
        # Convert to numeric MMDD format
        start_num = date1.month * 100 + date1.day
        end_num = date2.month * 100 + date2.day

        birthday_expr = func.extract("month", Member.birthdate) * 100 + func.extract("day", Member.birthdate)

        if start_num <= end_num:
            # Normal range within the same year
            stmt = stmt.where(birthday_expr.between(start_num, end_num))
        else:
            # Range wraps around the year end
            stmt = stmt.where((birthday_expr >= start_num) | (birthday_expr <= end_num))

    stmt = stmt.offset(offset).limit(limit)
    members = session.exec(stmt).all()
    return members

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
