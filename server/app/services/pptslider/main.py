from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from .slide import (
    BirthdaySlide, MonthSlide, WeddingAnnivSlide, FlowerSlide, 
    UpcomingE, Visitors, BibleSlide, BibleChapterTitleSlide, 
    BibleMainTitleSlide, BibleEndSlide
)
import json
from pathlib import Path
from datetime import date, timedelta
import calendar

def chunker(data, size=3):
    for i in range(0, len(data), size):
        yield data[i:i + size]

def add_internal_link_to_run(run, source_slide, target_slide):
    """
    Workaround: Creates an internal slide hyperlink on a text run.
    python-pptx natively only supports external URLs for text runs.
    """
    # 1. Register the internal relationship between the two slides
    rId = source_slide.part.relate_to(target_slide.part, RT.SLIDE)
    
    # 2. Trigger python-pptx to build the valid XML structure for a hyperlink
    run.hyperlink.address = "https://dummy.com" 
    
    # 3. Hijack the generated XML to point to the internal slide instead
    hlinkClick = run._r.rPr.hlinkClick
    hlinkClick.set(qn("r:id"), rId)
    hlinkClick.set("action", "ppaction://hlinksldjump")


def Slider(celebs, annivs, flower, date1: date, date2: date):
    # Create a presentation object
    prs = Presentation()
    # Set slide size to 16:9
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    month1_str = date1.strftime("%B").upper()
    month2_str = date2.strftime("%B").upper()
    month2_str_b = date2.strftime("%b").upper()
 
    day1 = date1.day
    day2 = date2.day

    range_str = f"{day1} - {day2}" if month1_str == month2_str else f"{day1} - {month2_str_b} {day2}"

    MonthSlide(prs.slides.add_slide(prs.slide_layouts[0]), month1_str, range_str)

    for celebs_on_month in celebs:
        print(celebs_on_month)
        chunked_celebs = chunker(celebs_on_month["members"], 3)
        for chunk in chunked_celebs:
            BirthdaySlide(prs.slides.add_slide(prs.slide_layouts[1]),
                        celebs_on_month["month"],
                        chunk)

    for annivs_on_month in annivs:
        chunked_annivs = chunker(annivs_on_month["marriages"], 3)
        for chunk in chunked_annivs:
            WeddingAnnivSlide(prs.slides.add_slide(prs.slide_layouts[4]), 
                              annivs_on_month["month"],
                              chunk)

    FlowerSlide(prs.slides.add_slide(prs.slide_layouts[5]), (date1 + timedelta(days=7)).strftime("%B %-d"), flower)
    UpcomingE(prs.slides.add_slide(prs.slide_layouts[6]), month1_str, "add upcoming events")
    Visitors(prs.slides.add_slide(prs.slide_layouts[7]), month1_str, "add visitors")

    return prs


# Define where your JSON files are stored. 
BIBLE_JSON_DIR = Path(__file__).resolve().parent / "books_json" 

