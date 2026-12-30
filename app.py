from services.docx_generator import create_docx
from services.pdf_generator import create_pdf
import pandas as pd
import streamlit as st

import config
from database import db
from services.ai_service import AIError, generate_summary, suggest_skills
from utils.validators import clean_rows, validate_resume
from services.preview import render_resume
st.set_page_config(page_title="AI Resume Builder", page_icon="📄", layout="wide")

TEXT_FIELDS = ["full_name", "email", "phone", "location",
               "linkedin", "github", "summary", "skills_text"]
EDU_COLUMNS = ["degree", "institution", "start_year", "end_year", "score"]
EXP_COLUMNS = ["job_title", "company", "start_date", "end_date", "description"]
ROLES = ["Data Analyst", "Python Developer", "Web Developer", "Java Developer",
         "Data Scientist", "Software Tester", "DevOps Engineer"]


def make_table(rows, columns):
    return pd.DataFrame(rows or [], columns=columns).fillna("").astype(str)


def load_into_form(data, resume_id=None):
    for field in TEXT_FIELDS:
        st.session_state[field] = data.get(field, "")
    st.session_state.skills_text = ", ".join(data.get("skills", []))
    st.session_state.job_role = data.get("job_role") or None
    st.session_state.edu_base = make_table(data.get("education"), EDU_COLUMNS)
    st.session_state.exp_base = make_table(data.get("experience"), EXP_COLUMNS)
    st.session_state.edu_rows = data.get("education", [])
    st.session_state.exp_rows = data.get("experience", [])
    st.session_state.resume_id = resume_id
    st.session_state.suggestions = []
    st.session_state.version = st.session_state.get("version", 0) + 1


def get_skills():
    parts = st.session_state.skills_text.split(",")
    return list(dict.fromkeys(p.strip() for p in parts if p.strip()))


def collect_data():
    data = {f: st.session_state[f].strip() for f in TEXT_FIELDS if f != "skills_text"}
    data["job_role"] = (st.session_state.job_role or "").strip()
    data["skills"] = get_skills()
    data["education"] = clean_rows(st.session_state.edu_rows)
    data["experience"] = clean_rows(st.session_state.exp_rows)
    return data


def show(kind, message):
    st.session_state.flash = (kind, message)


def on_suggest():
    try:
        st.session_state.suggestions = suggest_skills(st.session_state.job_role or "")
    except AIError as error:
        show("error", str(error))


def on_add_skills():
    skills = get_skills() + st.session_state.get("chosen", [])
    st.session_state.skills_text = ", ".join(dict.fromkeys(skills))
    st.session_state.chosen = []


def on_summary():
    try:
        st.session_state.summary = generate_summary(collect_data())
    except AIError as error:
        show("error", str(error))


def on_save():
    data = collect_data()
    errors = validate_resume(data)
    if errors:
        show("error", "Please fix these:\n\n" + "\n".join(f"- {e}" for e in errors))
        return
    try:
        st.session_state.resume_id = db.save_resume(data, st.session_state.resume_id)
        show("success", "Resume saved.")
    except db.DatabaseError as error:
        show("error", str(error))


def on_open(resume_id):
    try:
        data = db.get_resume(resume_id)
        if data:
            load_into_form(data, resume_id)
    except db.DatabaseError as error:
        show("error", str(error))


def on_delete(resume_id):
    try:
        db.delete_resume(resume_id)
        if st.session_state.resume_id == resume_id:
            st.session_state.resume_id = None
        show("success", "Resume deleted.")
    except db.DatabaseError as error:
        show("error", str(error))


if "resume_id" not in st.session_state:
    load_into_form({})

try:
    db.init_db()
    saved = db.list_resumes()
except db.DatabaseError as error:
    st.error(str(error))
    st.stop()

css = (config.BASE_DIR / "styles" / "style.css").read_text(encoding="utf-8")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
st.markdown(
    '<div class="app-header"><h1>AI Resume Builder</h1>'
    "<p>Fill in your details and create an ATS-friendly resume.</p></div>",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Saved resumes")
    st.button("New resume", on_click=load_into_form, args=({},))
    if saved:
        labels = {r["id"]: f'{r["full_name"]} ({r["job_role"]}) #{r["id"]}' for r in saved}
        chosen_id = st.selectbox("Choose a resume", list(labels), format_func=labels.get)
        st.button("Open", on_click=on_open, args=(chosen_id,))
        sure = st.checkbox("Yes, I want to delete it", key=f"sure_{chosen_id}")
        st.button("Delete", on_click=on_delete, args=(chosen_id,), disabled=not sure)
    else:
        st.caption("Nothing saved yet.")

if "flash" in st.session_state:
    kind, message = st.session_state.pop("flash")
    getattr(st, kind)(message)

personal, education, experience, skills, preview = st.tabs(
    ["Personal details", "Education", "Experience",
     "Skills and summary", "Preview"]
)


with personal:
    left, right = st.columns(2)
    left.text_input("Full name *", key="full_name")
    right.text_input("Email *", key="email")
    left.text_input("Phone *", key="phone")
    right.text_input("Location", key="location")
    left.text_input("LinkedIn", key="linkedin")
    right.text_input("GitHub", key="github")
    current = st.session_state.job_role
    options = ROLES + ([current] if current and current not in ROLES else [])
    st.selectbox("Job role * (choose or type your own)", options, index=None,
                 key="job_role", accept_new_options=True)

with education:
    st.caption("Add one row for each course. Years look like 2022.")
    edu = st.data_editor(st.session_state.edu_base, num_rows="dynamic",
                         key=f"edu_{st.session_state.version}")
    st.session_state.edu_rows = edu.fillna("").to_dict("records")

with experience:
    st.caption("Freshers can leave this empty. Dates: MM/YYYY or Present.")
    exp = st.data_editor(st.session_state.exp_base, num_rows="dynamic",
                         key=f"exp_{st.session_state.version}")
    st.session_state.exp_rows = exp.fillna("").to_dict("records")

with skills:
    st.button("Suggest skills with AI", on_click=on_suggest)
    if st.session_state.suggestions:
        st.multiselect("Pick the skills you really have",
                       st.session_state.suggestions, key="chosen")
        st.button("Add selected skills", on_click=on_add_skills)
    st.text_area("Technical skills (separate with commas)", key="skills_text")
    st.button("Write summary with AI", on_click=on_summary)
    st.text_area("Professional summary", key="summary", height=150)

with preview:
    data = collect_data()
    errors = validate_resume(data)
    if errors:
        st.warning("Fix these to download:\n\n" + "\n".join(f"- {e}" for e in errors))
    else:
        name = "_".join(data["full_name"].split())
        try:
            left, right = st.columns(2)
            left.download_button("Download PDF", create_pdf(data),
                                 f"{name}_Resume.pdf", "application/pdf",
                                 on_click="ignore")
            right.download_button(
                "Download Word", create_docx(data), f"{name}_Resume.docx",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                on_click="ignore")
        except Exception as error:
            st.error(f"Could not create the file: {error}")

    if data["full_name"]:
        st.html(render_resume(data))

st.divider()
st.button("Save resume", type="primary", on_click=on_save)