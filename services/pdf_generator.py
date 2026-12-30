from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate

from utils.sections import build_sections, clean, join


def create_pdf(data: dict) -> bytes:
    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=A4, title="Resume",
                                 leftMargin=50, rightMargin=50,
                                 topMargin=45, bottomMargin=45)
    styles = getSampleStyleSheet()

    def para(text, style="Normal", **extra):
        return Paragraph(escape(text), styles[style], **extra)

    story = [
        para(clean(data.get("full_name")), "Title"),
        para(clean(data.get("job_role")), "Heading3"),
        para(join([data.get("email"), data.get("phone"), data.get("location")])),
        para(join([data.get("linkedin"), data.get("github")])),
    ]

    for heading, lines in build_sections(data):
        story.append(para(heading, "Heading2"))
        story.append(HRFlowable(width="100%", color="black", spaceAfter=5))
        for kind, text in lines:
            if kind == "bullet":
                story.append(para(text, bulletText="•"))
            else:
                story.append(para(text, "Heading4" if kind == "bold" else "Normal"))

    document.build(story)
    return buffer.getvalue()
















































































