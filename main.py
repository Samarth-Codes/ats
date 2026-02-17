"""
Minimal FastAPI backend for resume scoring.
"""

from fastapi import FastAPI
from pydantic import BaseModel
from scorer import score_resume

app = FastAPI(title="Resume Scorer API")


class ScoreRequest(BaseModel):
    resume_text: str
    job_description: str


class ScoreResponse(BaseModel):
    required_skills: list[str]
    required_skill_coverage: float
    general_skill_score: float
    title_score: float
    impact_score: float
    final_score: float


@app.post("/score")
def score_endpoint(request: ScoreRequest) -> dict:
    """
    Score a resume against a job description.
    First validates mandatory requirements, then scores if passed.
    
    Accepts:
        - resume_text: The candidate's resume as text
        - job_description: The job description as text
    
    Returns (if rejected):
        - status: "rejected"
        - reasons: List of rejection reasons
        - final_score: 0
    
    Returns (if accepted):
        - status: "accepted"
        - required_skills: List of required skills
        - required_skill_coverage: Percentage of required skills covered
        - general_skill_score: General keyword match score
        - title_score: Title match score
        - impact_score: Quantified achievement score
        - final_score: Weighted average score
    """
    result = score_resume(request.resume_text, request.job_description)
    return result


@app.get("/")
def root():
    """Health check endpoint."""
    return {"status": "ok", "message": "Resume Scorer API is running"}
