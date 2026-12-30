import re
import unicodedata
from datetime import date

EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_PATTERN = re.compile(r"^\+?[0-9\s()-]+$")
URL_PATTERN = re.compile(r"^(https?://)?([\w-]+\.)+[A-Za-z]{2,}(/\S*)?$")


def clean_text(value) -> str:
    """Turn any value into text without extra spaces at the ends."""
    return "" if value is None else str(value).strip()


def clean_rows(rows) -> list[dict]:
    """Clean each row and remove rows that are completely empty."""
    cleaned = [
        {key: clean_text(value) for key, value in row.items()}
        for row in rows or []
    ]
    return [row for row in cleaned if any(row.values())]


def is_valid_name(name: str) -> bool:
    """Allow letters from any language, spaces, dots, ' and -."""
    has_letter = any(unicodedata.category(c).startswith("L") for c in name)
    allowed = all(
        unicodedata.category(c)[0] in "LM" or c in " .'-" for c in name
    )
    return has_letter and allowed and len(name) <= 80


def parse_month(value: str):
    """Change 'MM/YYYY' into (year, month), or None if it is wrong."""
    match = re.fullmatch(r"(0[1-9]|1[0-2])/((19|20)\d{2})", value)
    if not match:
        return None
    return int(match.group(2)), int(match.group(1))


def validate_personal(data: dict) -> list[str]:
    errors = []
    name = clean_text(data.get("full_name"))
    email = clean_text(data.get("email"))
    phone = clean_text(data.get("phone"))

    if not name:
        errors.append("Full name is required.")
    elif not is_valid_name(name):
        errors.append("Full name contains characters that are not allowed.")

    if not EMAIL_PATTERN.match(email):
        errors.append("Enter a valid email address.")

    digits = re.sub(r"\D", "", phone)
    if not PHONE_PATTERN.match(phone) or not 10 <= len(digits) <= 15:
        errors.append("Phone number must have 10 to 15 digits.")

    for field, label in (("linkedin", "LinkedIn"), ("github", "GitHub")):
        url = clean_text(data.get(field))
        if url and not URL_PATTERN.match(url):
            errors.append(f"{label} link is not a valid web address.")

    if not clean_text(data.get("job_role")):
        errors.append("Job role is required.")

    return errors


def validate_education(rows: list[dict]) -> list[str]:
    rows = clean_rows(rows)
    if not rows:
        return ["Add at least one education entry."]

    errors = []
    for number, row in enumerate(rows, start=1):
        label = f"Education {number}"
        if not row.get("degree") or not row.get("institution"):
            errors.append(f"{label}: degree and institution are required.")

        start = row.get("start_year", "")
        end = row.get("end_year", "")
        if not all(re.fullmatch(r"(19|20)\d{2}", y) for y in (start, end)):
            errors.append(f"{label}: enter years like 2022.")
        elif int(end) < int(start):
            errors.append(f"{label}: end year cannot be before start year.")

    return errors


def validate_experience(rows: list[dict]) -> list[str]:
    """Experience is optional, so freshers can leave it empty."""
    errors = []
    today = (date.today().year, date.today().month)

    for number, row in enumerate(clean_rows(rows), start=1):
        label = f"Experience {number}"
        if not row.get("job_title") or not row.get("company"):
            errors.append(f"{label}: job title and company are required.")

        start = parse_month(row.get("start_date", ""))
        end_text = row.get("end_date", "")
        end = today if end_text.lower() == "present" else parse_month(end_text)

        if not start or not end:
            errors.append(f"{label}: use MM/YYYY, or 'Present' for end date.")
        elif start > today or end > today:
            errors.append(f"{label}: dates cannot be in the future.")
        elif end < start:
            errors.append(f"{label}: end date cannot be before start date.")

    return errors


def validate_resume(data: dict) -> list[str]:
    """Return all errors. An empty list means the data is valid."""
    return (
        validate_personal(data)
        + validate_education(data.get("education"))
        + validate_experience(data.get("experience"))
    )