def BibleSlider(book_name: str) -> Presentation:
    """
    Generates scripture slides cleanly using local structured JSON files.
    """
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)
    
    # 1. Resolve Book Name to File Name (e.g. "1 Chronicles" -> "1_chronicles.json")
    normalized_name = book_name.strip().lower().replace(" ", "_")
    file_path = BIBLE_JSON_DIR / f"{normalized_name}.json"
    
    if not file_path.exists():
        raise ValueError(f"Could not find local database for {book_name}. Expected file at: {file_path}")
        
    # 2. Load the structural JSON data
    with open(file_path, "r", encoding="utf-8") as f:
        book_data = json.load(f)
        
    chapters_dict = book_data.get("chapters", {})
    
    # 3. Iterate through each chapter safely
    BibleMainTitleSlide(prs.slides.add_slide(prs.slide_layouts[6]),"")
    for chapter_num in sorted(chapters_dict.keys(), key=int):
        
        chapter_title = f"{book_name.title()} {chapter_num}"
        
        # Add the Title Page slide for this specific chapter
        BibleChapterTitleSlide(prs.slides.add_slide(prs.slide_layouts[6]), chapter_title)
        
        # Get raw verses from the dictionary
        raw_verses = chapters_dict[chapter_num]
        
        # Ensure verse number is a string and text is stripped
        verses = [{"number": str(v["number"]), "text": v["text"].strip()} for v in raw_verses]
        
        # 4. Standard slide construction
        slide_buffer = []
        current_char_count = 0
        
        for verse in verses:
            verse_len = len(verse["text"])
            
            if verse_len > 450:
                if slide_buffer:
                    BibleSlide(prs.slides.add_slide(prs.slide_layouts[6]), chapter_title, slide_buffer)
                    slide_buffer = []
                    current_char_count = 0
                
                words = verse["text"].split(" ")
                midpoint = len(words) // 2
                part1 = " ".join(words[:midpoint]) + "..."
                part2 = "..." + " ".join(words[midpoint:])
                
                BibleSlide(prs.slides.add_slide(prs.slide_layouts[6]), chapter_title, [{"number": f"{verse['number']} (Pt. 1)", "text": part1}])
                BibleSlide(prs.slides.add_slide(prs.slide_layouts[6]), chapter_title, [{"number": f"{verse['number']} (Pt. 2)", "text": part2}])
                continue

            if len(slide_buffer) >= 2 or (current_char_count + verse_len > 500):
                BibleSlide(prs.slides.add_slide(prs.slide_layouts[6]), chapter_title, slide_buffer)
                slide_buffer = [verse]
                current_char_count = verse_len
            else:
                slide_buffer.append(verse)
                current_char_count += verse_len
        
        if slide_buffer:
            BibleSlide(prs.slides.add_slide(prs.slide_layouts[6]), chapter_title, slide_buffer)
        
        BibleEndSlide(prs.slides.add_slide(prs.slide_layouts[6]), "")
            
    return prs


# ==========================================
# DATA PREP LAYER
# ==========================================

def generate_year_weeks(year):
    """Generate (week_start, week_end) safely catching Jan 1-6 partial weeks."""
    weeks = []
    current = date(year, 1, 1)
    
    while current.year == year:
        # Find the next Saturday. weekday(): Mon=0, ..., Sat=5, Sun=6
        days_to_saturday = (5 - current.weekday()) % 7
        week_end = current + timedelta(days=days_to_saturday)
        
        # Clamp to end of year
        if week_end.year > year:
            week_end = date(year, 12, 31)
            
        weeks.append((current, week_end))
        current = week_end + timedelta(days=1)
        
    return weeks

def prep_yearly_data(members, marriages, year):
    """
    Groups flat database lists into 52 week buckets.
    Fixes the month-boundary bug by evaluating actual date ranges.
    """
    weeks = generate_year_weeks(year)
    weekly_data = []

    for week_num, (week_start, week_end) in enumerate(weeks, 1):
        month_name = week_start.strftime("%B")
        day_start = week_start.day
        day_end = week_end.day
        
        # Handle label logic dynamically if week straddles two months
        if week_start.month == week_end.month:
            week_label = f"{day_start} - {day_end}"
        else:
            week_end_abbr = week_end.strftime("%b").upper()
            week_label = f"{day_start} - {week_end_abbr} {day_end}"
            
        # 1. Bucket Birthdays
        week_members = []
        for m in members:
            bday = m["birthdate"]
            if isinstance(bday, str):
                bday = date.fromisoformat(bday)
            
            # Map birthday to THIS year to check against the week's range
            try:
                bday_this_year = date(year, bday.month, bday.day)
            except ValueError:
                bday_this_year = date(year, 2, 28) # Leap year fallback
            
            if week_start <= bday_this_year <= week_end:
                week_members.append(m)
                
        # 2. Bucket Anniversaries
        week_marriages = []
        for m in marriages:
            anniv = m["marriage_date"]
            if isinstance(anniv, str):
                anniv = date.fromisoformat(anniv)
                
            try:
                anniv_this_year = date(year, anniv.month, anniv.day)
            except ValueError:
                anniv_this_year = date(year, 2, 28)
                
            if week_start <= anniv_this_year <= week_end:
                week_marriages.append(m)
                
        weekly_data.append({
            "week_num": week_num,
            "month_name": month_name,
            "week_label": week_label,
            "week_start": week_start,
            "week_end": week_end,
            "birthdays": week_members,
            "anniversaries": week_marriages
        })
        
    return weekly_data


