"""
============================================================
  agents/job_search_agent.py  —  Real Job Search Agent (NEW)

  📌 WHAT DOES THIS AGENT DO?
     Searches for REAL remote job listings using the
     Remotive API — a 100% FREE job board API!
============================================================
"""

from utils.tools import search_real_jobs


def run_job_search_agent(detected_role: str, found_keywords: list) -> dict:
    """
    Searches for real job listings matching the resume profile.

    📌 OPTIMIZED (v2.1):
       No LLM call needed! Job listings from Remotive are already
       structured JSON. We generate the match summary using templates
       instead of wasting an LLM call on simple text formatting.
    """

    print(f"💼 Job Search Agent: Finding jobs for '{detected_role}' (no LLM needed)...")

    top_skills = found_keywords[:3] if found_keywords else []
    search_query = detected_role
    if top_skills:
        search_query += f" {' '.join(top_skills)}"

    print(f"   🔍 Search query: '{search_query}'")

    jobs = search_real_jobs(search_query)

    # ── Build analysis from job data directly (no LLM needed) ──
    if jobs:
        top_job = jobs[0].get("title", detected_role)
        company = jobs[0].get("company", "leading companies")

        # Extract skills mentioned in job descriptions
        all_desc = " ".join(j.get("description", "") for j in jobs).lower()
        skill_candidates = [
            "Python", "JavaScript", "React", "Node.js", "SQL", "AWS", "Docker",
            "Kubernetes", "Git", "Java", "TypeScript", "Go", "Linux", "CI/CD",
            "Machine Learning", "REST API", "Agile", "MongoDB", "PostgreSQL",
            "TensorFlow", "FastAPI", "Django", "GraphQL", "Redis", "Kafka"
        ]
        skills_in_demand = [s for s in skill_candidates if s.lower() in all_desc][:5]
        if not skills_in_demand:
            skills_in_demand = found_keywords[:5] if found_keywords else ["Problem Solving", "System Architecture", "APIs"]

        analysis = {
            "match_summary": f"Found {len(jobs)} open positions matching your profile as a {detected_role}. "
                           f"Top opportunity: {top_job} at {company}. "
                           f"Your skills in {', '.join(found_keywords[:3]) if found_keywords else 'this domain'} align well with current market demand.",
            "top_recommendation": f"{top_job} at {company}",
            "skills_in_demand": skills_in_demand
        }
    else:
        analysis = {
            "match_summary": f"Your profile is well-suited for {detected_role} positions in software and tech. "
                           f"Remote job boards currently have openings in this space.",
            "top_recommendation": f"Senior {detected_role}",
            "skills_in_demand": found_keywords[:5] if found_keywords else ["Communication", "Version Control", "Clean Architecture"]
        }

    return {
        "job_listings": jobs,
        "search_query_used": search_query,
        "total_found": len(jobs),
        **analysis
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
        return {}
