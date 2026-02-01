from ..database import SessionDep
from sqlmodel import select
from sqlalchemy import func
from sqlalchemy.orm import aliased
import calendar
from ..models.marriage import Marriage, MarriagePublic, MarriageCreate, MarriageUpdate
from ..models.member import Member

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

    def get_all(self, date1, date2, limit, page):
        H = aliased(Member)
        W = aliased(Member)

        stmt = (
            select(Marriage, H, W)
            .join(H, Marriage.husband_id == H.id)
            .join(W, Marriage.wife_id == W.id)
        )

        offset = (page - 1) * limit if page else 0

        if date1 and date2:
            start_num = date1.month * 100 + date1.day
            end_num = date2.month * 100 + date2.day
            anniv_expr = func.extract("month", Marriage.marriage_date) * 100 + func.extract("day", Marriage.marriage_date)
            if start_num <= end_num:
                stmt = stmt.where(anniv_expr.between(start_num, end_num))
            else:
                stmt = stmt.where((anniv_expr >= start_num) | (anniv_expr <= end_num))

        stmt = stmt.order_by(Marriage.marriage_date).offset(offset).limit(limit)

        marriages = self.session.exec(stmt).all()

        # Map tuples to JSON-friendly dicts
        results = []
        for marriage, husband, wife in marriages:
            results.append({
                "marriage_date": marriage.marriage_date,
                "husband": {"id": husband.id, "first_name": husband.first_name, "last_name": husband.last_name},
                "wife": {"id": wife.id, "first_name": wife.first_name, "last_name": wife.last_name}
            })
        return results
        
        



