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
from ..services.Member import MemberService
from ..services.Marriage import MarriageService

router = APIRouter()


@router.get("/download_ppt")
def download_ppt(session: SessionDep, date1 : date, date2 : date, flower_sponsor : str):

    member_service = MemberService(session)
    marriage_service = MarriageService(session)
    celebs_by_month = member_service.get_members_by_month(date1, date2)
    annivs_by_month = marriage_service.get_marriages_by_month(date1, date2)
   
    gen_ppt = Slider(celebs_by_month, annivs_by_month, flower_sponsor, date1, date2)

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

