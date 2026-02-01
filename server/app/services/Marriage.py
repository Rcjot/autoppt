from ..database import SessionDep
from sqlmodel import select
from sqlalchemy import func
import calendar
from ..models.marriage import Marriage, MarriagePublic, MarriageCreate, MarriageUpdate
from sqlalchemy.dialects.postgresql import aggregate_order_by
from sqlmodel import select, exists
from ..database import SessionDep
from ..models.marriage import Marriage, MarriagePublic, MarriageCreate, MarriageUpdate



class MarriageService:
    def __init__(self, session: SessionDep) :
        self.session = session

    def check_married(self, marriage) :
        already_married = self.session.exec(
                select(exists().where(
                    (Marriage.husband_id == marriage.husband_id) | (Marriage.wife_id == marriage.wife_id)
                ))
            ).one()

        return already_married

    def get_marriage(self, husband_id: int, wife_id: int) :
        marriage = self.session.exec(
                select(Marriage).where(
                    (Marriage.husband_id == husband_id) & (Marriage.wife_id == wife_id)
                )
            ).first()

        return marriage


    
    



