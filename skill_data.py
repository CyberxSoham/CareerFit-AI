# skill_data.py
# A curated skill database for tech/SDE roles.
# Each skill maps to a list of keyword variants used for matching (case-insensitive).

SKILL_DATABASE = {
    "Java": ["java"],
    "Python": ["python"],
    "C++": ["c++", "cpp"],
    "C": [" c ", "c programming"],
    "JavaScript": ["javascript", "js"],
    "TypeScript": ["typescript"],
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "React": ["react", "react.js", "reactjs"],
    "Angular": ["angular"],
    "Vue": ["vue", "vue.js"],
    "Node.js": ["node.js", "nodejs", "node"],
    "Express.js": ["express.js", "expressjs", "express"],
    "Flask": ["flask"],
    "Django": ["django"],
    "FastAPI": ["fastapi"],
    "Spring Boot": ["spring boot", "springboot"],
    "Spring": ["spring framework", "spring"],
    "SQL": ["sql"],
    "MySQL": ["mysql"],
    "PostgreSQL": ["postgresql", "postgres"],
    "MongoDB": ["mongodb", "mongo"],
    "SQLite": ["sqlite"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes", "k8s"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"],
    "GCP": ["gcp", "google cloud"],
    "Git": ["git"],
    "GitHub": ["github"],
    "REST API": ["rest api", "restful api", "rest"],
    "GraphQL": ["graphql"],
    "Linux": ["linux"],
    "DSA": ["data structures", "algorithms", "dsa"],
    "OOP": ["oop", "object oriented", "object-oriented"],
    "DBMS": ["dbms", "database management"],
    "Computer Networks": ["computer networks", "networking", "computer networking"],
    "Operating Systems": ["operating systems", "os concepts"],
    "System Design": ["system design"],
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning", "dl"],
    "NLP": ["nlp", "natural language processing"],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "JUnit": ["junit"],
    "CI/CD": ["ci/cd", "continuous integration", "continuous deployment"],
    "Jenkins": ["jenkins"],
    "Agile": ["agile", "scrum"],
    "Microservices": ["microservices"],
    "JWT": ["jwt", "json web token"],
    "OAuth": ["oauth"],
    "Redis": ["redis"],
    "Kafka": ["kafka"],
    "Selenium": ["selenium"],
    "Postman": ["postman"],
    "Cybersecurity": ["cybersecurity", "cyber security", "penetration testing", "vulnerability assessment"],
    "Cryptography": ["cryptography", "encryption"],
    "Bootstrap": ["bootstrap"],
    "Tailwind CSS": ["tailwind"],
    "Next.js": ["next.js", "nextjs"],
    "Firebase": ["firebase"],
}

COMMONLY_CORE_SKILLS = {
    "DSA", "OOP", "SQL", "Git", "REST API", "System Design",
    "Java", "Python", "JavaScript", "DBMS", "Computer Networks", "Operating Systems"
}

import re


def extract_skills(text: str):
    if not text:
        return set()
    lowered = text.lower()
    found = set()
    for canonical, variants in SKILL_DATABASE.items():
        for variant in variants:
            v = variant.strip().lower()
            if not v:
                continue
            pattern = r'(?<![a-z0-9+#.])' + re.escape(v) + r'(?![a-z0-9+#])'
            if re.search(pattern, lowered):
                found.add(canonical)
                break
    return found