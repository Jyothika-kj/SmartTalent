from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, JobRole, Candidate, CandidateSkill
from app.dependencies import require_recruiter
from pydantic import BaseModel
from app.services.skill_mapper_service import extract_mapped_skills, build_semantic_profile
from app.models import RankingResult
from app.services.embedding_service import compare_jd_with_candidate, safe_json_loads


class SkillMapperTestRequest(BaseModel):
    text: str


router = APIRouter(
    prefix="/candidates",
    tags=["Candidates"]
)


@router.get("/job/{job_id}")
def get_candidates_by_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_recruiter)
):
    job = (
        db.query(JobRole)
        .filter(
            JobRole.id == job_id,
            JobRole.recruiter_id == current_user.id
        )
        .first()
    )

    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job role not found"
        )

    candidates = (
        db.query(Candidate)
        .filter(Candidate.job_role_id == job_id)
        .order_by(Candidate.created_at.desc())
        .all()
    )

    result = []

    for candidate in candidates:
        skills = (
            db.query(CandidateSkill)
            .filter(CandidateSkill.candidate_id == candidate.id)
            .all()
        )

        result.append({
            "candidate": candidate,
            "skills": skills
        })

    return result


@router.get("/{candidate_id}")
def get_candidate_details(
    candidate_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_recruiter)
):
    candidate = (
        db.query(Candidate)
        .join(JobRole, Candidate.job_role_id == JobRole.id)
        .filter(
            Candidate.id == candidate_id,
            JobRole.recruiter_id == current_user.id
        )
        .first()
    )

    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )

    skills = (
        db.query(CandidateSkill)
        .filter(CandidateSkill.candidate_id == candidate.id)
        .all()
    )

    return {
        "candidate": candidate,
        "skills": skills
    }


@router.post("/test-skill-mapper")
def test_skill_mapper(
    request: SkillMapperTestRequest,
    current_user: User = Depends(require_recruiter)
):
    skills = extract_mapped_skills(request.text)

    return {
        "input_text": request.text,
        "mapped_skills": skills
    }


@router.get("/{candidate_id}/similarity/{job_id}")
def test_candidate_similarity(
    candidate_id: int,
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_recruiter)
):
    job = (
        db.query(JobRole)
        .filter(
            JobRole.id == job_id,
            JobRole.recruiter_id == current_user.id
        )
        .first()
    )

    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job role not found"
        )

    candidate = (
        db.query(Candidate)
        .filter(
            Candidate.id == candidate_id,
            Candidate.job_role_id == job_id
        )
        .first()
    )

    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found for this job role"
        )

    if not job.jd_profile_json:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="JD profile not found. Please parse JD first."
        )

    if not candidate.parsed_profile_json:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Candidate parsed profile not found."
        )

    comparison = compare_jd_with_candidate(
        jd_profile=job.jd_profile_json,
        candidate_profile=candidate.parsed_profile_json
    )

    return {
        "job_id": job.id,
        "job_title": job.title,
        "candidate_id": candidate.id,
        "candidate_name": candidate.name,
        "comparison": comparison
    }