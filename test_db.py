from database import db

db.init_db()

sample = {"full_name": "Test User", "email": "test@example.com", "job_role": "Data Analyst"}

resume_id = db.save_resume(sample)
print("Saved with ID:", resume_id)
print("Read back:", db.get_resume(resume_id)["full_name"])

sample["job_role"] = "Python Developer"
db.save_resume(sample, resume_id)
print("Updated role:", db.get_resume(resume_id)["job_role"])

db.delete_resume(resume_id)
print("After delete:", db.get_resume(resume_id))