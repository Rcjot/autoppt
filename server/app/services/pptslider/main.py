from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.slide import Slide
from pptx.dml.color import RGBColor
from .slide import BirthdaySlide, MonthSlide, WeddingAnnivSlide, FlowerSlide, UpcomingE, Visitors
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

