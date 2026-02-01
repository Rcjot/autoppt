from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.slide import Slide
from pptx.dml.color import RGBColor
from .slide import BirthdaySlide, MonthSlide, WeddingAnnivSlide, FlowerSlide
from datetime import date

def Slider(celebs, date1 : date, date2 : date) :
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
    # img_slide_layout = prs.slide_layouts[5]  # blank slide layout
    # slide = prs.slides.add_slide(img_slide_layout)
    for chunk in celebs :
        BirthdaySlide(prs.slides.add_slide(prs.slide_layouts[1]), month1_str, chunk)
    # BirthdaySlide(prs.slides.add_slide(prs.slide_layouts[1]), "JANUARY", bday_celebs1)
    # BirthdaySlide(prs.slides.add_slide(prs.slide_layouts[1]), "JANUARY", bday_celebs2)

    # WeddingAnnivSlide(prs.slides.add_slide(prs.slide_layouts[4]), "JANUARY", wa_celeb)

    # FlowerSlide(prs.slides.add_slide(prs.slide_layouts[5]), "JANUARY", flower_sponsor)
    #
    return prs
