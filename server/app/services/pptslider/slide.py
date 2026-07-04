from pptx.slide import Slide
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from abc import ABC, abstractmethod
from pptx.enum.text import PP_ALIGN
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent

ASSETS_DIR = BASE_DIR / "assets"


class Slide(ABC) :
    def __init__(self, slide : Slide, month : str):
        self.slide = slide
        self.type = type
        self.month = month
        self.bg_path = None
    
    def add_bg(self) :
        left = Inches(-0.01)
        top = Inches(0)
        self.slide.shapes.add_picture(str(self.bg_path), left, top, width=Inches(13.35))

    def add_month_label(self) -> None:
        # Position and size of the textbox
        left = Inches(0)
        top = Inches(2.0)
        width = Inches(5)
        height = Inches(1.5)

        # Create textbox
        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        textbox.rotation = -34  # subtle clockwise rotation
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        # Add main text
        text_frame.text = self.month

        # Style the text
        for paragraph in text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(74)              # large but clean
                run.font.color.rgb = RGBColor(3, 59, 134)  # white
                run.font.bold = True
                run.font.name = 'Kigelia'

    @abstractmethod
    def add_contents() :
        pass

class MonthSlide(Slide) :
    def __init__(self, slide : Slide, month : str, week : str):
        super().__init__(slide, month)
        self.type = "month"
        self.bg_path =ASSETS_DIR / "bg_month.png"
        self.week = week
        self.add_bg()
        self.add_contents()
    
    def add_contents(self):
        # Position and size of the textbox
        left = Inches(2.3)
        top = Inches(1.7)
        width = Inches(9)
        height = Inches(2)

        # Create textbox
        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        # Add main text
        p = text_frame.add_paragraph()
        p.text = self.month
        p.font.size = Pt(120)
        p.font.bold = True
        p.font.name = 'Calibri'
        p.font.color.rgb = RGBColor(35, 101, 167)  # white text
        p.level = 0          # indent level (0 = top level bullet)
        p.bullet = True
        p.alignment = PP_ALIGN.CENTER

        p2 = text_frame.add_paragraph()
        p2.text = self.week
        p2.font.size = Pt(88)
        p2.font.name = 'Calibri'
        p2.font.color.rgb =RGBColor(35, 101, 167)
        p2.level = 0          # indent level (0 = top level bullet)
        p2.bullet = True
        p2.alignment = PP_ALIGN.CENTER

class BirthdaySlide(Slide) :
    def __init__(self, slide : Slide, month : str, contents):
        super().__init__(slide, month)
        self.type = "birthday"
        self.bg_path = ASSETS_DIR / "bg_bday.png"
        self.contents = contents
        self.add_bg()
        self.add_contents()
        self.add_month_label()

    def add_contents(self) :
        # Add a textbox
        left = Inches(4)
        top = Inches(2.5)
        width = Inches(12)
        height = Inches(4)
        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        # Add bullet points
        for celeb in self.contents:
            p = text_frame.add_paragraph()
            p.text = f"{datetime.strptime(str(celeb["birthdate"]), "%Y-%m-%d").date().day} - {celeb["first_name"]} {celeb["last_name"]}"
            p.font.size = Pt(53)
            # p.font.bold = True
            p.font.name = 'Kristen ITC'
            p.font.color.rgb = RGBColor(3, 59, 134)  # white text
            p.level = 0          # indent level (0 = top level bullet)
            p.bullet = True      # enable bullet

        # Optional: set first paragraph as title
        text_frame.paragraphs[0].bullet = False  # no bullet for title

