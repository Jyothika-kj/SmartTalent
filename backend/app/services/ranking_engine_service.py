import json
from typing import Dict

from app.services.embedding_service import compare_jd_with_candidate
from app.utils.score_calculator import (
    safe_json_loads,
    calculate_education_score,
    calculate_project_relevance_score,
    calculate_resume_quality_score,
    calculate_final_score,
)
from app.services.ai_summary_service import generate_candidate_fit_summary


def run_candidate_ranking(job, candidate) -> Dict:
    jd_profile = safe_json_loads(job.jd_profile_json)
    candidate_profile = safe_json_loads(candidate.parsed_profile_json)

    comparison = compare_jd_with_candidate(
        jd_profile=jd_profile,
        candidate_profile=candidate_profile
    )

    skill_score = comparison.get("skill_score_with_bonus", 0)
    experience_score = comparison.get("experience_score", 0)
    semantic_similarity_score = comparison.get("semantic_similarity_score", 0)

    project_score = calculate_project_relevance_score(
        candidate_profile=candidate_profile,
        semantic_similarity_score=semantic_similarity_score
    )

    education_score = calculate_education_score(
        candidate_profile=candidate_profile,
        jd_profile=jd_profile
    )

    resume_quality_score = calculate_resume_quality_score(
        candidate_profile=candidate_profile
    )

    compatibility_score = calculate_final_score(
        skill_score=skill_score,
        experience_score=experience_score,
        project_score=project_score,
        education_score=education_score,
        resume_quality_score=resume_quality_score
    )

    matched_skills = comparison.get("matched_skills", [])
    missing_skills = comparison.get("missing_skills", [])

    ai_justification = generate_candidate_fit_summary(
        candidate_name=candidate.name,
        job_title=job.title,
        compatibility_score=compatibility_score,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        experience_score=experience_score,
        skill_score=skill_score,
        project_score=project_score,
        education_score=education_score
    )

    return {
        "compatibility_score": compatibility_score,
        "skill_score": round(skill_score, 2),
        "experience_score": round(experience_score, 2),
        "project_score": round(project_score, 2),
        "education_score": round(education_score, 2),
        "resume_quality_score": round(resume_quality_score, 2),
        "matched_skills": json.dumps(matched_skills),
        "missing_skills": json.dumps(missing_skills),
        "ai_justification": ai_justification,
        "comparison": comparison
    }