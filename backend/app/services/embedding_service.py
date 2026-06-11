import json
from typing import Dict, List, Tuple

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


# Free local embedding model
# First time it will download automatically.
MODEL_NAME = "all-MiniLM-L6-v2"

_embedding_model = None


def get_embedding_model():
    global _embedding_model

    if _embedding_model is None:
        _embedding_model = SentenceTransformer(MODEL_NAME)

    return _embedding_model


def safe_json_loads(value):
    if not value:
        return {}

    if isinstance(value, dict):
        return value

    try:
        return json.loads(value)
    except Exception:
        return {}


def list_to_text(items: List[str]) -> str:
    if not items:
        return ""

    return ", ".join([str(item) for item in items if item])


def skills_to_text(skills: List[Dict]) -> str:
    if not skills:
        return ""

    parts = []

    for skill in skills:
        skill_name = skill.get("skill_name", "")
        category = skill.get("skill_category", "")
        parent = skill.get("parent_skill", "")
        related = skill.get("related_skills", [])

        related_text = list_to_text(related)

        parts.append(
            f"{skill_name} {category} {parent} {related_text}"
        )

    return " ".join(parts)


def build_jd_comparison_text(jd_profile: Dict) -> str:
    required_skills = jd_profile.get("required_skills", [])
    preferred_skills = jd_profile.get("preferred_skills", [])
    responsibilities = jd_profile.get("responsibilities", "")
    education = jd_profile.get("education_requirement", "")
    primary_domain = jd_profile.get("primary_domain", "")
    job_title = jd_profile.get("job_title", "")
    department = jd_profile.get("department", "")

    text = f"""
    Job Title: {job_title}
    Department: {department}
    Primary Domain: {primary_domain}
    Required Skills: {skills_to_text(required_skills)}
    Preferred Skills: {skills_to_text(preferred_skills)}
    Responsibilities: {responsibilities}
    Education Requirement: {education}
    """

    return " ".join(text.split())


def build_candidate_comparison_text(candidate_profile: Dict) -> str:
    semantic_profile = candidate_profile.get("semantic_profile", {})

    candidate_name = candidate_profile.get("name", "")
    skills = semantic_profile.get("skills", candidate_profile.get("skills", []))
    education = candidate_profile.get("education", "")
    projects = candidate_profile.get("projects", "")
    primary_domain = semantic_profile.get("primary_domain", candidate_profile.get("domain", ""))
    experience_years = candidate_profile.get("experience_years", 0)

    text = f"""
    Candidate Name: {candidate_name}
    Primary Domain: {primary_domain}
    Experience Years: {experience_years}
    Skills: {skills_to_text(skills)}
    Education: {education}
    Projects: {projects}
    """

    return " ".join(text.split())


def get_embedding(text: str):
    model = get_embedding_model()
    embedding = model.encode([text])
    return embedding


def calculate_semantic_similarity(text1: str, text2: str) -> float:
    if not text1 or not text2:
        return 0.0

    embedding1 = get_embedding(text1)
    embedding2 = get_embedding(text2)

    similarity = cosine_similarity(embedding1, embedding2)[0][0]

    # Convert 0-1 to 0-100
    score = float(similarity * 100)

    return round(max(0, min(score, 100)), 2)


def normalize_skill_name(skill_name: str) -> str:
    if not skill_name:
        return ""

    return skill_name.strip().lower()


def get_skill_names_from_skill_objects(skills: List[Dict]) -> List[str]:
    skill_names = []

    for skill in skills:
        name = skill.get("skill_name")

        if name:
            skill_names.append(name)

    return skill_names


def calculate_skill_overlap(
    jd_required_skills: List[Dict],
    candidate_skills: List[Dict]
) -> Tuple[float, List[str], List[str]]:
    jd_skill_names = get_skill_names_from_skill_objects(jd_required_skills)
    candidate_skill_names = get_skill_names_from_skill_objects(candidate_skills)

    jd_normalized = {normalize_skill_name(skill) for skill in jd_skill_names}
    candidate_normalized = {normalize_skill_name(skill) for skill in candidate_skill_names}

    if not jd_normalized:
        return 0.0, [], []

    matched_normalized = jd_normalized.intersection(candidate_normalized)
    missing_normalized = jd_normalized.difference(candidate_normalized)

    matched_skills = [
        skill for skill in jd_skill_names
        if normalize_skill_name(skill) in matched_normalized
    ]

    missing_skills = [
        skill for skill in jd_skill_names
        if normalize_skill_name(skill) in missing_normalized
    ]

    score = (len(matched_normalized) / len(jd_normalized)) * 100

    return round(score, 2), matched_skills, missing_skills


def calculate_related_skill_bonus(
    jd_required_skills: List[Dict],
    candidate_skills: List[Dict]
) -> float:
    """
    Gives small bonus when exact skill is missing but related skill exists.

    Example:
    JD asks FastAPI.
    Candidate has Python and Flask.
    Candidate should receive some related-skill bonus.
    """

    candidate_skill_names = {
        normalize_skill_name(skill.get("skill_name", ""))
        for skill in candidate_skills
    }

    bonus = 0

    for jd_skill in jd_required_skills:
        jd_skill_name = normalize_skill_name(jd_skill.get("skill_name", ""))
        related_skills = jd_skill.get("related_skills", [])

        # If exact skill already exists, no need bonus.
        if jd_skill_name in candidate_skill_names:
            continue

        for related_skill in related_skills:
            if normalize_skill_name(related_skill) in candidate_skill_names:
                bonus += 5
                break

    return min(bonus, 20)


def calculate_experience_match_score(
    jd_min_experience: float,
    candidate_experience: float
) -> float:
    jd_min_experience = float(jd_min_experience or 0)
    candidate_experience = float(candidate_experience or 0)

    if jd_min_experience <= 0:
        return 100.0

    if candidate_experience >= jd_min_experience:
        return 100.0

    score = (candidate_experience / jd_min_experience) * 100

    return round(max(0, min(score, 100)), 2)


def compare_jd_with_candidate(
    jd_profile,
    candidate_profile
) -> Dict:
    jd_profile = safe_json_loads(jd_profile)
    candidate_profile = safe_json_loads(candidate_profile)

    jd_text = build_jd_comparison_text(jd_profile)
    candidate_text = build_candidate_comparison_text(candidate_profile)

    semantic_similarity_score = calculate_semantic_similarity(
        jd_text,
        candidate_text
    )

    jd_required_skills = jd_profile.get("required_skills", [])
    candidate_semantic_profile = candidate_profile.get("semantic_profile", {})
    candidate_skills = candidate_semantic_profile.get(
        "skills",
        candidate_profile.get("skills", [])
    )

    skill_overlap_score, matched_skills, missing_skills = calculate_skill_overlap(
        jd_required_skills=jd_required_skills,
        candidate_skills=candidate_skills
    )

    related_skill_bonus = calculate_related_skill_bonus(
        jd_required_skills=jd_required_skills,
        candidate_skills=candidate_skills
    )

    skill_score_with_bonus = min(skill_overlap_score + related_skill_bonus, 100)

    experience_score = calculate_experience_match_score(
        jd_min_experience=jd_profile.get("minimum_experience", 0),
        candidate_experience=candidate_profile.get("experience_years", 0)
    )

    return {
        "semantic_similarity_score": semantic_similarity_score,
        "skill_overlap_score": skill_overlap_score,
        "related_skill_bonus": related_skill_bonus,
        "skill_score_with_bonus": round(skill_score_with_bonus, 2),
        "experience_score": experience_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "jd_comparison_text": jd_text,
        "candidate_comparison_text": candidate_text
    }