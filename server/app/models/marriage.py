from sqlmodel import Field, SQLModel, Relationship
from datetime import date
from typing import TYPE_CHECKING
if TYPE_CHECKING :
    from .member import Member
    
class MarriageBase(SQLModel) :
    marriage_date: date

class Marriage(MarriageBase, table=True):
    husband_id: int = Field(
        foreign_key="member.id",
        primary_key=True
    )
    wife_id: int = Field(
        foreign_key="member.id",
        primary_key=True
    )

    husband: "Member" = Relationship(
        back_populates="marriage_as_husband",
        sa_relationship_kwargs={
            "foreign_keys":"[Marriage.husband_id]",
            "uselist": False
        }
    )
    wife: "Member" = Relationship(
        back_populates="marriage_as_wife",
        sa_relationship_kwargs={
            "foreign_keys":"[Marriage.wife_id]",
            "uselist": False
        }
    )

class MarriagePublic(MarriageBase) :
    husband_id: int
    wife_id: int

class MarriageCreate(MarriageBase) :
    husband_id: int
    wife_id: int

class MarriageUpdate(MarriageBase) :
    husband_id : int | None = None
    wife_id : int | None = None
    marriage_date: date



