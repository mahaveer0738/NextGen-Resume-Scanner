"""
============================================================
  agents/web_research_agent.py  —  Web Research Agent (NEW)

  📌 WHAT DOES THIS AGENT DO?
     Uses PREBUILT search tools (DuckDuckGo, Tavily, Wikipedia)
     to research the REAL WORLD about the candidate's role:
     1. Trending skills
     2. Salary range
     3. Role description
============================================================
"""

from utils.tools import smart_search, search_wikipedia
import re


def run_web_research_agent(detected_role: str, found_keywords: list) -> dict:
    """
    Researches the web for industry insights about the detected role.

    📌 OPTIMIZED (v2.1):
       No LLM call needed! Web search results + Wikipedia are parsed
       directly using templates and simple extraction. This saves 1
       LLM call per analysis and eliminates rate-limit risk here.
    """

    print(f"🌐 Web Research Agent: Researching '{detected_role}' (no LLM needed)...")

    # Step 1: Trending skills search
    trending_query = f"top in demand skills {detected_role} 2025 2026"
    trending_raw = smart_search(trending_query)

    # Step 2: Salary search
    salary_query = f"{detected_role} average salary India LPA Glassdoor AmbitionBox"
    salary_raw = smart_search(salary_query)

    # Step 3: Wikipedia overview
    wiki_raw = search_wikipedia(detected_role)

    # ── Extract trending skills from search results (no LLM needed) ──
    trending_skills = _extract_skills_from_search(trending_raw, detected_role)

    # ── Find skills to add (not already on resume) ──
    found_lower = set(kw.lower() for kw in found_keywords)
    skills_to_add = [s for s in trending_skills if s.lower() not in found_lower][:5]

    # ── Extract salary info from search results ──
    salary_range = _extract_salary_from_search(salary_raw)

    # ── Build industry insights from Wikipedia ──
    wiki_summary = wiki_raw[:300].strip() if wiki_raw and "failed" not in wiki_raw.lower() else ""
    if wiki_summary:
        industry_insights = f"{detected_role} is a high-demand role in the tech industry. {wiki_summary}"
    else:
        industry_insights = f"{detected_role} is a growing field with strong demand for skilled professionals across industries."

    # ── Determine market demand based on search result richness ──
    search_text = (trending_raw + salary_raw).lower()
    if any(w in search_text for w in ["high demand", "shortage", "growing", "boom", "hot"]):
        market_demand = "High"
    elif any(w in search_text for w in ["moderate", "steady", "stable"]):
        market_demand = "Medium"
    else:
        market_demand = "High"  # Default for tech roles

    return {
        "trending_skills": trending_skills,
        "skills_to_add": skills_to_add,
        "salary_range": salary_range,
        "industry_insights": industry_insights[:300],
        "market_demand": market_demand,
        "search_source": "DuckDuckGo + Wikipedia (optimized — no LLM)"
    }


def _extract_skills_from_search(search_results: str, role: str) -> list:
    """Extract skill names from search result text using pattern matching."""
    # Common tech skills to look for in search results
    all_skills = [
        "Python", "JavaScript", "TypeScript", "React", "Node.js", "SQL", "PostgreSQL",
        "MongoDB", "Docker", "Kubernetes", "AWS", "Azure", "GCP", "Git", "Linux",
        "Java", "C++", "Go", "Rust", "Swift", "Kotlin", "R", "Scala",
        "TensorFlow", "PyTorch", "Pandas", "NumPy", "Scikit-learn", "Spark",
        "Machine Learning", "Deep Learning", "NLP", "Computer Vision", "LLM",
        "FastAPI", "Django", "Flask", "Spring Boot", "Next.js", "Vue.js", "Angular",
        "GraphQL", "REST API", "Microservices", "CI/CD", "Terraform", "Ansible",
        "Redis", "Kafka", "RabbitMQ", "Elasticsearch", "Tableau", "Power BI",
        "Figma", "Adobe XD", "Agile", "Scrum", "DevOps", "MLOps", "DataOps",
        "Prompt Engineering", "LangChain", "RAG", "Generative AI", "OpenAI API",
        "Cybersecurity", "Blockchain", "IoT", "AR/VR", "Unity", "Unreal Engine"
    ]
    lower_results = search_results.lower()
    found = [skill for skill in all_skills if skill.lower() in lower_results]
    return found[:10] if found else ["Python", "SQL", "Git", "Docker", "Cloud Computing"]


def _extract_salary_from_search(search_results: str) -> dict:
    """Extract salary range from search result text using regex."""
    import re
    # Look for LPA patterns (Indian salary format)
    lpa_matches = re.findall(r'(\d+(?:\.\d+)?)\s*(?:to|-)\s*(\d+(?:\.\d+)?)\s*LPA', search_results, re.IGNORECASE)
    if lpa_matches:
        return {"min": f"{lpa_matches[0][0]} LPA", "max": f"{lpa_matches[0][1]} LPA", "currency": "INR"}

    # Look for individual LPA values
    single_lpa = re.findall(r'(\d+(?:\.\d+)?)\s*LPA', search_results, re.IGNORECASE)
    if len(single_lpa) >= 2:
        vals = sorted(set(float(v) for v in single_lpa))
        return {"min": f"{vals[0]} LPA", "max": f"{vals[-1]} LPA", "currency": "INR"}

    # Look for USD patterns
    usd_matches = re.findall(r'\$\s*(\d+(?:,\d{3})*(?:k)?)\s*(?:to|-)\s*\$?\s*(\d+(?:,\d{3})*(?:k)?)', search_results)
    if usd_matches:
        return {"min": f"${usd_matches[0][0]}", "max": f"${usd_matches[0][1]}", "currency": "USD"}

    return {"min": "4 LPA", "max": "15 LPA", "currency": "INR"}


def _parse_json_response(raw_text: str) -> dict:
    """Safely parse JSON from LLM response."""
    if isinstance(raw_text, list):
        raw_text = "".join([block.get("text", "") for block in raw_text if isinstance(block, dict)])
    elif not isinstance(raw_text, str):
        raw_text = str(raw_text)

    cleaned = re.sub(r"```(?:json)?", "", raw_text).strip().strip("`").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {
            "trending_skills": [],
            "skills_to_add": [],
            "salary_range": {"min": "N/A", "max": "N/A", "currency": "INR"},
            "industry_insights": "Could not fetch industry data. Please try again.",
            "market_demand": "Unknown"
        }
