from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from io import BytesIO
from pptx import Presentation
from pptx.util import Inches
from app.services.pptslider.main import Slider
from datetime import date
from sqlmodel import select
from ..models.member import Member
from ..database import SessionDep
from sqlalchemy import func
import calendar
from sqlalchemy.dialects.postgresql import aggregate_order_by

router = APIRouter()


@router.get("/download_ppt")
def download_ppt(session: SessionDep, date1 : date, date2 : date):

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

    stmt = stmt.group_by(month_expr).order_by(month_expr)

    bday_celebs = session.exec(stmt).all()
    fetched_celebs = [
        {
            "month": calendar.month_name[int(row.month)],
            "members": row.members
        }
        for row in bday_celebs
    ]

    # return fetched_celebs
    # chunked_bday_celebs = list(chunker(bday_celebs, 3))

   
   
    gen_ppt = Slider(fetched_celebs, date1, date2)

    # 5️⃣ Save to in-memory BytesIO
    pptx_stream = BytesIO()
    gen_ppt.save(pptx_stream)
    pptx_stream.seek(0)  # Important: rewind to start

    # 6️⃣ Return as downloadable file
    return StreamingResponse(
        pptx_stream,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": 'attachment; filename="generated.pptx"'}
    )

