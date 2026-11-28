"""
============================================================
  routes/analyze.py  —  Resume Analysis API Endpoint (v2.2)

  📌 WHAT'S NEW IN v2.2?
     - Resume hash caching: identical resumes return instant results
     - JWT authentication support (optional)
     - If user is logged in → save result to scan_history DB
     - If user is a guest   → still works, result not saved
     - Returns user info in response when authenticated

  📌 ENDPOINT:
     POST /api/analyze
     Headers (optional): Authorization: Bearer <token>
     Body: multipart/form-data with "file" field
============================================================
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional
import json
import hashlib
import time

from agents.parser_agent import extract_text_from_file
from graph.resume_graph import run_resume_analysis
from config import MAX_FILE_SIZE_BYTES
from database import get_db
import models
from utils.auth_utils import get_optional_user

router = APIRouter()

# ── In-memory cache: resume text hash → analysis result ──
# Avoids re-running the full pipeline for identical resumes.
# Cleared on server restart. For production, use Redis or SQLite.
_analysis_cache = {}
_CACHE_MAX_SIZE = 50  # Keep last 50 unique resumes


@router.post("/analyze")
async def analyze_resume(
    file: UploadFile = File(...),
    current_user: Optional[models.User] = Depends(get_optional_user),
    db: Session = Depends(get_db)
):
    """
    Main resume analysis endpoint.

    Accepts: A PDF or DOCX file upload
    Returns: JSON with ATS score, keywords, suggestions, jobs, etc.

    📌 v2.2: Uses content-hash caching — if the same resume text
    was analyzed before, returns cached results instantly.
    """

    # ── STEP 1: Validate file size ──────────────────────
    file_bytes = await file.read()

    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail="File too large. Maximum size is 5MB."
        )

    # ── STEP 2: Extract text using Parser Agent ──────────
    resume_text = extract_text_from_file(file_bytes, file.filename)

    # ── STEP 3: Check cache (hash-based) ─────────────────
    text_hash = hashlib.md5(resume_text.encode()).hexdigest()
    cached = _analysis_cache.get(text_hash)

    if cached:
        print(f"   ⚡ Cache HIT — returning instant results (hash: {text_hash[:8]}...)")
        result = cached
    else:
        # ── STEP 4: Run the LangGraph Pipeline ──────────────
        start_time = time.time()
        result = run_resume_analysis(resume_text)
        elapsed = time.time() - start_time
        print(f"   ⏱️ Pipeline completed in {elapsed:.1f}s")

        # Store in cache (evict oldest if full)
        if len(_analysis_cache) >= _CACHE_MAX_SIZE:
            oldest_key = next(iter(_analysis_cache))
            del _analysis_cache[oldest_key]
        _analysis_cache[text_hash] = result

    # ── STEP 5: Save to history if user is logged in ────
    scan_id = None
    if current_user:
        try:
            # Extract key metrics for quick summary columns
            ats_score     = result.get("ats", {}).get("overall_score")
            detected_role = result.get("keywords", {}).get("detected_role")
            match_percent = result.get("keywords", {}).get("match_percent")

            history_record = models.ScanHistory(
                user_id       = current_user.id,
                filename      = file.filename,
                scan_type     = "full_analysis",
                ats_score     = ats_score,
                detected_role = detected_role,
                match_percent = match_percent,
                full_result   = json.dumps(result)
            )
            db.add(history_record)
            db.commit()
            db.refresh(history_record)
            scan_id = history_record.id
            print(f"   💾 Saved scan history #{scan_id} for user '{current_user.username}'")
        except Exception as e:
            print(f"   ⚠️ Failed to save history: {e}")
            # Don't fail the whole request if history save fails
            db.rollback()

    # ── STEP 6: Return JSON to the frontend ──────────────
    response = {
        "success": True,
        "filename": file.filename,
        "data": result,
        "cached": cached is not None
    }

    if current_user:
        response["scan_id"]  = scan_id
        response["username"] = current_user.username

    return response
