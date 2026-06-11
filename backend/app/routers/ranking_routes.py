import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, JobRole, Candidate, RankingResult, CandidateSkill
from app.dependencies import require_recruiter
from app.services.ranking_engine_service import run_candidate_ranking
from app.schemas import RankingStatusUpdate
from app.services.ai_summary_service import generate_candidate_fit_summary
from typing import Optional


router = APIRouter(
    prefix="/ranking",
    tags=["Candidate Ranking"]
)


@router.post("/run/{job_id}")
def run_ranking_for_job(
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

    if not job.jd_profile_json:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="JD profile not found. Please parse JD first."
        )

    candidates = (
        db.query(Candidate)
        .filter(Candidate.job_role_id == job.id)
        .all()
    )

    if not candidates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No candidates found for this job role"
        )

    ranked_count = 0

    for candidate in candidates:
        if not candidate.parsed_profile_json:
            continue

        ranking_data = run_candidate_ranking(
            job=job,
            candidate=candidate
        )

        existing_result = (
            db.query(RankingResult)
            .filter(
                RankingResult.job_role_id == job.id,
                RankingResult.candidate_id == candidate.id
            )
            .first()
        )

        if existing_result:
            existing_result.compatibility_score = ranking_data["compatibility_score"]
            existing_result.skill_score = ranking_data["skill_score"]
            existing_result.experience_score = ranking_data["experience_score"]
            existing_result.project_score = ranking_data["project_score"]
            existing_result.education_score = ranking_data["education_score"]
            existing_result.resume_quality_score = ranking_data["resume_quality_score"]
            existing_result.matched_skills = ranking_data["matched_skills"]
            existing_result.missing_skills = ranking_data["missing_skills"]
            existing_result.ai_justification = ranking_data["ai_justification"]
        else:
            new_result = RankingResult(
                job_role_id=job.id,
                candidate_id=candidate.id,
                compatibility_score=ranking_data["compatibility_score"],
                skill_score=ranking_data["skill_score"],
                experience_score=ranking_data["experience_score"],
                project_score=ranking_data["project_score"],
                education_score=ranking_data["education_score"],
                resume_quality_score=ranking_data["resume_quality_score"],
                matched_skills=ranking_data["matched_skills"],
                missing_skills=ranking_data["missing_skills"],
                ai_justification=ranking_data["ai_justification"],
                status="NEW"
            )

            db.add(new_result)

        ranked_count += 1

    db.commit()

    return {
        "message": "Candidate ranking completed successfully",
        "job_id": job.id,
        "total_candidates": len(candidates),
        "ranked_candidates": ranked_count
    }


