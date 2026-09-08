from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path

from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_AUTO_SIZE, PP_ALIGN
from pptx.slide import Slide as PPTXSlide
from pptx.util import Inches, Pt

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"


class Slide(ABC):
    def __init__(self, slide: PPTXSlide, month: str):
        self.slide = slide
        self.month = month
        self.bg_path = None

    def add_bg(self) -> None:
        left = Inches(-0.01)
        top = Inches(0)
        self.slide.shapes.add_picture(
            str(self.bg_path), left, top, width=Inches(13.35)
        )

    def add_month_label(self) -> None:
        left = Inches(0)
        top = Inches(2.0)
        width = Inches(5)
        height = Inches(1.5)

        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        textbox.rotation = -34  # subtle clockwise rotation
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        text_frame.text = self.month

        for paragraph in text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(74)
                run.font.color.rgb = RGBColor(3, 59, 134)
                run.font.bold = True
                run.font.name = "Kigelia"

    @abstractmethod
    def add_contents(self) -> None:
        pass


class MonthSlide(Slide):
    def __init__(self, slide: PPTXSlide, month: str, week: str):
        super().__init__(slide, month)
        self.type = "month"
        self.bg_path = ASSETS_DIR / "bg_month.png"
        self.week = week
        self.add_bg()
        self.add_contents()

    def add_contents(self) -> None:
        left = Inches(2.3)
        top = Inches(1.7)
        width = Inches(9)
        height = Inches(2)

        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        p = text_frame.add_paragraph()
        p.text = self.month
        p.font.size = Pt(120)
        p.font.bold = True
        p.font.name = "Calibri"
        p.font.color.rgb = RGBColor(35, 101, 167)
        p.level = 0
        p.bullet = True
        p.alignment = PP_ALIGN.CENTER

        p2 = text_frame.add_paragraph()
        p2.text = self.week
        p2.font.size = Pt(88)
        p2.font.name = "Calibri"
        p2.font.color.rgb = RGBColor(35, 101, 167)
        p2.level = 0
        p2.bullet = True
        p2.alignment = PP_ALIGN.CENTER


class BirthdaySlide(Slide):
    def __init__(self, slide: PPTXSlide, month: str, contents: list):
        super().__init__(slide, month)
        self.type = "birthday"
        self.bg_path = ASSETS_DIR / "bg_bday.png"
        self.contents = contents
        self.add_bg()
        self.add_contents()
        self.add_month_label()

    def add_contents(self) -> None:
        left = Inches(4)
        top = Inches(2.5)
        width = Inches(12)
        height = Inches(4)

        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        for celeb in self.contents:
            p = text_frame.add_paragraph()
            birthdate = celeb["birthdate"]
            day = datetime.strptime(str(birthdate), "%Y-%m-%d").date().day
            p.text = f"{day} - {celeb['first_name']} {celeb['last_name']}"
            p.font.size = Pt(53)
            p.font.name = "Kristen ITC"
            p.font.color.rgb = RGBColor(3, 59, 134)
            p.level = 0
            p.bullet = True

        if text_frame.paragraphs:
            text_frame.paragraphs[0].bullet = False


class WeddingAnnivSlide(Slide):
    def __init__(self, slide: PPTXSlide, month: str, contents: list):
        super().__init__(slide, month)
        self.type = "weddinganiv"
        self.bg_path = ASSETS_DIR / "bg_wa.png"
        self.contents = contents
        self.add_bg()
        self.add_contents()
        self.add_month_label()

    def add_contents(self) -> None:
        left = Inches(3)
        top = Inches(2.8)
        width = Inches(10)
        height = Inches(4)

        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        for celeb in self.contents:
            husband = celeb["husband"]
            wife = celeb["wife"]
            husband_full = f"{husband['first_name']}"
            wife_full = f"{wife['first_name']} {wife['last_name']}"

            p = text_frame.add_paragraph()
            marriage_date = celeb["marriage_date"]
            day = datetime.strptime(str(marriage_date), "%Y-%m-%d").date().day
            p.text = f"{day} - {husband_full} and {wife_full}"
            p.font.size = Pt(45)
            p.font.bold = True
            p.font.name = "FangSong"
            p.font.color.rgb = RGBColor(59, 72, 32)
            p.level = 0
            p.bullet = True

        if text_frame.paragraphs:
            text_frame.paragraphs[0].bullet = False

    def add_month_label(self) -> None:
        left = Inches(0)
        top = Inches(6)
        width = Inches(5)
        height = Inches(1.5)

        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        textbox.rotation = 0
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        text_frame.text = self.month

        for paragraph in text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(74)
                run.font.color.rgb = RGBColor(59, 72, 32)
                run.font.bold = True
                run.font.name = "Kigelia"


class FlowerSlide(Slide):
    def __init__(self, slide: PPTXSlide, month: str, contents: str):
        super().__init__(slide, month)
        self.type = "flower"
        self.bg_path = ASSETS_DIR / "bg_flower.png"
        self.contents = contents
        self.color = RGBColor(80, 92, 79)
        self.add_bg()
        self.add_contents()
        self.add_month_label()

    def add_month_label(self) -> None:
        left = Inches(0.3)
        top = Inches(6.2)
        width = Inches(7)
        height = Inches(1.5)

        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        textbox.rotation = 0
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        text_frame.text = self.month

        for paragraph in text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(60)
                run.font.color.rgb = self.color
                run.font.bold = True
                run.font.name = "Gulim"

    def add_contents(self) -> None:
        left = Inches(0.4)
        top = Inches(2.5)
        width = Inches(10)
        height = Inches(10)

        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        p = text_frame.add_paragraph()
        p.text = self.contents
        p.font.size = Pt(62)
        p.font.bold = True
        p.font.name = "FangSong"
        p.font.color.rgb = self.color
        p.level = 0
        p.bullet = True
        p.alignment = PP_ALIGN.CENTER