# ==========================================
# PRESENTATION LAYER
# ==========================================

def YearlySlider(weekly_data, flower_sponsors, year):
    """
    Receives pristine pre-grouped weekly data and solely handles PPT generation.
    flower_sponsors: dict mapping "YYYY-MM-DD" (Sunday) -> sponsor name
    """
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    week_month_slides = {}  
    week_last_slides = {}   

    toc_slide = prs.slides.add_slide(prs.slide_layouts[0])
    toc_data = [] 
    
    # Iterate clean weekly payload
    for week in weekly_data:
        week_num = week["week_num"]
        month_name = week["month_name"]
        week_label = week["week_label"]
        week_start = week["week_start"]
        week_end = week["week_end"]
        
        # Build TOC hierarchy structure
        if not toc_data or toc_data[-1][0] != month_name:
            toc_data.append((month_name, []))
        toc_data[-1][1].append((week_label, week_num))
        
        # Month Title Slide
        month_slide = prs.slides.add_slide(prs.slide_layouts[0])
        week_month_slides[week_num] = month_slide
        MonthSlide(month_slide, month_name, week_label)
        
        # Birthday Slides
        for chunk in chunker(week["birthdays"], 3):
            BirthdaySlide(prs.slides.add_slide(prs.slide_layouts[1]), month_name, chunk)
        
        # Anniversary Slides
        for chunk in chunker(week["anniversaries"], 3):
            WeddingAnnivSlide(prs.slides.add_slide(prs.slide_layouts[4]), month_name, chunk)
        
        # Flower Slide (Calculate NEXT Sunday after the announcement week for flower sponsor)
        # week_end is always Saturday, so next Sunday is week_end + 1 day
        next_sunday = week_end + timedelta(days=1)
        sunday_key = next_sunday.strftime("%Y-%m-%d")
        sponsor = flower_sponsors.get(sunday_key, "TBD")
        flower_slide = prs.slides.add_slide(prs.slide_layouts[5])
        week_last_slides[week_num] = flower_slide
        FlowerSlide(flower_slide, next_sunday.strftime("%B %-d"), sponsor)
    
    # Shared Ending Slides
    upcoming_slide = prs.slides.add_slide(prs.slide_layouts[6])
    UpcomingE(upcoming_slide, str(year), "Upcoming Events for the Year")
    
    visitors_slide = prs.slides.add_slide(prs.slide_layouts[7])
    Visitors(visitors_slide, str(year), "Visitors for the Year")
    
    # Navigation Linking
    update_toc_slide(toc_slide, toc_data, week_month_slides, prs)
    
    for week_num, last_slide in week_last_slides.items():
        add_navigation_footer(last_slide, upcoming_slide, visitors_slide, prs)
    
    return prs


