import re
from typing import Dict, List


SKILL_KNOWLEDGE_BASE = {
    "python": {
        "canonical": "Python",
        "category": "Backend",
        "parent": "Programming Language",
        "related": ["FastAPI", "Flask", "Django", "Machine Learning"],
        "synonyms": ["python3", "py"],
    },
    "java": {
        "canonical": "Java",
        "category": "Backend",
        "parent": "Programming Language",
        "related": ["Spring Boot", "JVM", "Microservices"],
        "synonyms": ["core java", "j2ee"],
    },
    "jvm": {
        "canonical": "JVM",
        "category": "Backend",
        "parent": "Java Backend",
        "related": ["Java", "Spring Boot"],
        "synonyms": ["java virtual machine"],
    },
    "javascript": {
        "canonical": "JavaScript",
        "category": "Frontend",
        "parent": "Programming Language",
        "related": ["React", "Node.js", "Frontend"],
        "synonyms": ["js", "ecmascript"],
    },
    "typescript": {
        "canonical": "TypeScript",
        "category": "Frontend",
        "parent": "Programming Language",
        "related": ["JavaScript", "React", "Angular"],
        "synonyms": ["ts"],
    },
    "react": {
        "canonical": "React",
        "category": "Frontend",
        "parent": "Frontend Framework",
        "related": ["JavaScript", "TypeScript", "Redux", "Frontend"],
        "synonyms": ["react.js", "reactjs"],
    },
    "redux": {
        "canonical": "Redux",
        "category": "Frontend",
        "parent": "State Management",
        "related": ["React", "Frontend"],
        "synonyms": ["redux toolkit"],
    },
    "html": {
        "canonical": "HTML",
        "category": "Frontend",
        "parent": "Markup Language",
        "related": ["CSS", "Frontend"],
        "synonyms": ["html5"],
    },
    "css": {
        "canonical": "CSS",
        "category": "Frontend",
        "parent": "Styling",
        "related": ["HTML", "Tailwind CSS", "Bootstrap"],
        "synonyms": ["css3"],
    },
    "tailwind": {
        "canonical": "Tailwind CSS",
        "category": "Frontend",
        "parent": "CSS Framework",
        "related": ["CSS", "Frontend"],
        "synonyms": ["tailwindcss", "tailwind css"],
    },
    "bootstrap": {
        "canonical": "Bootstrap",
        "category": "Frontend",
        "parent": "CSS Framework",
        "related": ["CSS", "Frontend"],
        "synonyms": ["bootstrap css"],
    },
    "node": {
        "canonical": "Node.js",
        "category": "Backend",
        "parent": "Backend Runtime",
        "related": ["JavaScript", "Express"],
        "synonyms": ["node.js", "nodejs"],
    },
    "express": {
        "canonical": "Express.js",
        "category": "Backend",
        "parent": "Backend Framework",
        "related": ["Node.js", "REST API"],
        "synonyms": ["express.js", "expressjs"],
    },
    "fastapi": {
        "canonical": "FastAPI",
        "category": "Backend",
        "parent": "Python Backend Framework",
        "related": ["Python", "REST API"],
        "synonyms": ["fast api"],
    },
    "flask": {
        "canonical": "Flask",
        "category": "Backend",
        "parent": "Python Backend Framework",
        "related": ["Python", "REST API"],
        "synonyms": ["flask api"],
    },
    "django": {
        "canonical": "Django",
        "category": "Backend",
        "parent": "Python Backend Framework",
        "related": ["Python", "REST API"],
        "synonyms": ["django rest framework", "drf"],
    },
    "spring boot": {
        "canonical": "Spring Boot",
        "category": "Backend",
        "parent": "Java Backend Framework",
        "related": ["Java", "JVM", "Microservices"],
        "synonyms": ["springboot", "spring"],
    },
    "rest api": {
        "canonical": "REST API",
        "category": "Backend",
        "parent": "API Development",
        "related": ["FastAPI", "Flask", "Django", "Express.js"],
        "synonyms": ["restful api", "api development", "apis"],
    },
    "mysql": {
        "canonical": "MySQL",
        "category": "Database",
        "parent": "Relational Database",
        "related": ["SQL", "Database"],
        "synonyms": ["my sql"],
    },
    "postgresql": {
        "canonical": "PostgreSQL",
        "category": "Database",
        "parent": "Relational Database",
        "related": ["SQL", "Database"],
        "synonyms": ["postgres", "postgre sql"],
    },
    "sqlite": {
        "canonical": "SQLite",
        "category": "Database",
        "parent": "Relational Database",
        "related": ["SQL", "Database"],
        "synonyms": ["sqlite3"],
    },
    "mongodb": {
        "canonical": "MongoDB",
        "category": "Database",
        "parent": "NoSQL Database",
        "related": ["NoSQL", "Database"],
        "synonyms": ["mongo db", "mongo"],
    },
    "sql": {
        "canonical": "SQL",
        "category": "Database",
        "parent": "Query Language",
        "related": ["MySQL", "PostgreSQL", "SQLite"],
        "synonyms": ["structured query language"],
    },
    "machine learning": {
        "canonical": "Machine Learning",
        "category": "AI/ML",
        "parent": "Artificial Intelligence",
        "related": ["Python", "Scikit-learn", "TensorFlow", "PyTorch"],
        "synonyms": ["ml"],
    },
    "deep learning": {
        "canonical": "Deep Learning",
        "category": "AI/ML",
        "parent": "Machine Learning",
        "related": ["TensorFlow", "PyTorch", "Neural Networks"],
        "synonyms": ["dl"],
    },
    "tensorflow": {
        "canonical": "TensorFlow",
        "category": "AI/ML",
        "parent": "Deep Learning Framework",
        "related": ["Deep Learning", "Keras", "Neural Networks"],
        "synonyms": ["tf"],
    },
    "keras": {
        "canonical": "Keras",
        "category": "AI/ML",
        "parent": "Deep Learning Framework",
        "related": ["TensorFlow", "Deep Learning"],
        "synonyms": [],
    },
    "pytorch": {
        "canonical": "PyTorch",
        "category": "AI/ML",
        "parent": "Deep Learning Framework",
        "related": ["Deep Learning", "Machine Learning"],
        "synonyms": ["torch"],
    },
    "scikit-learn": {
        "canonical": "Scikit-learn",
        "category": "AI/ML",
        "parent": "Machine Learning Library",
        "related": ["Machine Learning", "Python"],
        "synonyms": ["sklearn", "scikit learn"],
    },
    "pandas": {
        "canonical": "Pandas",
        "category": "AI/ML",
        "parent": "Data Analysis Library",
        "related": ["Python", "Data Science"],
        "synonyms": [],
    },
    "numpy": {
        "canonical": "NumPy",
        "category": "AI/ML",
        "parent": "Numerical Computing Library",
        "related": ["Python", "Data Science"],
        "synonyms": ["numpy"],
    },
    "nlp": {
        "canonical": "NLP",
        "category": "AI/ML",
        "parent": "Natural Language Processing",
        "related": ["Machine Learning", "Deep Learning", "LLM"],
        "synonyms": ["natural language processing"],
    },
    "rag": {
        "canonical": "RAG",
        "category": "GenAI",
        "parent": "Retrieval Augmented Generation",
        "related": ["LLM", "Embeddings", "Vector Database"],
        "synonyms": ["retrieval augmented generation"],
    },
    "llm": {
        "canonical": "LLM",
        "category": "GenAI",
        "parent": "Large Language Model",
        "related": ["GenAI", "RAG"],
        "synonyms": ["large language model"],
    },
    "docker": {
        "canonical": "Docker",
        "category": "DevOps",
        "parent": "Containerization",
        "related": ["Deployment", "CI/CD"],
        "synonyms": ["containerization"],
    },
    "git": {
        "canonical": "Git",
        "category": "Tools",
        "parent": "Version Control",
        "related": ["GitHub"],
        "synonyms": ["version control"],
    },
    "github": {
        "canonical": "GitHub",
        "category": "Tools",
        "parent": "Code Hosting",
        "related": ["Git"],
        "synonyms": ["git hub"],
    },
}


