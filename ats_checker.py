# ats_checker.py
# Rule-based ATS (Applicant Tracking System) friendliness checker.
# Unlike the job-match analysis, this looks at the resume alone -- structure,
# formatting, and readability signals that ATS parsers commonly choke on.

import re

SECTION_KEYWORDS = {
    "Contact Info": ["email", "phone", "linkedin", "@"],
    "Summary/Objective": ["summary", "objective", "profile"],
    "Experience": ["experience", "work history", "employment", "internship"],
    "Education": ["education", "academic", "university", "college", "b.tech", "bachelor"],
    "Skills": ["skills", "technical skills", "technologies"],
    "Projects": ["projects", "project"],
}

ACTION_VERBS = [
    "developed", "built", "designed", "implemented", "engineered", "led", "managed",
    "created", "optimized", "automated", "deployed", "analyzed", "improved", "reduced",
    "increased", "collaborated", "architected",
]

EMAIL_RE = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')
PHONE_RE = re.compile(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3,5}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}')


def check_ats(resume_text: str) -> dict:
    text = resume_text
    lower = text.lower()
    word_count = len(text.split())

    issues = []
    strengths = []
    breakdown = {}

    # 1. Contact info
    has_email = bool(EMAIL_RE.search(text))
    has_phone = bool(PHONE_RE.search(text))
    contact_score = (int(has_email) + int(has_phone)) / 2 * 100
    breakdown["Contact Information"] = round(contact_score)
    if has_email:
        strengths.append("Email address detected.")
    else:
        issues.append("No email address detected — ATS systems and recruiters expect a clear email.")
    if has_phone:
        strengths.append("Phone number detected.")
    else:
        issues.append("No phone number detected.")

    # 2. Standard sections
    found_sections = [s for s, kws in SECTION_KEYWORDS.items() if any(k in lower for k in kws)]
    section_score = len(found_sections) / len(SECTION_KEYWORDS) * 100
    breakdown["Standard Sections"] = round(section_score)
    missing_sections = [s for s in SECTION_KEYWORDS if s not in found_sections]
    if missing_sections:
        issues.append(f"Missing or unclear sections: {', '.join(missing_sections)}.")
    else:
        strengths.append("All standard resume sections detected (Experience, Education, Skills, etc).")

    # 3. Action verbs
    verb_count = sum(1 for v in ACTION_VERBS if v in lower)
    verb_score = min(verb_count / 6, 1) * 100
    breakdown["Action-Oriented Language"] = round(verb_score)
    if verb_count >= 6:
        strengths.append("Strong use of action verbs (e.g. developed, built, implemented).")
    else:
        issues.append("Limited use of strong action verbs — start bullet points with words like "
                       "'Developed', 'Built', or 'Implemented' instead of 'Worked on' or 'Made'.")

    # 4. Length
    if 250 <= word_count <= 900:
        length_score = 100
        strengths.append(f"Resume length ({word_count} words) is in a good range for ATS parsing.")
    elif word_count < 250:
        length_score = max(word_count / 250 * 100, 20)
        issues.append(f"Resume seems short ({word_count} words) — ATS and recruiters may read this as lacking detail.")
    else:
        length_score = max(100 - (word_count - 900) / 10, 40)
        issues.append(f"Resume seems long ({word_count} words) — consider trimming toward one page.")
    breakdown["Length"] = round(length_score)

    # 5. Formatting red flags (heuristic: excessive irregular whitespace usually means
    # tables/columns/text-boxes, which many ATS parsers mangle or skip entirely)
    weird_spacing = len(re.findall(r'\s{4,}', text))
    formatting_score = 100 if weird_spacing < 5 else max(100 - weird_spacing * 2, 30)
    breakdown["ATS-Friendly Formatting"] = round(formatting_score)
    if weird_spacing >= 5:
        issues.append("Unusual spacing detected in the extracted text — this often means the resume "
                       "uses tables, columns, or text boxes, which many ATS systems fail to parse "
                       "correctly. A single-column, simple layout is safest.")
    else:
        strengths.append("No major formatting red flags detected during text extraction.")

    # 6. Bullet points
    bullet_count = len(re.findall(r'(^|\n)\s*[•\-\u2022]', text))
    bullet_score = 100 if bullet_count >= 5 else (bullet_count / 5) * 100
    breakdown["Bullet Point Usage"] = round(bullet_score)
    if bullet_count >= 5:
        strengths.append("Good use of bullet points for scannability.")
    else:
        issues.append("Few bullet points detected — bulleted achievements scan better than paragraphs, "
                       "for both ATS parsers and human recruiters.")

    overall = round(sum(breakdown.values()) / len(breakdown))

    return {
        "ats_score": overall,
        "breakdown": breakdown,
        "strengths": strengths,
        "issues": issues,
    }