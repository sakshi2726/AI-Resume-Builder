from services.ai_service import AIError, generate_summary, suggest_skills

data = {
    "job_role": "Data Analyst",
    "skills": ["Python", "SQL", "Excel"],
    "education": [{"degree": "BSc Computer Science", "end_year": "2025"}],
    "experience": [],
}

try:
    print("Skills:", suggest_skills(data["job_role"]))
    print("\nSummary:", generate_summary(data))
except AIError as error:
    print("Error:", error)