def update_toc_slide(toc_slide, toc_data, week_month_slides, prs):
    """Update the TOC slide with a clean 4-column layout for the year (3 months per column)."""
    # Clear existing shapes on TOC slide
    for shape in list(toc_slide.shapes):
        sp = shape._element
        sp.getparent().remove(sp)
    
    BASE_DIR = Path(__file__).resolve().parent
    ASSETS_DIR = BASE_DIR / "assets"
    
    left = Inches(-0.01)
    top = Inches(0)
    toc_slide.shapes.add_picture(str(ASSETS_DIR / "bg_month.png"), left, top, width=Inches(13.35))
    
    # Title
    left = Inches(1)
    top = Inches(0.4)
    width = Inches(5.33)
    height = Inches(0.8)
    textbox = toc_slide.shapes.add_textbox(left, top, width, height)
    text_frame = textbox.text_frame
    text_frame.word_wrap = True
    p = text_frame.paragraphs[0]
    p.text = "TABLE OF CONTENTS"
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.name = "Calibri"
    p.font.color.rgb = RGBColor(35, 101, 167)
    p.alignment = PP_ALIGN.CENTER
    
    # Split the months into 4 equal columns (3 months per column)
    columns_data = [
        toc_data[0:3],   # Column 1: Jan, Feb, Mar
        toc_data[3:6],   # Column 2: Apr, May, Jun
        toc_data[6:9],   # Column 3: Jul, Aug, Sep
        toc_data[9:12]   # Column 4: Oct, Nov, Dec
    ]
    
    # Precise horizontal positions for 4 columns across the 13.33" slide width
    col_lefts = [Inches(2.6), Inches(5.1), Inches(7.6), Inches(10.2)]
    col_width = Inches(2.7)
    col_height = Inches(5.8)
    
    for i, months_subset in enumerate(columns_data):
        if not months_subset:
            continue
            
        col_box = toc_slide.shapes.add_textbox(col_lefts[i], Inches(1.3), col_width, col_height)
        tf = col_box.text_frame
        tf.word_wrap = True
        
        first_para = True
        for month_name, week_entries in months_subset:
            if not first_para:
                p = tf.add_paragraph()
                p.space_before = Pt(4)
            else:
                p = tf.paragraphs[0]
                first_para = False

            # Month Header
            p.text = month_name
            p.font.size = Pt(16)
            p.font.bold = True
            p.font.name = "Calibri"
            p.font.color.rgb = RGBColor(35, 101, 167)
            p.alignment = PP_ALIGN.LEFT
            p.space_after = Pt(1)

            # Week entries under this month
            for week_label, week_num in week_entries:
                p = tf.add_paragraph()
                p.text = f"  {week_label}"
                
                run = p.runs[0]
                
                # Assign internal slide hyperlink
                target_slide = week_month_slides.get(week_num)
                if target_slide:
                    add_internal_link_to_run(run, toc_slide, target_slide)
                    
                # Styling for individual week links (compact to fit columns)
                run.font.size = Pt(12)
                run.font.name = "Calibri"
                run.font.color.rgb = RGBColor(3, 59, 134)
                run.font.underline = False
                
                p.alignment = PP_ALIGN.LEFT
                p.space_after = Pt(0)


def add_navigation_footer(slide, upcoming_slide, visitors_slide, prs):
    """Add a footer with hyperlinks to Upcoming Events and Visitors slides."""
    left = Inches(12.5)
    top = Inches(7.0)
    width = Inches(12)
    height = Inches(0.8)

    textbox = slide.shapes.add_textbox(left, top, width, height)
    text_frame = textbox.text_frame
    text_frame.word_wrap = True

    # Upcoming Events link
    p = text_frame.paragraphs[0]
    p.text = ">"
    run = p.runs[0]
    
    add_internal_link_to_run(run, slide, upcoming_slide)
    
    run.font.size = Pt(18)
    run.font.bold = True
    run.font.name = "Calibri"
    run.font.color.rgb = RGBColor(204, 122, 0)
    run.font.underline = False
    p.alignment = PP_ALIGN.LEFT
    
    # # Visitors link
    # p2 = text_frame.add_paragraph()
    # p2.text = "👥 Visitors"
    # run2 = p2.runs[0]
    #
    # add_internal_link_to_run(run2, slide, visitors_slide)
    #
    # run2.font.size = Pt(18)
    # run2.font.bold = True
    # run2.font.name = "Calibri"
    # run2.font.color.rgb = RGBColor(0, 0, 0)
    # run2.font.underline = False
    # p2.alignment = PP_ALIGN.LEFT
