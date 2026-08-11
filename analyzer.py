# analyzer.py
# Core logic that turns resume text + job description text into a
# skill match score, gap list, learning plan, and interview questions.

import re
from skill_data import extract_skills, COMMONLY_CORE_SKILLS
from question_bank import get_questions_for_skill

REQUIRED_MARKERS = [
    "required", "must have", "must-have", "mandatory", "essential",
    "should have", "need to have", "minimum qualifications"
]
PREFERRED_MARKERS = [
    "preferred", "nice to have", "nice-to-have", "good to have",
    "bonus", "plus", "optional", "desirable"
]

PREREQUISITES = {
    "Kubernetes": ["Docker"],
    "Spring Boot": ["Java", "OOP"],
    "Spring": ["Java", "OOP"],
    "Django": ["Python"],
    "Flask": ["Python"],
    "FastAPI": ["Python"],
    "React": ["JavaScript", "HTML", "CSS"],
    "Angular": ["JavaScript", "TypeScript"],
    "Next.js": ["React"],
    "TypeScript": ["JavaScript"],
    "Microservices": ["REST API", "Docker"],
    "System Design": ["DBMS", "Computer Networks"],
    "Deep Learning": ["Machine Learning"],
    "TensorFlow": ["Machine Learning"],
    "PyTorch": ["Machine Learning"],
}


def _split_sentences_by_importance(jd_text: str):
    required_text, preferred_text, neutral_text = [], [], []
    lines = re.split(r'[\n\.]', jd_text)
    for line in lines:
        low = line.lower()
        if any(m in low for m in REQUIRED_MARKERS):
            required_text.append(line)
        elif any(m in low for m in PREFERRED_MARKERS):
            preferred_text.append(line)
        else:
            neutral_text.append(line)
    return " ".join(required_text), " ".join(preferred_text), " ".join(neutral_text)


def analyze(resume_text: str, jd_text: str):
    resume_skills = extract_skills(resume_text)

    required_text, preferred_text, neutral_text = _split_sentences_by_importance(jd_text)
    required_skills = extract_skills(required_text)
    preferred_skills = extract_skills(preferred_text)
    neutral_skills = extract_skills(neutral_text)

    if not required_skills and not preferred_skills:
        required_skills = neutral_skills
    else:
        required_skills = required_skills | (neutral_skills - preferred_skills)

    all_jd_skills = required_skills | preferred_skills
    if not all_jd_skills:
        all_jd_skills = extract_skills(jd_text)
        required_skills = all_jd_skills
        preferred_skills = set()

    matched = resume_skills & all_jd_skills
    missing_required = required_skills - resume_skills
    missing_preferred = preferred_skills - resume_skills - missing_required

    total_weight = len(required_skills) * 2 + len(preferred_skills) * 1
    earned_weight = (
        len(required_skills & resume_skills) * 2 +
        len(preferred_skills & resume_skills) * 1
    )
    match_score = round((earned_weight / total_weight) * 100) if total_weight > 0 else 0

    missing_all = list(missing_required) + list(missing_preferred)
    ordered_missing = _order_by_prerequisites(missing_all)

    learning_plan = _build_learning_plan(ordered_missing, resume_skills)
    interview_questions = {
        skill: get_questions_for_skill(skill) for skill in ordered_missing[:6]
    }

    return {
        "match_score": match_score,
        "matched_skills": sorted(matched),
        "missing_required": sorted(missing_required),
        "missing_preferred": sorted(missing_preferred),
        "learning_plan": learning_plan,
        "interview_questions": interview_questions,
        "resume_skills": sorted(resume_skills),
    }


def _order_by_prerequisites(missing_skills):
    remaining = list(dict.fromkeys(missing_skills))

    def depth(skill, seen=None):
        seen = seen or set()
        if skill in seen:
            return 0
        seen.add(skill)
        prereqs = PREREQUISITES.get(skill, [])
        missing_prereqs = [p for p in prereqs if p in remaining]
        if not missing_prereqs:
            return 0
        return 1 + max(depth(p, seen) for p in missing_prereqs)

    ordered = sorted(remaining, key=lambda s: depth(s))
    return ordered


def _build_learning_plan(ordered_missing, resume_skills):
    plan = []
    for skill in ordered_missing:
        prereqs = PREREQUISITES.get(skill, [])
        have_prereqs = [p for p in prereqs if p in resume_skills]
        if have_prereqs:
            note = (
                f"Since you already know {', '.join(have_prereqs)}, "
                f"build on that foundation to pick up {skill} rather than starting from zero."
            )
        else:
            note = f"Start {skill} from the fundamentals with small hands-on projects."
        plan.append({"skill": skill, "advice": note})
    return plan


ACTION_VERBS = [
    "Developed", "Built", "Designed", "Implemented", "Engineered",
    "Architected", "Optimized", "Automated", "Deployed", "Led"
]

IMPACT_TEMPLATES = [
    "{verb} a {tech} application with {feature}, improving {benefit}.",
]


def improve_bullet(raw_bullet: str, detected_skills: set):
    text = raw_bullet.strip().rstrip(".")
    if not text:
        return ""

    skills_found = extract_skills(text) | detected_skills

    lowered = text.lower()
    first_word = lowered.split(" ", 1)[0] if lowered else ""
    if any(first_word == v.lower() for v in ACTION_VERBS):
        return re.sub(
            r'\s+', ' ',
            f"{text}, with a focus on clean structure, maintainability, and measurable functionality."
        ).strip()

    weak_starts = ["made", "did", "worked on", "created", "used", "i "]
    for w in weak_starts:
        if lowered.startswith(w):
            text = text[len(w):].strip()
            break

    body = text[0].lower() + text[1:] if text else ""
    verb = "Developed"

    body_lower = body.lower()
    already_mentioned = any(s.lower() in body_lower for s in skills_found)

    if skills_found and not already_mentioned:
        tech_phrase = ", ".join(sorted(skills_found))
        tail = f" using {tech_phrase}"
    else:
        tail = ""

    rewritten = (
        f"{verb} {body}{tail}, with a focus on clean structure, "
        f"maintainability, and measurable functionality."
    )
    rewritten = re.sub(r'\s+', ' ', rewritten).strip()
    return rewritten