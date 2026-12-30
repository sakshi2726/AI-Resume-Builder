import re


def clean(value) -> str:
    """Remove hidden characters that can break a document."""
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str(value or ""))
    return text.strip()


def join(values, separator=" | ") -> str:
    return separator.join(clean(v) for v in values if clean(v))


def build_sections(data: dict) -> list:
    """Return a list of (heading, lines). Each line is (kind, text)."""
    sections = []

    if data.get("summary"):
        sections.append(("Professional Summary", [("text", clean(data["summary"]))]))
    if data.get("skills"):
        sections.append(("Technical Skills", [("text", join(data["skills"], ", "))]))

    jobs = []
    for job in data.get("experience", []):
        dates = join([job.get("start_date"), job.get("end_date")], " - ")
        title = join([job.get("job_title"), job.get("company")], ", ")
        jobs.append(("bold", f"{title} ({dates})"))
        for point in clean(job.get("description")).split(";"):
            if point.strip():
                jobs.append(("bullet", point.strip()))
    if jobs:
        sections.append(("Work Experience", jobs))

    courses = []
    for edu in data.get("education", []):
        years = join([edu.get("start_year"), edu.get("end_year")], " - ")
        title = join([edu.get("degree"), edu.get("institution")], ", ")
        score = f" | Score: {clean(edu['score'])}" if edu.get("score") else ""
        courses.append(("text", f"{title} ({years}){score}"))
    if courses:
        sections.append(("Education", courses))

    return sections