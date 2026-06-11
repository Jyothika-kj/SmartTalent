import json


def safe_json_loads(value):
    if not value:
        return {}

    if isinstance(value, dict):
        return value

    try:
        return json.loads(value)
    except Exception:
        return {}


def calculate_education_score(candidate_profile: dict, jd_profile: dict) -> float:
    education = candidate_profile.get("education")
    education_requirement = jd_profile.get("education_requirement")

    if not education_requirement:
        return 100.0

    if education:
        return 100.0

    return 40.0


def calculate_project_relevance_score(candidate_profile: dict, semantic_similarity_score: float) -> float:
    projects = candidate_profile.get("projects")

    if projects and len(str(projects).strip()) > 20:
        project_bonus = 15
    else:
        project_bonus = 0

    score = min(semantic_similarity_score + project_bonus, 100)

    return round(score, 2)


def calculate_resume_quality_score(candidate_profile: dict) -> float:
    score = 0

    if candidate_profile.get("name"):
        score += 15

    if candidate_profile.get("email"):
        score += 15

    if candidate_profile.get("phone"):
        score += 15

    if candidate_profile.get("skills"):
        score += 25

    if candidate_profile.get("education"):
        score += 15

    if candidate_profile.get("projects"):
        score += 15

    return min(score, 100)


def calculate_final_score(
    skill_score: float,
    experience_score: float,
    project_score: float,
    education_score: float,
    resume_quality_score: float
) -> float:
    final_score = (
        skill_score * 0.40
        + experience_score * 0.25
        + project_score * 0.20
        + education_score * 0.10
        + resume_quality_score * 0.05
    )

    return round(final_score, 2)