class WeddingAnnivSlide(Slide) :
    def __init__(self, slide : Slide, month : str, contents):
        super().__init__(slide, month)
        self.type = "weddinganiv"
        self.bg_path = ASSETS_DIR / "bg_wa.png"
        self.contents = contents
        self.add_bg()
        self.add_contents()
        self.add_month_label()
    
    def add_contents(self) :
        # Add a textbox
        left = Inches(3)
        top = Inches(2.8)
        width = Inches(10)
        height = Inches(4)
        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        # Add bullet points
        for celeb in self.contents:
            husband = celeb["husband"]
            wife = celeb["wife"]

            husband_full = f"{husband['first_name']}"
            wife_full = f"{wife['first_name']} {wife['last_name']}"


            p = text_frame.add_paragraph()
            p.text = f"{datetime.strptime(str(celeb["marriage_date"]), "%Y-%m-%d").date().day} - {husband_full} and {wife_full}"
            p.font.size = Pt(45)
            p.font.bold = True
            p.font.name = 'FangSong'
            p.font.color.rgb =RGBColor(59, 72, 32)   # white text
            p.level = 0          # indent level (0 = top level bullet)
            p.bullet = True      # enable bullet

        # Optional: set first paragraph as title
        text_frame.paragraphs[0].bullet = False  # no bullet for title

    def add_month_label(self) -> None:
        # Position and size of the textbox
        left = Inches(0)
        top = Inches(6)
        width = Inches(5)
        height = Inches(1.5)

        # Create textbox
        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        textbox.rotation = 0  # subtle clockwise rotation
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        # Add main text
        text_frame.text = self.month

        # Style the text
        for paragraph in text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(74)              # large but clean
                run.font.color.rgb = RGBColor(59, 72, 32)  # white
                run.font.bold = True
                run.font.name = 'Kigelia'




class FlowerSlide(Slide) :
    def __init__(self, slide : Slide, month : str, contents):
        super().__init__(slide, month)
        self.type = "flower"
        self.bg_path = ASSETS_DIR / "bg_flower.png"
        self.contents = contents
        self.color = RGBColor(80, 92, 79)
        self.add_bg()
        self.add_contents()
        self.add_month_label()
        # self.add_flower_label()
        # self.add_next_week()
    
    def add_month_label(self) -> None:
        # Position and size of the textbox
        left = Inches(0.3)
        top = Inches(6.2)
        width = Inches(7)
        height = Inches(1.5)
        # Create textbox
        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        textbox.rotation = 0  # subtle clockwise rotation
        text_frame = textbox.text_frame

        text_frame.word_wrap = True
        # Add main text
        text_frame.text = self.month

        # Style the text
        for paragraph in text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(60)              # large but clean
                run.font.color.rgb = self.color  # white
                run.font.bold = True
                run.font.name = 'Gulim'

    def add_flower_label(self) -> None:
        # not used
        # Position and size of the textbox
        left = Inches(1.2)
        top = Inches(5.5)
        width = Inches(5)
        height = Inches(1.5)

        # Create textbox
        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        textbox.rotation = 4  # subtle clockwise rotation
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        # Add main text
        text_frame.text = "FLOWER SPONSOR"

        # Style the text
        for paragraph in text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(62)              # large but clean
                run.font.color.rgb = self.color
                run.font.bold = True
                run.font.name = 'Calibri'
    
    def add_next_week(self) :
        # not used
        # Position and size of the textbox
        left = Inches(7)
        top = Inches(6.3)
        width = Inches(5)
        height = Inches(1.5)

        # Create textbox
        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        textbox.rotation = 4  # subtle clockwise rotation
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        # Add main text
        text_frame.text = "Next Sunday"

        # Style the text
        for paragraph in text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(65)              # large but clean
                run.font.color.rgb =self.color
                run.font.bold = True
                run.font.name = 'Calibri'

    def add_contents(self):
        # Add a textbox
        left = Inches(0.4)
        top = Inches(2.5)
        width = Inches(10)
        height = Inches(10)
        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        # Add bullet points
        p = text_frame.add_paragraph()
        p.text = self.contents
        p.font.size = Pt(62)
        p.font.bold = True
        p.font.name = 'FangSong'
        p.font.color.rgb =self.color
        p.level = 0          # indent level (0 = top level bullet)
        p.bullet = True
        p.alignment = PP_ALIGN.CENTER

