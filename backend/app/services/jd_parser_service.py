import re
import json
from typing import Dict, List, Optional

from app.services.skill_mapper_service import (
    extract_mapped_skills,
    get_category_summary,
    detect_primary_domain,
)
from app.utils.text_cleaner import clean_resume_text, normalize_text_for_matching


REQUIRED_SKILL_KEYWORDS = [
    "required skills",
    "must have",
    "mandatory",
    "requirements",
    "required",
    "should have",
    "must possess",
]

PREFERRED_SKILL_KEYWORDS = [
    "preferred skills",
    "nice to have",
    "good to have",
    "preferred",
    "plus",
    "advantage",
]

RESPONSIBILITY_KEYWORDS = [
    "responsibilities",
    "roles and responsibilities",
    "duties",
    "what you will do",
    "job responsibilities",
]

EDUCATION_KEYWORDS = [
    "bachelor",
    "master",
    "degree",
    "b.tech",
    "btech",
    "m.tech",
    "mtech",
    "bca",
    "mca",
    "computer science",
    "engineering",
]


def extract_experience_requirement(text: str) -> float:
    normalized_text = normalize_text_for_matching(text)

    patterns = [
        r"(\d+)\+?\s*years?\s*of\s*experience",
        r"(\d+)\+?\s*years?\s*experience",
        r"minimum\s*(\d+)\+?\s*years?",
        r"min\s*(\d+)\+?\s*years?",
        r"at\s*least\s*(\d+)\+?\s*years?",
        r"(\d+)\+?\s*yrs?\s*of\s*experience",
        r"experience\s*[:\-]?\s*(\d+)\+?\s*years?",
    ]

    years = []

    for pattern in patterns:
        matches = re.findall(pattern, normalized_text)

        for match in matches:
            try:
                years.append(float(match))
            except ValueError:
                pass

    if years:
        return max(years)

    return 0.0


def split_text_into_sections(text: str) -> Dict[str, str]:
    lines = [line.strip() for line in text.split("\n") if line.strip()]

    sections = {
        "required": "",
        "preferred": "",
        "responsibilities": "",
        "education": "",
        "general": text,
    }

    current_section = "general"

    for line in lines:
        lower_line = line.lower()

        if any(keyword in lower_line for keyword in REQUIRED_SKILL_KEYWORDS):
            current_section = "required"
            sections[current_section] += line + "\n"
            continue

        if any(keyword in lower_line for keyword in PREFERRED_SKILL_KEYWORDS):
            current_section = "preferred"
            sections[current_section] += line + "\n"
            continue

        if any(keyword in lower_line for keyword in RESPONSIBILITY_KEYWORDS):
            current_section = "responsibilities"
            sections[current_section] += line + "\n"
            continue

        if any(keyword in lower_line for keyword in EDUCATION_KEYWORDS):
            current_section = "education"
            sections[current_section] += line + "\n"
            continue

        sections[current_section] += line + "\n"

    return sections


def extract_required_skills(text: str) -> List[Dict]:
    sections = split_text_into_sections(text)

    required_text = sections.get("required") or ""

    # If no clear required section is found, use full JD text.
    if len(required_text.strip()) < 20:
        required_text = text

    return extract_mapped_skills(required_text)


def extract_preferred_skills(text: str) -> List[Dict]:
    sections = split_text_into_sections(text)

    preferred_text = sections.get("preferred") or ""

    if len(preferred_text.strip()) < 20:
        return []

    return extract_mapped_skills(preferred_text)


def extract_responsibilities(text: str) -> Optional[str]:
    sections = split_text_into_sections(text)
    responsibilities = sections.get("responsibilities")

    if responsibilities and len(responsibilities.strip()) > 20:
        return responsibilities.strip()

    lines = [line.strip() for line in text.split("\n") if line.strip()]
    responsibility_lines = []

    for line in lines:
        lower_line = line.lower()

        if any(word in lower_line for word in ["develop", "build", "design", "maintain", "manage", "implement", "create"]):
            responsibility_lines.append(line)

    return "\n".join(responsibility_lines[:6]) if responsibility_lines else None


def extract_education_requirement(text: str) -> Optional[str]:
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    education_lines = []

    for line in lines:
        lower_line = line.lower()

        if any(keyword in lower_line for keyword in EDUCATION_KEYWORDS):
            education_lines.append(line)

    return "\n".join(education_lines[:4]) if education_lines else None


def remove_duplicate_skills(skills: List[Dict]) -> List[Dict]:
    unique = []
    seen = set()

    for skill in skills:
        key = skill.get("skill_name", "").lower()

        if key and key not in seen:
            unique.append(skill)
            seen.add(key)

    return unique


def skill_names(skills: List[Dict]) -> List[str]:
    return [skill["skill_name"] for skill in skills if skill.get("skill_name")]


def build_jd_profile(
    job_title: str,
    department: Optional[str],
    required_skills_text: Optional[str],
    job_description: Optional[str],
    min_experience: Optional[float] = 0
) -> Dict:
    combined_text = f"""
    {job_title or ""}
    {department or ""}
    {required_skills_text or ""}
    {job_description or ""}
    """

    cleaned_text = clean_resume_text(combined_text)

    required_skills_from_jd = extract_required_skills(cleaned_text)
    preferred_skills = extract_preferred_skills(cleaned_text)

    all_skills = remove_duplicate_skills(required_skills_from_jd + preferred_skills)

    category_summary = get_category_summary(all_skills)
    primary_domain = detect_primary_domain(all_skills)

    extracted_experience = extract_experience_requirement(cleaned_text)

    final_min_experience = max(
        float(min_experience or 0),
        float(extracted_experience or 0)
    )

    jd_profile = {
        "job_title": job_title,
        "department": department,
        "minimum_experience": final_min_experience,
        "required_skills": required_skills_from_jd,
        "preferred_skills": preferred_skills,
        "all_skills": all_skills,
        "required_skill_names": skill_names(required_skills_from_jd),
        "preferred_skill_names": skill_names(preferred_skills),
        "all_skill_names": skill_names(all_skills),
        "primary_domain": primary_domain,
        "skill_categories": category_summary,
        "responsibilities": extract_responsibilities(cleaned_text),
        "education_requirement": extract_education_requirement(cleaned_text),
        "raw_jd_text": cleaned_text,
    }

    return jd_profile


def build_jd_profile_json(
    job_title: str,
    department: Optional[str],
    required_skills_text: Optional[str],
    job_description: Optional[str],
    min_experience: Optional[float] = 0
) -> str:
    jd_profile = build_jd_profile(
        job_title=job_title,
        department=department,
        required_skills_text=required_skills_text,
        job_description=job_description,
        min_experience=min_experience
    )

    return json.dumps(jd_profile)