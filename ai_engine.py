# ai_engine.py
# Genuinely dynamic, LLM-powered resume analysis using Google's Gemini API
# (free tier — no credit card required).

import os
import json
from google import genai

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")


def _get_client():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Create a .env file in the backend folder "
            "with GEMINI_API_KEY=your_key_here before running AI analysis."
        )
    return genai.Client(api_key=api_key)


# ---------- Resume vs Job Description match analysis ----------

ANALYSIS_SYSTEM_PROMPT = """You are an expert technical recruiter and career coach analyzing \
how well a candidate's resume matches a job description.

Return ONLY valid JSON matching this exact schema. No markdown code fences, no preamble, \
no explanation outside the JSON:

{
  "match_score": <integer 0-100>,
  "matched_skills": [<string>, ...],
  "missing_required": [<string>, ...],
  "missing_preferred": [<string>, ...],
  "learning_plan": [{"skill": <string>, "advice": <string>}, ...],
  "interview_questions": {"<skill name>": [<question string>, ...], ...}
}

Rules:
- match_score should reflect how well the resume covers the job description's requirements, \
weighting explicitly required skills more heavily than preferred/nice-to-have ones.
- learning_plan should be ordered so foundational/prerequisite skills come before skills that \
depend on them (e.g. Docker before Kubernetes, Java before Spring Boot). Each "advice" string \
should be specific and reference what the candidate already knows where relevant.
- interview_questions should include 3-4 fresh, specific questions per entry in missing_required \
and missing_preferred (cap total entries at 6, prioritizing missing_required first).
- Base every field strictly on the actual resume and job description text provided. Do not \
invent skills, experience, projects, or qualifications that are not present in the resume."""


def ai_analyze(resume_text: str, jd_text: str) -> dict:
    client = _get_client()
    prompt = (
        f"{ANALYSIS_SYSTEM_PROMPT}\n\n"
        f"RESUME:\n{resume_text}\n\n---\n\nJOB DESCRIPTION:\n{jd_text}"
    )

    response = client.models.generate_content(model=MODEL, contents=prompt)

    raw = response.text.strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()

    data = json.loads(raw)

    data.setdefault("match_score", 0)
    data.setdefault("matched_skills", [])
    data.setdefault("missing_required", [])
    data.setdefault("missing_preferred", [])
    data.setdefault("learning_plan", [])
    data.setdefault("interview_questions", {})
    data.setdefault("resume_skills", data.get("matched_skills", []))
    return data


# ---------- Resume bullet rewrite ----------

BULLET_SYSTEM_PROMPT = """You are a resume-writing expert. Rewrite the given resume bullet point \
to be more impactful: use a strong action verb, name specific technologies, and frame it with \
measurable outcomes where reasonable.

Do NOT invent achievements, metrics, or technologies that are not implied by the original text.
Return ONLY the rewritten bullet point as plain text — no quotes, no preamble, no markdown."""


def ai_improve_bullet(bullet_text: str) -> str:
    client = _get_client()
    prompt = f"{BULLET_SYSTEM_PROMPT}\n\nBULLET:\n{bullet_text}"

    response = client.models.generate_content(model=MODEL, contents=prompt)
    return response.text.strip()


# ---------- ATS (Applicant Tracking System) friendliness score ----------

ATS_SYSTEM_PROMPT = """You are an ATS (Applicant Tracking System) compatibility expert. Evaluate \
the given resume purely on how well it would be parsed and scored by automated ATS software \
(like Workday, Greenhouse, or Naukri's ATS) -- NOT against any specific job description.

Return ONLY valid JSON matching this exact schema. No markdown code fences, no preamble:

{
  "ats_score": <integer 0-100>,
  "breakdown": {
    "Contact Information": <integer 0-100>,
    "Standard Sections": <integer 0-100>,
    "Action-Oriented Language": <integer 0-100>,
    "Length": <integer 0-100>,
    "ATS-Friendly Formatting": <integer 0-100>,
    "Bullet Point Usage": <integer 0-100>
  },
  "strengths": [<string>, ...],
  "issues": [<string>, ...]
}

Rules:
- Judge based on: presence of clear contact info, standard section headers (Experience, \
Education, Skills, Projects), use of strong action verbs, appropriate length (roughly \
250-900 words / around one page), absence of complex formatting that ATS parsers often \
fail on (tables, columns, text boxes, graphics), and consistent use of bullet points.
- strengths and issues should be specific, actionable, and reference what's actually in \
the resume text -- do not give generic advice unrelated to the actual content.
- Do not invent content that isn't in the resume."""


def ai_ats_score(resume_text: str) -> dict:
    client = _get_client()
    prompt = f"{ATS_SYSTEM_PROMPT}\n\nRESUME:\n{resume_text}"

    response = client.models.generate_content(model=MODEL, contents=prompt)

    raw = response.text.strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()

    data = json.loads(raw)
    data.setdefault("ats_score", 0)
    data.setdefault("breakdown", {})
    data.setdefault("strengths", [])
    data.setdefault("issues", [])
    return data