def normalize_text(text: str) -> str:
    if not text:
        return ""

    text = text.lower()
    text = re.sub(r"[^a-z0-9+#.\s-]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def build_search_terms(skill_key: str, skill_data: Dict) -> List[str]:
    terms = [skill_key, skill_data["canonical"].lower()]
    terms.extend([syn.lower() for syn in skill_data.get("synonyms", [])])
    return list(set(terms))


def skill_exists_in_text(text: str, search_term: str) -> bool:
    escaped = re.escape(search_term.lower())

    # For skills like C++, C#, Node.js, React.js
    pattern = r"(?<![a-zA-Z0-9])" + escaped + r"(?![a-zA-Z0-9])"

    return re.search(pattern, text) is not None


def extract_mapped_skills(text: str) -> List[Dict]:
    normalized_text = normalize_text(text)
    found_skills = []

    for skill_key, skill_data in SKILL_KNOWLEDGE_BASE.items():
        search_terms = build_search_terms(skill_key, skill_data)

        for term in search_terms:
            if skill_exists_in_text(normalized_text, term):
                found_skills.append({
                    "skill_name": skill_data["canonical"],
                    "skill_category": skill_data["category"],
                    "parent_skill": skill_data["parent"],
                    "related_skills": skill_data["related"],
                    "confidence_score": 0.90,
                    "matched_term": term
                })
                break

    return remove_duplicate_skills(found_skills)


def remove_duplicate_skills(skills: List[Dict]) -> List[Dict]:
    unique = []
    seen = set()

    for skill in skills:
        key = skill["skill_name"].lower()

        if key not in seen:
            unique.append(skill)
            seen.add(key)

    return unique


def get_category_summary(skills: List[Dict]) -> Dict:
    summary = {}

    for skill in skills:
        category = skill["skill_category"]
        summary[category] = summary.get(category, 0) + 1

    return summary


def detect_primary_domain(skills: List[Dict]) -> str:
    summary = get_category_summary(skills)

    if not summary:
        return "General"

    return max(summary, key=summary.get)


def build_semantic_profile(raw_text: str, basic_profile: Dict) -> Dict:
    mapped_skills = extract_mapped_skills(raw_text)
    category_summary = get_category_summary(mapped_skills)
    primary_domain = detect_primary_domain(mapped_skills)

    semantic_profile = {
        "candidate_name": basic_profile.get("name"),
        "email": basic_profile.get("email"),
        "phone": basic_profile.get("phone"),
        "education": basic_profile.get("education"),
        "experience_years": basic_profile.get("experience_years", 0),
        "projects": basic_profile.get("projects"),
        "primary_domain": primary_domain,
        "skills": mapped_skills,
        "skill_categories": category_summary,
        "profile_strength": calculate_profile_strength(
            mapped_skills=mapped_skills,
            experience_years=basic_profile.get("experience_years", 0),
            education=basic_profile.get("education"),
            projects=basic_profile.get("projects")
        )
    }

    return semantic_profile


def calculate_profile_strength(
    mapped_skills: List[Dict],
    experience_years: float,
    education,
    projects
) -> float:
    score = 0

    # Skill strength: max 40
    skill_count = len(mapped_skills)

    if skill_count >= 10:
        score += 40
    elif skill_count >= 7:
        score += 30
    elif skill_count >= 4:
        score += 20
    elif skill_count >= 1:
        score += 10

    # Experience strength: max 30
    if experience_years >= 5:
        score += 30
    elif experience_years >= 3:
        score += 22
    elif experience_years >= 1:
        score += 15

    # Education strength: max 15
    if education:
        score += 15

    # Project strength: max 15
    if projects:
        score += 15

    return min(score, 100)