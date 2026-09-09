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

    def get_all_flat(self):
        """Fetches a flat list of all marriages."""
        H = aliased(Member)
        W = aliased(Member)

        stmt = (
            select(Marriage, H, W)
            .join(H, Marriage.husband_id == H.id)
            .join(W, Marriage.wife_id == W.id)
        )
        marriages = self.session.exec(stmt).all()

        return [
            {
                "marriage_date": m.marriage_date,
                "husband": {"id": h.id, "first_name": h.first_name, "last_name": h.last_name},
                "wife": {"id": w.id, "first_name": w.first_name, "last_name": w.last_name}
            }
            for m, h, w in marriages
        ]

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

    def get_all(self, date1, date2, limit, page, search=None):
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

        # Search filter - search in husband/wife first_name, last_name
        if search:
            search_term = f"%{search}%"
            stmt = stmt.where(
                (H.first_name.ilike(search_term)) |
                (H.last_name.ilike(search_term)) |
                (W.first_name.ilike(search_term)) |
                (W.last_name.ilike(search_term))
            )

        # Get total count for pagination metadata
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_count = self.session.exec(count_stmt).one()

        # Apply pagination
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

        # Calculate pagination metadata
        total_pages = (total_count + limit - 1) // limit if limit > 0 else 1
        current_page = page if page else 1
        has_next = current_page < total_pages
        has_prev = current_page > 1

        return {
            "items": results,
            "meta": {
                "currentPage": current_page,
                "pageSize": limit,
                "totalItems": total_count,
                "totalPages": total_pages,
                "hasNext": has_next,
                "hasPrev": has_prev
            }
        }

    def get_marriages_by_month(self, date1=None, date2=None):
        H = aliased(Member)  # husband
        W = aliased(Member)  # wife

        # Month of marriage
        month_expr = func.extract("month", Marriage.marriage_date).label("month")
        day_expr = func.extract("day", Marriage.marriage_date)

        # Aggregate marriages as JSON, ordered by day
        marriages_json = func.json_agg(
            aggregate_order_by(
                func.json_build_object(
                    "marriage_date", Marriage.marriage_date,
                    "husband", func.json_build_object(
                        "id", H.id,
                        "first_name", H.first_name,
                        "last_name", H.last_name
                    ),
                    "wife", func.json_build_object(
                        "id", W.id,
                        "first_name", W.first_name,
                        "last_name", W.last_name
                    )
                ),
                day_expr  # order within month by day
            )
        ).label("marriages")

        stmt = select(month_expr, marriages_json).join(H, Marriage.husband_id == H.id).join(W, Marriage.wife_id == W.id)

        # Filter by anniversary date range (MMDD)
        if date1 and date2:
            start_num = date1.month * 100 + date1.day
            end_num = date2.month * 100 + date2.day
            anniv_expr = func.extract("month", Marriage.marriage_date) * 100 + func.extract("day", Marriage.marriage_date)

            if start_num <= end_num:
                stmt = stmt.where(anniv_expr.between(start_num, end_num))
            else:
                stmt = stmt.where((anniv_expr >= start_num) | (anniv_expr <= end_num))

        stmt = stmt.group_by(month_expr).order_by(month_expr)

        results = self.session.exec(stmt).all()

        # Convert month number to month name
        fetched = [
            {
                "month": calendar.month_name[int(row.month)],
                "marriages": row.marriages
            }
            for row in results
        ]

        return fetched

