from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from io import BytesIO
from pptx import Presentation
from pptx.util import Inches
from app.services.pptslider.main import Slider, YearlySlider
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


@router.get("/download_yearly_ppt")
def download_yearly_ppt(session: SessionDep, year: int, flower_sponsor: str):

    member_service = MemberService(session)
    marriage_service = MarriageService(session)
    
    # Get all members and marriages for the entire year
    date1 = date(year, 1, 1)
    date2 = date(year, 12, 31)
    celebs_by_month = member_service.get_members_by_month(date1, date2)
    annivs_by_month = marriage_service.get_marriages_by_month(date1, date2)

    gen_ppt = YearlySlider(celebs_by_month, annivs_by_month, flower_sponsor, year)

    # Save to in-memory BytesIO
    pptx_stream = BytesIO()
    gen_ppt.save(pptx_stream)
    pptx_stream.seek(0)  # Important: rewind to start

    # Return as downloadable file
    return StreamingResponse(
        pptx_stream,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": f'attachment; filename="yearly_{year}.pptx"'}
    )


# Add BibleSlider import to your existing file imports
from app.services.pptslider.main import Slider, BibleSlider

@router.get("/download_bible_ppt")
def download_bible_ppt(book: str):
    try:
        # Generate the deck using our new structural script
        gen_ppt = BibleSlider(book)
        
        # Save to in-memory BytesIO
        pptx_stream = BytesIO()
        gen_ppt.save(pptx_stream)
        pptx_stream.seek(0)
        
        filename = f"{book.replace(' ', '_')}_reading.pptx"
        
        return StreamingResponse(
            pptx_stream,
            media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )
    except Exception as e:
        return {"error": str(e)}
