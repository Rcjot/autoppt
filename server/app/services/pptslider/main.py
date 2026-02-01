from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.slide import Slide
from pptx.dml.color import RGBColor
from .slide import BirthdaySlide, MonthSlide, WeddingAnnivSlide, FlowerSlide

def Slider(celebs, date1, date2) :
    # Create a presentation object
    prs = Presentation()
    # Set slide size to 16:9
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)
    MonthSlide(prs.slides.add_slide(prs.slide_layouts[0]), "JANUARY", "25 - 31")
    # img_slide_layout = prs.slide_layouts[5]  # blank slide layout
    # slide = prs.slides.add_slide(img_slide_layout)
    for chunk in celebs :
        BirthdaySlide(prs.slides.add_slide(prs.slide_layouts[1]), "JANUARY", chunk)
    # BirthdaySlide(prs.slides.add_slide(prs.slide_layouts[1]), "JANUARY", bday_celebs1)
    # BirthdaySlide(prs.slides.add_slide(prs.slide_layouts[1]), "JANUARY", bday_celebs2)

    # WeddingAnnivSlide(prs.slides.add_slide(prs.slide_layouts[4]), "JANUARY", wa_celeb)

    # FlowerSlide(prs.slides.add_slide(prs.slide_layouts[5]), "JANUARY", flower_sponsor)
    #
    return prs
