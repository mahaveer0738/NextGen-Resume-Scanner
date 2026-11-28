# 🚀 NextGen Resume Scanner (v2.3)

<div align="center">
  <img src="https://img.shields.io/badge/Python-3.12-blue?style=for-the-badge&logo=python" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi" alt="FastAPI">
  <img src="https://img.shields.io/badge/LangGraph-Agentic_AI-orange?style=for-the-badge" alt="LangGraph">
  <img src="https://img.shields.io/badge/Groq-LPU_Inference-f55036?style=for-the-badge" alt="Groq">
  <img src="https://img.shields.io/badge/Direct_ATS-Engine-10b981?style=for-the-badge" alt="ATS Engine">
  <img src="https://img.shields.io/badge/UI_Animations-Laser_Scan_&_Counters-8b5cf6?style=for-the-badge" alt="UI Animations">
  <img src="https://img.shields.io/badge/JWT-Authentication-purple?style=for-the-badge" alt="JWT">
</div>

<br/>

An advanced, high-speed multi-agent AI resume analyzer built with **LangGraph** and powered by **Groq LPU Inference**. Unlike standard resume parsers that rely on slow, monolithic LLM calls prone to rate-limiting and timeouts, this project uses an optimized **Parallel Agentic Workflow** combining local RAG embeddings, direct ATS structural scoring, and live web research tools to deliver comprehensive, actionable career insights in seconds with a beautiful, modern animated user interface.

---

## 🎨 Interactive Animated UI & Scanning Experience (v2.3)

We've completely overhauled the user experience with cutting-edge visual feedback and smooth animations:

| Feature | Description |
| :--- | :--- |
| **⚡ Holographic Laser Scanner** | Active document preview with a pulsing neon emerald-cyan laser beam traversing up and down across the document during AI parsing. |
| **🔄 4-Stage Multi-Agent Tracker** | Live progress bar and step indicators synchronized with the LangGraph pipeline (*RAG Vectors* ➔ *Groq ATS Scorer* ➔ *Keywords* ➔ *Live Jobs & Market*). |
| **📈 Dynamic Numerical Counters** | Smooth cubic-bezier ease-out counting animation ticking the overall ATS score, match rates, and found keyword counts up from `0` to final values. |
| **⭕ Animated Conic Score Gauge** | Circular ATS score gauge smoothly fills in real-time in sync with the score counter, dynamically switching color palette (Emerald for >70, Crimson for <50). |
| **📊 Expanding Category Breakdown Bars** | Category bars (Formatting, Contact Info, Quantified Impact, Experience) slide open from `0%` to their target percentages with CSS bezier transitions. |
| **🍱 Staggered Bento Grid Entrance** | All Bento Box diagnostic cards slide and pop into position with staggered entrance animations upon dashboard load. |
| **✨ Tool Suite Loading States** | Dedicated pulsing AI rings and multi-step progress indicators across **Job Matcher**, **Cover Letter Generator**, and **Interview Prep**. |

---

## 🎥 Demos & Video Showcases

Explore our video demonstrations showing the powerful capabilities of the NextGen Resume Scanner in action:

- [🎬 Light Theme: Analysis & Home Page Walkthrough](Demo_Videos/Light_theme_Analyse_Page_Home_Page.mp4)
- [🎬 Dark Theme: Resume Analysis Demo](Demo_Videos/Resume_Analyse_Page_Dark_Theme.mp4)

*(Note: Click the links above to download or view the videos directly in your browser on GitHub)*

---

## 🆕 Recent Updates (v2.3 Architecture & UX Polish)

- **🎨 High-Tech Holographic Laser Scanner**: Replaced basic loading spinners with an animated laser sweep and 4-stage pipeline progress tracking.
- **⚡ Pure High-Speed Groq Engine**: Powered by Groq's dedicated LPU hardware (`openai/gpt-oss-20b`) delivering sub-second response times (>300 tokens/sec) and zero 504 deadline timeouts.
- **📊 Animated Score Dashboard**: Added easing number tickers, animated circular gauge fill, expanding category progress bars, and staggered Bento Box card pop-in.
- **🔢 Direct ATS Structural Engine**: Built-in deterministic ATS scoring evaluating contact information, quantified impact metrics, formatting standards, and keyword density.
- **🔀 3-Way Parallel Fan-Out in LangGraph**: ATS scoring, skill extraction, and personalized coaching run concurrently at the exact same moment.
- **🛡️ Persistent Scan History & JWT Auth**: Full user accounts, encrypted passwords, JWT token sessions, and persistent SQLite scan history.
- **⚡ Instant Hash Caching**: Content-hash MD5 caching returns instant analysis results (< 0.05s) for identical resumes.

---

## ✨ Features (What it does for you)

- **📈 Instant ATS Parsing Score**: Upload your resume and instantly see how Applicant Tracking Systems (ATS) read your document with an overall score and 5-category breakdown.
- **🎯 Smart Job Matcher**: Compare your current resume with any job description you paste to see compatibility percentage, matched skills, and missing requirements.
- **💡 Actionable Improvements**: Get pinpoint AI suggestions to improve specific bullet points and rewrite your accomplishments using the XYZ formula.
- **💼 Real Active Job Recommendations**: Connects to the Remotive API to fetch live, active remote job listings matching your detected profile.
- **💰 Live Market Salary Data**: Discover your market worth with live estimated salary ranges sourced directly from internet searches.
- **🎤 AI Interview Prep**: Automatically generate tailored technical, behavioral, and situational interview questions with model answer strategies.
- **✉️ Auto Cover Letter Generation**: Generate a tailored, professional cover letter targeting your specific role based on your actual resume data.