class UpcomingE(Slide) :
    def __init__(self, slide : Slide, month : str, contents) :
        super().__init__(slide, month)
        self.type = "upcoming_events"
        self.bg_path = ASSETS_DIR / "bg_ue.png"
        self.contents = contents
        self.color = RGBColor(204, 122, 0)
        self.add_bg()
        self.add_contents()

    def add_contents(self):
        # Add a textbox
        left = Inches(1.4)
        top = Inches(2)
        width = Inches(11)
        height = Inches(10)
        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        # Add bullet points
        p = text_frame.add_paragraph()
        p.text = self.contents
        p.font.size = Pt(55)
        p.font.bold = True
        p.font.name = 'Calibri'
        p.font.color.rgb = self.color
        p.level = 0          # indent level (0 = top level bullet)
        p.bullet = True

class Visitors(Slide) :
    def __init__(self, slide : Slide, month : str, contents) :
        super().__init__(slide, month)
        self.type = "visitors"
        self.bg_path = ASSETS_DIR / "bg_visitors.png"
        self.contents = contents
        self.color = RGBColor(0, 0, 0)
        self.add_bg()
        self.add_contents()

    def add_contents(self):
        # Add a textbox
        left = Inches(1.4)
        top = Inches(2.0)
        width = Inches(12)
        height = Inches(10)
        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        # Add bullet points
        p = text_frame.add_paragraph()
        p.text = self.contents
        p.font.size = Pt(60)
        p.font.bold = True
        p.font.name = 'Calibri'
        p.font.color.rgb =self.color
        p.level = 0          # indent level (0 = top level bullet)
        p.bullet = True

class BibleTitleSlide(Slide):
    def __init__(self, slide: Slide, chapter_title: str):
        # We pass chapter_title as the 'month' argument for the base class
        super().__init__(slide, month=chapter_title)
        self.type = "bible_title"
        self.color = RGBColor(40, 40, 40)
        self.add_contents()

    def add_contents(self):
        # Position the textbox in the vertical and horizontal center
        left = Inches(1.0)
        top = Inches(2.5)
        width = Inches(11.33)
        height = Inches(2.5)
        
        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True
        
        p = text_frame.paragraphs[0]
        p.text = self.month  # This holds your chapter title (e.g. "Acts 1")
        p.font.size = Pt(100) # Nice, large font for the title page
        p.font.bold = True
        p.font.name = 'Calibri'
        p.font.color.rgb = self.color
        p.alignment = PP_ALIGN.CENTER

class BibleSlide(Slide):
    # Change the arguments list here to match exactly what you pass in
    def __init__(self, slide: Slide, chapter_title: str, verses: list):
        # Pass chapter_title down as the 'month' string to the base class
        super().__init__(slide, month=chapter_title)
        self.type = "bible_reading"
        self.verses = verses  
        self.color = RGBColor(40, 40, 40)
        self.add_contents()
        self.add_chapter_label()

    def add_chapter_label(self) -> None:
        left = Inches(0.75)
        top = Inches(0.5)
        width = Inches(11.83)
        height = Inches(1.0)
        
        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True
        
        p = text_frame.paragraphs[0]
        p.text = self.month  # This holds your chapter title (e.g. "Acts 1")
        p.font.size = Pt(44)
        p.font.bold = True
        p.font.name = 'Calibri'
        p.font.color.rgb = self.color

    def add_contents(self):
        left = Inches(0.75)
        top = Inches(1.8)
        width = Inches(11.83)
        height = Inches(5.0)
        
        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        for i, verse in enumerate(self.verses):
            p = text_frame.add_paragraph() if i > 0 else text_frame.paragraphs[0]
            p.text = f"{verse['number']} {verse['text']}"
            p.font.size = Pt(28)
            p.font.name = 'Calibri'
            p.font.color.rgb = self.color
            p.space_after = Pt(24)
