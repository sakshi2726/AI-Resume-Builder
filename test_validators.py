from utils.validators import validate_resume

resume = {
    "full_name": "",
    "email": "abc",
    "phone": "123",
    "job_role": "Data Analyst",
    "education": [
        {"degree": "BSc", "institution": "Test University",
         "start_year": "2024", "end_year": "2020"}
    ],
    "experience": [],
}

print("Bad data:")
for error in validate_resume(resume):
    print("-", error)

resume.update(full_name="Test User", email="test@example.com", phone="+91 98765 43210")
resume["education"][0].update(start_year="2020", end_year="2024")

print("Good data:", validate_resume(resume))