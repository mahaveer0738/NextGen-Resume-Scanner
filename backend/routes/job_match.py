"""
============================================================
  routes/job_match.py  —  Job Match API Endpoint
============================================================
"""

from typing import Optional
from sqlalchemy.orm import Session
from fastapi import APIRouter, UploadFile, File, Form, Depends
import json

from agents.parser_agent import extract_text_from_file
from agents.job_match_agent import run_job_match_agent
from database import get_db
import models
from utils.auth_utils import get_optional_user

router = APIRouter()


@router.post("/job-match")
async def job_match(
    file: UploadFile = File(...),
    job_description: str = Form(...),
    current_user: Optional[models.User] = Depends(get_optional_user),
    db: Session = Depends(get_db)
):
    """
    Compares resume against a job description.

    Accepts:
        - file           : Resume file (PDF/DOCX)
        - job_description: Job description text (pasted by user)

    Returns: JSON with compatibility score and matched/missing skills
    """

    file_bytes = await file.read()
    resume_text = extract_text_from_file(file_bytes, file.filename)

    result = run_job_match_agent(resume_text, job_description)

    # Normalize response keys so frontend gets both naming conventions
    comp_score = result.get("compatibility_score", 0)
    matched = result.get("matched_requirements", [])
    missing = result.get("missing_requirements", [])
    recommendation = result.get("recommendation", "")
    label = result.get("label", "Match")

    normalized_data = {
        "compatibility_score": comp_score,
        "match_percentage": comp_score,
        "matched_requirements": matched,
        "found_skills": matched,
        "missing_requirements": missing,
        "missing_skills": missing,
        "recommendation": recommendation,
        "summary": recommendation,
        "label": label
    }

    # Save to history if logged in
    if current_user:
        try:
            history_record = models.ScanHistory(
                user_id=current_user.id,
                filename=file.filename,
                scan_type="job_match",
                match_percent=float(comp_score) if comp_score is not None else None,
                full_result=json.dumps(normalized_data)
            )
            db.add(history_record)
            db.commit()
        except Exception:
            db.rollback()

    return {
        "success": True,
        "data": normalized_data
    }
