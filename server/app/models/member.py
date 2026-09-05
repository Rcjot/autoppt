
from sqlmodel import Field, SQLModel
from datetime import date
from sqlalchemy import CheckConstraint
from sqlalchemy import Column, String, CheckConstraint
from sqlmodel import SQLModel, Field, Relationship
from typing import List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .marriage import Marriage

class MemberBase(SQLModel):
    first_name: str = Field(index=True)
    last_name: str = Field(index=True)
    birthdate: date | None = Field(default=None)
    sex: str
    include_birthday: bool = Field(default=True)

class Member(MemberBase, table=True):
    id: int | None = Field(default=None, primary_key=True)

    CheckConstraint("sex IN ('male','female')", name="check_sex")

    marriage_as_husband: Optional["Marriage"] = Relationship(
        back_populates="husband",
        sa_relationship_kwargs={
            "foreign_keys":"[Marriage.husband_id]",
            "uselist": False
        }
    )

    marriage_as_wife: Optional["Marriage"] = Relationship(
        back_populates="wife",
        sa_relationship_kwargs={
            "foreign_keys":"[Marriage.wife_id]",
            "uselist": False
        }
    )

class MemberPublic(MemberBase):
    id: int

class MemberCreate(MemberBase):
    pass

class MemberUpdate(MemberBase):
    first_name: str | None = None
    last_name: str | None = None
    sex: str | None = None
    include_birthday: bool | None = None


