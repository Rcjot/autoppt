from ..database import SessionDep
from sqlmodel import select
from ..models.member import Member, MemberPublic, MemberCreate, MemberUpdate
from sqlalchemy import func
import calendar
from sqlalchemy.dialects.postgresql import aggregate_order_by

class MemberService:
    def __init__(self, session: SessionDep) :
        self.session = session

    def get_all_flat(self):
        """Fetches a flat list of all members configured for birthdays."""
        from sqlmodel import select
        stmt = select(Member).where(Member.include_birthday == True)
        members = self.session.exec(stmt).all()
        
        # Map to dicts for easy manipulation in the data prep layer
        return [
            {
                "id": m.id,
                "first_name": m.first_name,
                "last_name": m.last_name,
                "birthdate": m.birthdate,
                "sex": m.sex
            }
            for m in members
        ]

    def get_all(self, date1, date2, limit, page, search=None) :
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

        # Search filter - search in first_name, last_name
        if search:
            search_term = f"%{search}%"
            stmt = stmt.where(
                (Member.first_name.ilike(search_term)) | 
                (Member.last_name.ilike(search_term))
            )

        # Get total count for pagination metadata
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_count = self.session.exec(count_stmt).one()

        # Apply pagination
        stmt = stmt.offset(offset).limit(limit)
        members = self.session.exec(stmt).all()

        # Calculate pagination metadata
        total_pages = (total_count + limit - 1) // limit if limit > 0 else 1
        current_page = page if page else 1
        has_next = current_page < total_pages
        has_prev = current_page > 1

        return {
            "items": members,
            "meta": {
                "currentPage": current_page,
                "pageSize": limit,
                "totalItems": total_count,
                "totalPages": total_pages,
                "hasNext": has_next,
                "hasPrev": has_prev
            }
        }

    def get_members_by_month(self, date1, date2) :

        month_expr = func.extract("month", Member.birthdate).label("month")

        day_expr = func.extract("day", Member.birthdate)

        members_json = func.json_agg(
            aggregate_order_by(
                func.json_build_object(
                    "id", Member.id,
                    "first_name", Member.first_name,
                    "last_name", Member.last_name,
                    "birthdate", Member.birthdate,
                    "sex", Member.sex
                ),
                day_expr  # order by day ascending
            )
        ).label("members")

        stmt = select(month_expr, members_json)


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

        # Filter by include_birthday = True
        stmt = stmt.where(Member.include_birthday == True)

        stmt = stmt.group_by(month_expr).order_by(month_expr)

        bday_celebs = self.session.exec(stmt).all()
        fetched_celebs = [
            {
                "month": calendar.month_name[int(row.month)],
                "members": row.members
            }
            for row in bday_celebs
        ]

        return fetched_celebs

