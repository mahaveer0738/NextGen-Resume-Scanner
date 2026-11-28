"""
============================================================
  agents/suggestions_agent.py  —  AI Suggestions Agent

  📌 WHAT DOES THIS AGENT DO?
     Reads the ATS score + resume text and generates
     SPECIFIC, ACTIONABLE improvement suggestions.
     Not generic tips — actual advice based on THIS resume.
     Includes automatic Gemini fallback if Groq encounters issues.
============================================================
"""

from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from config import GROQ_API_KEY, GROQ_MODEL, GOOGLE_API_KEY, GEMINI_MODEL
import json
import re


def run_suggestions_agent(resume_text: str, ats_score: int, include_critical_fixes: bool = False) -> dict:
    """
    Generates personalized improvement suggestions.
    
    📌 OPTIMIZED (v2.1):
       When include_critical_fixes=True (ATS < 50), generates BOTH
       suggestions AND critical fixes in a SINGLE LLM call instead
       of two separate calls. Saves 1 API call.

    Args:
        resume_text           : Extracted resume text
        ats_score             : The ATS score from ats_agent
        include_critical_fixes: If True, also generate critical fixes in same call

    Returns:
        dict with suggestions list (and optionally critical_fixes)
    """

    fixes_instruction = ""
    fixes_json = ""
    if include_critical_fixes:
        fixes_instruction = f"""

URGENT: This resume scored only {ats_score}/100 — it will be REJECTED by most ATS systems.
In addition to suggestions, also generate 3 CRITICAL must-do fixes targeting the weakest areas."""
        fixes_json = """,
  "critical_fixes": [
    {{
      "section": "<formatting|keywords|contact_info|work_experience|education>",
      "issue": "<what's wrong>",
      "fix": "<specific action to take>",
      "priority": "<P0-Must Fix|P1-Important>"
    }}
  ],
  "estimated_score_after_fixes": <integer 65-90>"""

    prompt = f"""
You are a professional resume coach. The resume below scored {ats_score}/100 on ATS.
{fixes_instruction}

RESUME:
-------
{resume_text[:4000]}
-------

Give 6 specific, actionable improvement suggestions for this resume.
Be SPECIFIC — mention exact sections or content that needs fixing.

Respond ONLY with valid JSON:
{{
  "suggestions": [
    {{
      "title": "<short title of the suggestion>",
      "description": "<specific advice in 1-2 sentences>",
      "priority": "<High|Medium|Low>"
    }}
  ]{fixes_json}
}}
"""

    response_content = None

    # ── PRIMARY ENGINE: Google Gemini (Best for creative writing & personalized coaching) ──
    if GOOGLE_API_KEY:
        try:
            gemini_llm = ChatGoogleGenerativeAI(
                model=GEMINI_MODEL,
                google_api_key=GOOGLE_API_KEY,
                temperature=0.4,
                request_timeout=10,
                max_output_tokens=700,
                max_retries=1
            )
            response = gemini_llm.invoke([HumanMessage(content=prompt)])
            response_content = response.content
        except Exception as e:
            print(f"   ⚠️ Gemini suggestion coaching failed ({str(e)}), trying Groq...")

    # ── FALLBACK ENGINE: Groq (Ultra-fast failover) ──
    if not response_content and GROQ_API_KEY and GROQ_MODEL:
        try:
            groq_llm = ChatGroq(
                model=GROQ_MODEL,
                groq_api_key=GROQ_API_KEY,
                temperature=0.4,
                request_timeout=7,
                max_retries=1
            )
            response = groq_llm.invoke([HumanMessage(content=prompt)])
            response_content = response.content
        except Exception as e:
            print(f"   ⚠️ Groq suggestion fallback failed: {str(e)}")

    if not response_content:
        result = _fallback_suggestions(ats_score)
        if include_critical_fixes:
            result["critical_fixes"] = _fallback_critical_fixes_list(ats_score)
            result["estimated_score_after_fixes"] = 78
        return result

    parsed = _parse_json_response(response_content)
    if not parsed.get("suggestions"):
        result = _fallback_suggestions(ats_score)
        if include_critical_fixes:
            result["critical_fixes"] = _fallback_critical_fixes_list(ats_score)
            result["estimated_score_after_fixes"] = 78
        return result
    return parsed


def _fallback_critical_fixes_list(score: int) -> list:
    """Returns fallback critical fixes as a list (for merged response)."""
    return [
        {
            "section": "work_experience",
            "issue": "Missing quantified metrics and impact statements.",
            "fix": "Rewrite bullets using XYZ formula: Accomplished [X] as measured by [Y], by doing [Z].",
            "priority": "P0-Must Fix"
        },
        {
            "section": "keywords",
            "issue": "Low density of industry-standard tools and frameworks.",
            "fix": "Add key technologies directly into project descriptions and skills header.",
            "priority": "P0-Must Fix"
        },
        {
            "section": "formatting",
            "issue": "Section headers may not match standard ATS labels.",
            "fix": "Use standard labels: 'Work Experience', 'Education', 'Technical Skills', 'Projects'.",
            "priority": "P1-Important"
        }
    ]


def _fallback_suggestions(ats_score: int) -> dict:
    return {
        "suggestions": [
            {
                "title": "Quantify Achievements with Metrics",
                "description": "Add measurable numbers, percentages, and outcomes to your work bullets (e.g. 'Improved API response time by 35%').",
                "priority": "High"
            },
            {
                "title": "Strengthen Technical Skills Section",
                "description": "Group your technologies by category (Languages, Frameworks, Cloud, Databases) for faster ATS and recruiter scanning.",
                "priority": "High"
            },
            {
                "title": "Lead with Strong Action Verbs",
                "description": "Start each experience bullet with impactful verbs like Engineered, Architected, Automated, or Spearheaded instead of 'Responsible for'.",
                "priority": "Medium"
            },
            {
                "title": "Add LinkedIn and GitHub Links",
                "description": "Ensure clean, clickable hyperlinks to your GitHub portfolio and LinkedIn profile are present in the contact header.",
                "priority": "Medium"
            },
            {
                "title": "Align Keywords with Target Role",
                "description": "Review job postings for your target title and weave common industry terms naturally throughout your experience.",
                "priority": "Low"
            }
        ]
    }


def _parse_json_response(raw_text: str) -> dict:
    if isinstance(raw_text, list):
        raw_text = "".join([block.get("text", "") for block in raw_text if isinstance(block, dict)])
    elif not isinstance(raw_text, str):
        raw_text = str(raw_text)

    cleaned = re.sub(r"```(?:json)?", "", raw_text).strip().strip("`").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except Exception:
                pass
        return {"suggestions": []}
