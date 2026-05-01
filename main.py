from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

from fastapi import FastAPI, UploadFile, File
import PyPDF2
import re

app = FastAPI()


# -------------------------------
# Basic Routes
# -------------------------------

@app.get("/")
def home():
    return {"message": "🚀 Job Copilot is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


# -------------------------------
# Resume Upload (PDF Reader)
# -------------------------------

@app.post("/upload-resume/")
async def upload_resume(file: UploadFile = File(...)):
    text = ""

    try:
        pdf = PyPDF2.PdfReader(file.file)

        for page in pdf.pages:
            text += page.extract_text() or ""

        return {
            "message": "Resume processed successfully",
            "preview": text[:500]
        }

    except Exception as e:
        return {
            "error": "Failed to read PDF",
            "details": str(e)
        }


# -------------------------------
# Text Cleaning Function
# -------------------------------

def clean_text(text):
    STOPWORDS = {
    "and", "or", "the", "in", "on", "at", "a", "an",
    "with", "for", "to", "of", "is", "are",
    "i", "have", "has", "had", "experience"
}
   
    text = re.sub(r"[^\w\s]", "", text)
    words = text.lower().split()

    # normalize words
    normalized = []
    for word in words:
        if word.endswith("s"):
            word = word[:-1]  # remove plural 's'
        if word == "apis":
            word = "api"
        normalized.append(word)

    # remove stopwords
    return [word for word in normalized if word not in STOPWORDS]


# -------------------------------
# Resume vs Job Matching
# -------------------------------

@app.post("/analyze-job/")
def analyze_job(resume: str, job: str):
    resume_words = set(clean_text(resume))
    job_words = set(clean_text(job))

    matched = resume_words.intersection(job_words)

    score = (len(matched) / len(job_words)) * 100 if job_words else 0

    return {
        "match_score": round(score, 2),
        "matched_keywords": list(matched)[:20]
    }


#open ai integration
from openai import OpenAI

client = OpenAI(api_key=api_key)


@app.post("/ai-analyze/")
def ai_analyze(resume: str, job: str):

    prompt = f"""
You are an expert recruiter.

Analyze the resume vs job.

Return ONLY in JSON format like this:

{{
  "match_percentage": "...",
  "missing_skills": ["..."],
  "suggestions": ["..."],
  "improved_resume": "..."
}}

Resume:
{resume}

Job:
{job}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    import json

    response_text = response.choices[0].message.content

    # 🧹 Step 1: Clean the AI response
    cleaned = response_text.strip()

    # Remove ```json ... ``` if present
    if cleaned.startswith("```"):
        cleaned = cleaned.replace("```json", "").replace("```", "").strip()

    # 🧠 Step 2: Parse JSON safely
    try:
        parsed = json.loads(cleaned)
    except Exception as e:
        parsed = {
            "error": str(e),
            "raw_output": response_text
        }

    return parsed