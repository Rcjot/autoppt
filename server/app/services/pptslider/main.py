from pptx import Presentation
from pptx.util import Inches
from .slide import BirthdaySlide, MonthSlide, WeddingAnnivSlide, FlowerSlide, UpcomingE, Visitors, BibleSlide, BibleChapterTitleSlide, BibleMainTitleSlide, BibleEndSlide
import json
from pathlib import Path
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



# Define where your JSON files are stored. 
# Adjust this path to point to your actual folder holding the JSONs.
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
    # We sort keys by integer so Chapter "10" comes after "9", not "1"
    BibleMainTitleSlide(prs.slides.add_slide(prs.slide_layouts[6]),"")
    for chapter_num in sorted(chapters_dict.keys(), key=int):
        
        chapter_title = f"{book_name.title()} {chapter_num}"
        
        # Add the Title Page slide for this specific chapter
        #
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
