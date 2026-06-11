from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import (
    User,
    JobRole,
    ResumeBatch,
    UploadedFile,
    Candidate,
    CandidateSkill,
    RankingResult,
)
from app.dependencies import require_recruiter
from app.schemas import RecruiterDashboardResponse


router = APIRouter(
    prefix="/recruiter",
    tags=["Recruiter Dashboard"]
)


@router.get("/dashboard", response_model=RecruiterDashboardResponse)
def get_recruiter_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_recruiter)
):
    # -------------------------
    # Basic Stats
    # -------------------------

    total_job_roles = (
        db.query(JobRole)
        .filter(JobRole.recruiter_id == current_user.id)
        .count()
    )

    active_job_roles = (
        db.query(JobRole)
        .filter(
            JobRole.recruiter_id == current_user.id,
            JobRole.is_active == True
        )
        .count()
    )

    recruiter_job_ids = [
        job.id for job in db.query(JobRole.id)
        .filter(JobRole.recruiter_id == current_user.id)
        .all()
    ]

    if not recruiter_job_ids:
        return {
            "stats": {
                "total_job_roles": 0,
                "active_job_roles": 0,
                "total_resumes": 0,
                "parsed_resumes": 0,
                "failed_resumes": 0,
                "total_candidates": 0,
                "shortlisted_candidates": 0
            },
            "top_talent": [],
            "recent_batches": []
        }

    total_resumes = (
        db.query(UploadedFile)
        .join(ResumeBatch, UploadedFile.batch_id == ResumeBatch.id)
        .filter(ResumeBatch.job_role_id.in_(recruiter_job_ids))
        .count()
    )

    parsed_resumes = (
        db.query(UploadedFile)
        .join(ResumeBatch, UploadedFile.batch_id == ResumeBatch.id)
        .filter(
            ResumeBatch.job_role_id.in_(recruiter_job_ids),
            UploadedFile.parsing_status == "PARSED"
        )
        .count()
    )

    failed_resumes = (
        db.query(UploadedFile)
        .join(ResumeBatch, UploadedFile.batch_id == ResumeBatch.id)
        .filter(
            ResumeBatch.job_role_id.in_(recruiter_job_ids),
            UploadedFile.parsing_status == "FAILED"
        )
        .count()
    )

    total_candidates = (
        db.query(Candidate)
        .filter(Candidate.job_role_id.in_(recruiter_job_ids))
        .count()
    )

    shortlisted_candidates = (
        db.query(RankingResult)
        .filter(
            RankingResult.job_role_id.in_(recruiter_job_ids),
            RankingResult.status == "SHORTLISTED"
        )
        .count()
    )

    # -------------------------
    # Top Talent Preview
    # -------------------------

    top_rankings = (
        db.query(RankingResult, Candidate, JobRole)
        .join(Candidate, RankingResult.candidate_id == Candidate.id)
        .join(JobRole, RankingResult.job_role_id == JobRole.id)
        .filter(RankingResult.job_role_id.in_(recruiter_job_ids))
        .order_by(RankingResult.compatibility_score.desc())
        .limit(5)
        .all()
    )

    top_talent = []

    for ranking, candidate, job in top_rankings:
        skills = (
            db.query(CandidateSkill.skill_name)
            .filter(CandidateSkill.candidate_id == candidate.id)
            .limit(3)
            .all()
        )

        top_skills = ", ".join([skill.skill_name for skill in skills])

        top_talent.append({
            "candidate_id": candidate.id,
            "candidate_name": candidate.name or "Unknown Candidate",
            "job_role": job.title,
            "compatibility_score": ranking.compatibility_score,
            "top_skills": top_skills,
            "ai_justification": ranking.ai_justification
        })

    # -------------------------
    # Recent Resume Batches
    # -------------------------

    recent_batches_query = (
        db.query(ResumeBatch, JobRole)
        .join(JobRole, ResumeBatch.job_role_id == JobRole.id)
        .filter(ResumeBatch.job_role_id.in_(recruiter_job_ids))
        .order_by(ResumeBatch.created_at.desc())
        .limit(5)
        .all()
    )

    recent_batches = []

    for batch, job in recent_batches_query:
        recent_batches.append({
            "batch_id": batch.id,
            "batch_name": batch.batch_name,
            "job_role": job.title,
            "total_files": batch.total_files,
            "parsed_files": batch.parsed_files,
            "failed_files": batch.failed_files,
            "created_at": batch.created_at
        })

    return {
        "stats": {
            "total_job_roles": total_job_roles,
            "active_job_roles": active_job_roles,
            "total_resumes": total_resumes,
            "parsed_resumes": parsed_resumes,
            "failed_resumes": failed_resumes,
            "total_candidates": total_candidates,
            "shortlisted_candidates": shortlisted_candidates
        },
        "top_talent": top_talent,
        "recent_batches": recent_batches
    }