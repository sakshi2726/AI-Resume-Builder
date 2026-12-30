from io import BytesIO

from docx import Document
from docx.shared import Pt, RGBColor

from utils.sections import build_sections, clean, join


def create_docx(data: dict) -> bytes:
    document = Document()
    normal = document.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)

    def heading(text, level):
        paragraph = document.add_heading(text, level=level)
        for run in paragraph.runs:
            run.font.color.rgb = RGBColor(0, 0, 0)

    heading(clean(data.get("full_name")), 0)
    document.add_paragraph().add_run(clean(data.get("job_role"))).bold = True
    document.add_paragraph(
        join([data.get("email"), data.get("phone"), data.get("location")]))
    document.add_paragraph(join([data.get("linkedin"), data.get("github")]))

    for title, lines in build_sections(data):
        heading(title, 1)
        for kind, text in lines:
            if kind == "bullet":
                document.add_paragraph(text, style="List Bullet")
            else:
                document.add_paragraph().add_run(text).bold = kind == "bold"

    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()