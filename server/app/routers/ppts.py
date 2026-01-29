from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from io import BytesIO
from pptx import Presentation
from pptx.util import Inches

router = APIRouter()

@router.get("/download_ppt")
def download_ppt():
    # 1️⃣ Create a new presentation
    prs = Presentation()

    # 2️⃣ Add a slide with title and content layout
    slide_layout = prs.slide_layouts[1]  # Title + Content
    slide = prs.slides.add_slide(slide_layout)

    # 3️⃣ Add title and text
    slide.shapes.title.text = "Hello, FastAPI"
    slide.placeholders[1].text = "This PPT was generated on the fly in Python!"

    # 4️⃣ Optional: add an image
    # slide.shapes.add_picture("path/to/image.png", Inches(1), Inches(2), width=Inches(5))

    # 5️⃣ Save to in-memory BytesIO
    pptx_stream = BytesIO()
    prs.save(pptx_stream)
    pptx_stream.seek(0)  # Important: rewind to start

    # 6️⃣ Return as downloadable file
    return StreamingResponse(
        pptx_stream,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": 'attachment; filename="generated.pptx"'}
    )

