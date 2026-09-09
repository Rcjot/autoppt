from fastapi import APIRouter, Body
from fastapi.responses import StreamingResponse
from io import BytesIO
from pptx import Presentation
from pptx.util import Inches
# Import prep_yearly_data alongside YearlySlider
from app.services.pptslider.main import Slider, YearlySlider, prep_yearly_data, BibleSlider
from datetime import date
from sqlmodel import select
from ..models.member import Member
from ..database import SessionDep
from sqlalchemy import func
import calendar
from sqlalchemy.dialects.postgresql import aggregate_order_by
from ..services.Member import MemberService
from ..services.Marriage import MarriageService
from pydantic import BaseModel
from typing import Optional

router = APIRouter()


class FlowerSponsorWeek(BaseModel):
    sunday: str  # ISO date format "YYYY-MM-DD"
    sponsor: str


class YearlyPPTRequest(BaseModel):
    year: int
    sponsors: list[FlowerSponsorWeek]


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
    
    # 1. Fetch ALL data flat (UI layer shouldn't do complex DB filtering)
    all_members = member_service.get_all_flat()
    all_marriages = marriage_service.get_all_flat()

    # 2. Prep data into 52 perfect weekly buckets
    weekly_data = prep_yearly_data(all_members, all_marriages, year)

    # 3. Build sponsor map - same sponsor for all weeks (backward compat)
    # Generate all Sundays for the year to create the map
    from datetime import date, timedelta
    sponsor_map = {}
    current = date(year, 1, 1)
    while current.year == year:
        days_to_sunday = (6 - current.weekday()) % 7
        sunday = current + timedelta(days=days_to_sunday)
        if sunday.year == year:
            sponsor_map[sunday.strftime("%Y-%m-%d")] = flower_sponsor
        current = sunday + timedelta(days=1)

    # 4. Pass clean data directly to the slider generator
    gen_ppt = YearlySlider(weekly_data, sponsor_map, year)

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


@router.post("/download_yearly_ppt")
def download_yearly_ppt_post(session: SessionDep, request: YearlyPPTRequest):

    member_service = MemberService(session)
    marriage_service = MarriageService(session)
    
    # 1. Fetch ALL data flat (UI layer shouldn't do complex DB filtering)
    all_members = member_service.get_all_flat()
    all_marriages = marriage_service.get_all_flat()

    # 2. Prep data into 52 perfect weekly buckets
    weekly_data = prep_yearly_data(all_members, all_marriages, request.year)

    # 3. Build sponsor map keyed by Sunday date string
    sponsor_map = {item.sunday: item.sponsor for item in request.sponsors}

    # 4. Pass clean data directly to the slider generator
    gen_ppt = YearlySlider(weekly_data, sponsor_map, request.year)

    # Save to in-memory BytesIO
    pptx_stream = BytesIO()
    gen_ppt.save(pptx_stream)
    pptx_stream.seek(0)  # Important: rewind to start

    # Return as downloadable file
    return StreamingResponse(
        pptx_stream,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": f'attachment; filename="yearly_{request.year}.pptx"'}
    )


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