---

## ⚙️ Technical Architecture (Under the hood)

- **🤖 LangGraph Agentic Orchestration**: Routes the resume through specialized AI agents running in concurrent fan-out branches.
- **🧠 In-Memory RAG Engine**: Uses local HuggingFace embeddings (`all-MiniLM-L6-v2`) cached in-memory with FAISS for semantic section retrieval.
- **⚡ High-Throughput Inference**: Utilizes Groq LPUs for extreme generation speed, structured JSON output, and robust uptime.
- **🕸️ Live Web Research**: The Web Research Agent dynamically queries DuckDuckGo, Tavily, and Wikipedia for industry trends and market demand.
- **💼 Live Job Search Tool**: Direct REST integration with the **Remotive Jobs API** for current remote postings.
- **🚀 Ultra-Fast FastAPI Backend**: Async Python endpoints to orchestrate the LangGraph workflow concurrently.
- **💻 Zero-Build Frontend**: Pure HTML/CSS/Vanilla JS frontend with no npm or node_modules build overhead.

---

## 🧠 The Agentic Architecture Pipeline

```mermaid
flowchart TD
    %% Styling Classes
    classDef inputNode fill:#1e293b,stroke:#64748b,stroke-width:2px,color:#f8fafc;
    classDef ragNode fill:#4338ca,stroke:#6366f1,stroke-width:2px,color:#ffffff;
    classDef groqNode fill:#ea580c,stroke:#f97316,stroke-width:2px,color:#ffffff;
    classDef toolNode fill:#059669,stroke:#10b981,stroke-width:2px,color:#ffffff;
    classDef endNode fill:#15803d,stroke:#22c55e,stroke-width:2px,color:#ffffff;

    %% Entry & RAG
    START(["📄 Upload Resume (PDF / DOCX)"]):::inputNode --> PARSE["📄 parse_node<br/><b>Engine:</b> FAISS Vector Store + HuggingFace MiniLM<br/><i>In-Memory Semantic Chunking & Indexing</i>"]:::ragNode

    %% 3-Way Parallel Fan-Out
    PARSE -->|"Parallel Branch 1"| ATS["🔢 ats_node<br/><b>Engine:</b> Groq + Direct ATS Evaluator<br/><i>Scores formatting, verbs, metrics, contact info</i>"]:::groqNode
    PARSE -->|"Parallel Branch 2"| KW["🔑 keyword_node<br/><b>Engine:</b> Groq LPU Inference<br/><i>Extracts role & matching/missing skills</i>"]:::groqNode
    PARSE -->|"Parallel Branch 3"| SUG["💡 suggestions_node<br/><b>Engine:</b> Groq Fast Reasoning<br/><i>Actionable resume rewrite recommendations</i>"]:::groqNode

    %% Sub-Branch 2: Parallel Search Tools
    KW -->|"Parallel Tool 1"| WEB["🌐 web_research_node<br/><b>Engine:</b> DuckDuckGo + Wikipedia<br/><i>Trending skills & salary range</i>"]:::toolNode
    KW -->|"Parallel Tool 2"| JOB["💼 job_search_node<br/><b>Engine:</b> Remotive Remote Jobs API<br/><i>Real live remote job openings</i>"]:::toolNode

    %% Join / Fan-In
    ATS --> AGG["✅ aggregator_node<br/><i>LangGraph Fan-In / Synchronization Barrier</i>"]:::ragNode
    SUG --> AGG
    WEB --> AGG
    JOB --> AGG

    %% Output
    AGG --> OUTPUT(["📊 Results Dashboard & SQLite History"]):::endNode
```

---

## 🛠️ Tech Stack

* **Frontend**: Pure HTML5, CSS3 (Modern Floating Pill Navbar, Light/Dark Theme), Vanilla JavaScript
* **Backend Framework**: FastAPI + Uvicorn + Python 3.12
* **Agent Orchestration**: LangGraph + LangChain
* **Embeddings / Local RAG**: HuggingFace (`all-MiniLM-L6-v2`), FAISS Vector Store
* **Inference Engine**: Groq (`openai/gpt-oss-20b`) on LPU hardware
* **Database & Auth**: SQLite, SQLAlchemy, Passlib (Bcrypt), Python-JOSE (JWT)
* **Live Tools**: DuckDuckGo Search, Tavily Search API, Remotive Jobs API, Wikipedia API

---

## 🚀 How to Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/mahaveer0738/NextGen-Resume-Scanner.git
cd NextGen-Resume-Scanner/backend
```

### 2. Create a Virtual Environment & Install Dependencies
```bash
python -m venv venv

# Windows:
.\venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a `.env` file in the `backend/` directory and add your free API keys:
```env
GOOGLE_API_KEY=your_gemini_key_here
GROQ_API_KEY=your_groq_key_here
TAVILY_API_KEY=your_tavily_key_here  # Optional
```

### 4. Run the Backend Server
```bash
# Ensure you are in the backend/ directory
python -m uvicorn main:app --port 8000
```
Visit `http://localhost:8000/docs` to test the API directly via Swagger UI.

### 5. Open the Frontend
The frontend requires NO build steps! Simply:
1. Open your File Explorer.
2. Navigate to `NextGen-Resume-Scanner/frontend/`.
3. Double-click `index.html` to open it in your browser.
4. Upload a resume and watch the AI Agents work!

---
*Built to revolutionize how resumes are analyzed by utilizing true Agentic AI workflows.*

---
<div align="center">
  <b>Made with ❤️ by Mahaveer (NIT Surat)</b>
</div>
