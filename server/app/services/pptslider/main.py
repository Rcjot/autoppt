from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.slide import Slide
from pptx.dml.color import RGBColor
from .slide import BirthdaySlide, MonthSlide, WeddingAnnivSlide, FlowerSlide, UpcomingE, Visitors, BibleSlide
import requests
from datetime import date, timedelta

def chunker(data, size=3) :
    for i in range(0, len(data), size):
        yield data[i:i + size]

def Slider(celebs, annivs, flower, date1 : date, date2 : date) :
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


    range_str =  f"{day1} - {day2}" if month1_str == month2_str else f"{day1} - {month2_str_b} {day2}"



    MonthSlide(prs.slides.add_slide(prs.slide_layouts[0]), month1_str, range_str)

    for celebs_on_month in celebs :
        print(celebs_on_month)
        chunked_celebs = chunker(celebs_on_month["members"], 3)
        for chunk in chunked_celebs:
            BirthdaySlide(prs.slides.add_slide(prs.slide_layouts[1]),
                        celebs_on_month["month"],
                        chunk)

    for annivs_on_month in annivs :
        chunked_annivs = chunker(annivs_on_month["marriages"], 3)
        for chunk in chunked_annivs :
            WeddingAnnivSlide(prs.slides.add_slide(prs.slide_layouts[4]), 
                              annivs_on_month["month"],
                              chunk)

    FlowerSlide(prs.slides.add_slide(prs.slide_layouts[5]), (date1 + timedelta(days=7)).strftime("%B %-d"), flower)
    UpcomingE(prs.slides.add_slide(prs.slide_layouts[6]), month1_str, "add upcoming events")
    Visitors(prs.slides.add_slide(prs.slide_layouts[7]), month1_str, "add visitors")

    return prs

import time
from .slide import BibleSlide  # Assuming it's in slide.py

# A mapping lookup for full book names to Bible-API 3-letter IDs
BOOK_MAPPING = {
    "genesis": "GEN", "exodus": "EXO", "leviticus": "LEV", "numbers": "NUM", "deuteronomy": "DEU",
    "joshua": "JOS", "judges": "JDG", "ruth": "RUT", "1 samuel": "1SA", "2 samuel": "2SA",
    "1 kings": "1KI", "2 kings": "2KI", "1 chronicles": "1CH", "2 chronicles": "2CH",
    "ezra": "EZR", "nehemiah": "NEH", "esther": "EST", "job": "JOB", "psalms": "PSA",
    "proverbs": "PRO", "ecclesiastes": "ECC", "song of solomon": "SNG", "isaiah": "ISA",
    "jeremiah": "JER", "lamentations": "LAM", "ezekiel": "EZE", "daniel": "DAN", "hosea": "HOS",
    "joel": "JOE", "amos": "AMO", "obadiah": "OBA", "jonah": "JON", "micah": "MIC",
    "nahum": "NAH", "habakkuk": "HAB", "zephaniah": "ZEP", "haggai": "HAG", "zechariah": "ZEC",
    "malachi": "MAL", "matthew": "MAT", "mark": "MRK", "luk": "LUK", "john": "JHN",
    "acts": "ACT", "romans": "ROM", "1 corinthians": "1CO", "2 corinthians": "2CO",
    "galatians": "GAL", "ephesians": "EPH", "philippians": "PHP", "colossians": "COL",
    "1 thessalonians": "1TH", "2 thessalonians": "2TH", "1 timothy": "1TI", "2 timothy": "2TI",
    "titus": "TIT", "philemon": "PHM", "hebrews": "HEB", "james": "JAS", "1 peter": "1PE",
    "2 peter": "2PE", "1 john": "1JN", "2 john": "2JN", "3 john": "3JN", "jude": "JUD",
    "revelation": "REV"
}

def BibleSlider(book_name: str, translation: str = "web") -> Presentation:
    """
    Fetches scripture structure cleanly using the Parameterized API endpoints 
    and handles rate limits cleanly using small interval pauses.
    """
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)
    
    # 1. Resolve Book Name to ID
    normalized_name = book_name.strip().lower()
    book_id = BOOK_MAPPING.get(normalized_name)
    if not book_id:
        raise ValueError(f"Unknown book name standard: {book_name}")
        
    # 2. Query the structural chapters lookup list endpoint
    chapters_url = f"https://bible-api.com/data/{translation}/{book_id}"
    chapters_resp = requests.get(chapters_url)
    
    if chapters_resp.status_code != 200:
        raise ValueError(f"Could not load structure layout for {book_name}. Status: {chapters_resp.status_code}")
        
    chapters_data = chapters_resp.json()
    # Pull chapters list metadata array
    chapter_list = chapters_data.get("chapters", [])
    
    # 3. Iterate through each chapter safely
    for idx, ch_meta in enumerate(chapter_list):
        # Graceful sleep: Every 10 requests, pause for 2 seconds to avoid 429 Rate Limits
        if idx > 0 and idx % 10 == 0:
            time.sleep(2.0)
            
        chapter_num = ch_meta.get("chapter")
        chapter_title = f"{book_name.title()} {chapter_num}"
        
        # Query specific chapter verses content
        verses_url = f"https://bible-api.com/data/{translation}/{book_id}/{chapter_num}"
        verses_resp = requests.get(verses_url)
        
        if verses_resp.status_code != 200:
            continue # Skip corrupted/missing nodes gracefully
            
        chapter_content = verses_resp.json()
        raw_verses = chapter_content.get("verses", [])
        
        # Format list to standard expected schema object
        verses = [{"number": v["verse"], "text": v["text"].strip()} for v in raw_verses]
        
        # 4. Standard slide construction buffer generation matching step layout rules
        slide_buffer = []
        current_char_count = 0
        
        for verse in verses:
            verse_len = len(verse["text"])
            
            # Condition A: Extremely long verse handling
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

            # Condition B: Max 2 verses or safe text wall check bounds
            if len(slide_buffer) >= 2 or (current_char_count + verse_len > 500):
                BibleSlide(prs.slides.add_slide(prs.slide_layouts[6]), chapter_title, slide_buffer)
                slide_buffer = [verse]
                current_char_count = verse_len
            else:
                slide_buffer.append(verse)
                current_char_count += verse_len
        
        if slide_buffer:
            BibleSlide(prs.slides.add_slide(prs.slide_layouts[6]), chapter_title, slide_buffer)
            
    return prs