@router.get("/{job_id}")
def get_ranking_results(
    job_id: int,
    status_filter: Optional[str] = None,
    min_score: Optional[float] = None,
    skill: Optional[str] = None,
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

    query = (
        db.query(RankingResult, Candidate)
        .join(Candidate, RankingResult.candidate_id == Candidate.id)
        .filter(RankingResult.job_role_id == job.id)
    )

    if status_filter:
        query = query.filter(RankingResult.status == status_filter.upper())

    if min_score is not None:
        query = query.filter(RankingResult.compatibility_score >= min_score)

    results = query.order_by(RankingResult.compatibility_score.desc()).all()

    ranked_candidates = []

    for ranking, candidate in results:
        skills = (
            db.query(CandidateSkill)
            .filter(CandidateSkill.candidate_id == candidate.id)
            .limit(8)
            .all()
        )

        skill_names = [skill_item.skill_name for skill_item in skills]

        if skill:
            skill_lower = skill.lower()
            if not any(skill_lower in skill_name.lower() for skill_name in skill_names):
                continue

        ranked_candidates.append({
            "ranking_id": ranking.id,
            "candidate_id": candidate.id,
            "candidate_name": candidate.name,
            "candidate_email": candidate.email,
            "candidate_phone": candidate.phone,
            "experience_years": candidate.experience_years,
            "domain": candidate.domain,
            "top_skills": skill_names,
            "compatibility_score": ranking.compatibility_score,
            "skill_score": ranking.skill_score,
            "experience_score": ranking.experience_score,
            "project_score": ranking.project_score,
            "education_score": ranking.education_score,
            "resume_quality_score": ranking.resume_quality_score,
            "matched_skills": json.loads(ranking.matched_skills) if ranking.matched_skills else [],
            "missing_skills": json.loads(ranking.missing_skills) if ranking.missing_skills else [],
            "ai_justification": ranking.ai_justification,
            "status": ranking.status,
            "created_at": ranking.created_at
        })

    return {
        "job_id": job.id,
        "job_title": job.title,
        "filters": {
            "status_filter": status_filter,
            "min_score": min_score,
            "skill": skill
        },
        "total_results": len(ranked_candidates),
        "ranked_candidates": ranked_candidates
    }


@router.put("/status/{ranking_id}")
def update_ranking_status(
    ranking_id: int,
    status_data: RankingStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_recruiter)
):
    allowed_statuses = ["NEW", "SHORTLISTED", "HOLD", "REJECTED"]

    new_status = status_data.status.upper()

    if new_status not in allowed_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Allowed statuses: {allowed_statuses}"
        )

    ranking = (
        db.query(RankingResult)
        .join(JobRole, RankingResult.job_role_id == JobRole.id)
        .filter(
            RankingResult.id == ranking_id,
            JobRole.recruiter_id == current_user.id
        )
        .first()
    )

    if not ranking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ranking result not found"
        )

    ranking.status = new_status

    db.commit()
    db.refresh(ranking)

    return {
        "message": "Candidate status updated successfully",
        "ranking_id": ranking.id,
        "status": ranking.status
    }

@router.get("/test-ai-summary/demo")
def test_ai_summary(
    current_user: User = Depends(require_recruiter)
):
    summary = generate_candidate_fit_summary(
        candidate_name="Anu Thomas",
        job_title="Python Full Stack Developer",
        compatibility_score=88.75,
        matched_skills=["Python", "FastAPI", "React", "PostgreSQL", "REST API"],
        missing_skills=["Docker", "AWS"],
        experience_score=100,
        skill_score=85,
        project_score=82,
        education_score=100
    )

    return {
        "summary": summary
    }



@router.get("/shortlisted/{job_id}")
def get_shortlisted_candidates(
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

    results = (
        db.query(RankingResult, Candidate)
        .join(Candidate, RankingResult.candidate_id == Candidate.id)
        .filter(
            RankingResult.job_role_id == job.id,
            RankingResult.status == "SHORTLISTED"
        )
        .order_by(RankingResult.compatibility_score.desc())
        .all()
    )

    shortlisted_candidates = []

    for ranking, candidate in results:
        skills = (
            db.query(CandidateSkill)
            .filter(CandidateSkill.candidate_id == candidate.id)
            .limit(8)
            .all()
        )

        shortlisted_candidates.append({
            "ranking_id": ranking.id,
            "candidate_id": candidate.id,
            "candidate_name": candidate.name,
            "candidate_email": candidate.email,
            "candidate_phone": candidate.phone,
            "experience_years": candidate.experience_years,
            "domain": candidate.domain,
            "top_skills": [skill.skill_name for skill in skills],
            "compatibility_score": ranking.compatibility_score,
            "matched_skills": json.loads(ranking.matched_skills) if ranking.matched_skills else [],
            "missing_skills": json.loads(ranking.missing_skills) if ranking.missing_skills else [],
            "ai_justification": ranking.ai_justification,
            "status": ranking.status,
            "created_at": ranking.created_at
        })

    return {
        "job_id": job.id,
        "job_title": job.title,
        "total_shortlisted": len(shortlisted_candidates),
        "shortlisted_candidates": shortlisted_candidates
    }