class UpcomingE(Slide):
    def __init__(self, slide: PPTXSlide, month: str, contents: str):
        super().__init__(slide, month)
        self.type = "upcoming_events"
        self.bg_path = ASSETS_DIR / "bg_ue.png"
        self.contents = contents
        self.color = RGBColor(204, 122, 0)
        self.add_bg()
        self.add_contents()

    def add_contents(self) -> None:
        left = Inches(1.4)
        top = Inches(2)
        width = Inches(11)
        height = Inches(10)

        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        p = text_frame.add_paragraph()
        p.text = self.contents
        p.font.size = Pt(55)
        p.font.bold = True
        p.font.name = "Calibri"
        p.font.color.rgb = self.color
        p.level = 0
        p.bullet = True


class Visitors(Slide):
    def __init__(self, slide: PPTXSlide, month: str, contents: str):
        super().__init__(slide, month)
        self.type = "visitors"
        self.bg_path = ASSETS_DIR / "bg_visitors.png"
        self.contents = contents
        self.color = RGBColor(0, 0, 0)
        self.add_bg()
        self.add_contents()

    def add_contents(self) -> None:
        left = Inches(1.4)
        top = Inches(2.0)
        width = Inches(12)
        height = Inches(10)

        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        p = text_frame.add_paragraph()
        p.text = self.contents
        p.font.size = Pt(60)
        p.font.bold = True
        p.font.name = "Calibri"
        p.font.color.rgb = self.color
        p.level = 0
        p.bullet = True


class BibleMainTitleSlide(Slide):
    def __init__(self, slide: PPTXSlide, chapter_title: str):
        super().__init__(slide, month=chapter_title)
        self.bg_path = ASSETS_DIR / "bible-reading-bg/intro-bg.png"
        self.type = "bible_title"
        self.add_bg()
        self.add_contents()

    def add_contents(self) -> None:
        pass


class BibleEndSlide(Slide):
    def __init__(self, slide: PPTXSlide, chapter_title: str):
        super().__init__(slide, month=chapter_title)
        self.bg_path = ASSETS_DIR / "bible-reading-bg/end-bg.png"
        self.type = "bible_end"
        self.add_bg()
        self.add_contents()

    def add_contents(self) -> None:
        pass


class BibleChapterTitleSlide(Slide):
    def __init__(self, slide: PPTXSlide, chapter_title: str):
        super().__init__(slide, month=chapter_title)
        self.bg_path = ASSETS_DIR / "bible-reading-bg/book-chapter-bg.png"
        self.add_bg()
        self.add_contents()

    def add_contents(self) -> None:
        parts = self.month.rsplit(" ", 1)
        if len(parts) == 2:
            book_name = parts[0].upper()
            chapter_str = f"CHAPTER {parts[1]}"
        else:
            book_name = self.month.upper()
            chapter_str = ""

        left = Inches(1.0)
        top = Inches(2.1)
        width = Inches(11.33)
        height = Inches(2.5)

        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        p1 = text_frame.paragraphs[0]
        p1.text = book_name
        p1.font.size = Pt(88)
        p1.font.bold = True
        p1.font.name = "Milonga"
        p1.font.color.rgb = RGBColor(214, 179, 95)
        p1.alignment = PP_ALIGN.CENTER

        if chapter_str:
            p2 = text_frame.add_paragraph()
            p2.text = chapter_str
            p2.font.size = Pt(60)
            p2.font.bold = True
            p2.font.name = "Milonga"
            p2.font.color.rgb = RGBColor(214, 179, 95)
            p2.alignment = PP_ALIGN.CENTER
            p2.space_before = Pt(10)


class BibleSlide(Slide):
    def __init__(self, slide: PPTXSlide, chapter_title: str, verses: list):
        super().__init__(slide, month=chapter_title)
        self.type = "bible_reading"
        self.verses = verses
        self.bg_path = ASSETS_DIR / "bible-reading-bg/verses-bg.png"
        self.add_bg()
        self.add_contents()

    def add_contents(self) -> None:
        left = Inches(1.3)
        top = Inches(0.90)
        width = Inches(10.7)
        height = Inches(5.5)

        textbox = self.slide.shapes.add_textbox(left, top, width, height)
        text_frame = textbox.text_frame
        text_frame.word_wrap = True

        text_frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE

        total_chars = max(1, sum(len(v["text"]) for v in self.verses))

        raw_text_pt = 600.0 / (total_chars**0.5)

        text_pt = max(18.0, min(44.0, raw_text_pt))
        num_pt = text_pt + 8.0
        spacing_pt = text_pt * 0.70

        num_size = Pt(num_pt)
        text_size = Pt(text_pt)
        spacing_after = Pt(spacing_pt)

        for i, verse in enumerate(self.verses):
            p = text_frame.add_paragraph() if i > 0 else text_frame.paragraphs[0]

            p.space_after = spacing_after
            p.alignment = PP_ALIGN.LEFT

            padded_number = str(verse["number"]).zfill(2)
            num_run = p.add_run()
            num_run.text = f"{padded_number}   "
            num_run.font.size = num_size
            num_run.font.bold = True
            num_run.font.name = "Milonga"
            num_run.font.color.rgb = RGBColor(214, 179, 95)

            text_run = p.add_run()
            text_run.text = verse["text"]
            text_run.font.size = text_size
            text_run.font.name = "Adamina"
            text_run.font.color.rgb = RGBColor(95, 91, 82)
