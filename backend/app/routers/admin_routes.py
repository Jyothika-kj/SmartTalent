from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    User,
    JobRole,
    ResumeBatch,
    UploadedFile,
    Candidate,
    RankingResult,
    CandidateSkill,
)
from app.dependencies import require_admin


router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)


@router.get("/dashboard")
def get_admin_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    total_recruiters = (
        db.query(User)
        .filter(User.role == "RECRUITER")
        .count()
    )

    total_job_roles = db.query(JobRole).count()

    active_job_roles = (
        db.query(JobRole)
        .filter(JobRole.is_active == True)
        .count()
    )

    total_resume_batches = db.query(ResumeBatch).count()
    total_uploaded_resumes = db.query(UploadedFile).count()

    parsed_resumes = (
        db.query(UploadedFile)
        .filter(UploadedFile.parsing_status == "PARSED")
        .count()
    )

    failed_resumes = (
        db.query(UploadedFile)
        .filter(UploadedFile.parsing_status == "FAILED")
        .count()
    )

    total_candidates = db.query(Candidate).count()
    total_ranked_candidates = db.query(RankingResult).count()

    shortlisted_candidates = (
        db.query(RankingResult)
        .filter(RankingResult.status == "SHORTLISTED")
        .count()
    )

    hold_candidates = (
        db.query(RankingResult)
        .filter(RankingResult.status == "HOLD")
        .count()
    )

    rejected_candidates = (
        db.query(RankingResult)
        .filter(RankingResult.status == "REJECTED")
        .count()
    )

    recent_jobs_query = (
        db.query(JobRole, User)
        .join(User, JobRole.recruiter_id == User.id)
        .order_by(JobRole.created_at.desc())
        .limit(5)
        .all()
    )

    recent_job_roles = []

    for job, recruiter in recent_jobs_query:
        recent_job_roles.append({
            "job_id": job.id,
            "title": job.title,
            "department": job.department,
            "recruiter_name": recruiter.name,
            "recruiter_email": recruiter.email,
            "is_active": job.is_active,
            "created_at": job.created_at
        })

    recent_batches_query = (
        db.query(ResumeBatch, JobRole)
        .join(JobRole, ResumeBatch.job_role_id == JobRole.id)
        .order_by(ResumeBatch.created_at.desc())
        .limit(5)
        .all()
    )

    recent_batches = []

    for batch, job in recent_batches_query:
        recent_batches.append({
            "batch_id": batch.id,
            "batch_name": batch.batch_name,
            "job_title": job.title,
            "total_files": batch.total_files,
            "parsed_files": batch.parsed_files,
            "failed_files": batch.failed_files,
            "created_at": batch.created_at
        })

    recent_rankings_query = (
        db.query(RankingResult, Candidate, JobRole)
        .join(Candidate, RankingResult.candidate_id == Candidate.id)
        .join(JobRole, RankingResult.job_role_id == JobRole.id)
        .order_by(RankingResult.created_at.desc())
        .limit(5)
        .all()
    )

    recent_rankings = []

    for ranking, candidate, job in recent_rankings_query:
        recent_rankings.append({
            "ranking_id": ranking.id,
            "candidate_name": candidate.name,
            "job_title": job.title,
            "compatibility_score": ranking.compatibility_score,
            "status": ranking.status,
            "created_at": ranking.created_at
        })

    return {
        "stats": {
            "total_recruiters": total_recruiters,
            "total_job_roles": total_job_roles,
            "active_job_roles": active_job_roles,
            "total_resume_batches": total_resume_batches,
            "total_uploaded_resumes": total_uploaded_resumes,
            "parsed_resumes": parsed_resumes,
            "failed_resumes": failed_resumes,
            "total_candidates": total_candidates,
            "total_ranked_candidates": total_ranked_candidates,
            "shortlisted_candidates": shortlisted_candidates,
            "hold_candidates": hold_candidates,
            "rejected_candidates": rejected_candidates
        },
        "recent_job_roles": recent_job_roles,
        "recent_batches": recent_batches,
        "recent_rankings": recent_rankings
    }


@router.get("/recruiters")
def get_all_recruiters(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    recruiters = (
        db.query(User)
        .filter(User.role == "RECRUITER")
        .order_by(User.created_at.desc())
        .all()
    )

    result = []

    for recruiter in recruiters:
        job_count = (
            db.query(JobRole)
            .filter(JobRole.recruiter_id == recruiter.id)
            .count()
        )

        result.append({
            "id": recruiter.id,
            "name": recruiter.name,
            "email": recruiter.email,
            "role": recruiter.role,
            "is_active": recruiter.is_active,
            "job_count": job_count,
            "created_at": recruiter.created_at
        })

    return {
        "total_recruiters": len(result),
        "recruiters": result
    }


@router.get("/jobs")
def get_all_job_roles(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    jobs = (
        db.query(JobRole, User)
        .join(User, JobRole.recruiter_id == User.id)
        .order_by(JobRole.created_at.desc())
        .all()
    )

    result = []

    for job, recruiter in jobs:
        candidate_count = (
            db.query(Candidate)
            .filter(Candidate.job_role_id == job.id)
            .count()
        )

        resume_count = (
            db.query(UploadedFile)
            .join(ResumeBatch, UploadedFile.batch_id == ResumeBatch.id)
            .filter(ResumeBatch.job_role_id == job.id)
            .count()
        )

        result.append({
            "id": job.id,
            "title": job.title,
            "department": job.department,
            "min_experience": job.min_experience,
            "required_skills": job.required_skills,
            "is_active": job.is_active,
            "recruiter_name": recruiter.name,
            "recruiter_email": recruiter.email,
            "candidate_count": candidate_count,
            "resume_count": resume_count,
            "created_at": job.created_at
        })

    return {
        "total_jobs": len(result),
        "jobs": result
    }


@router.get("/candidates")
def get_all_candidates(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    candidates_query = (
        db.query(Candidate, JobRole)
        .join(JobRole, Candidate.job_role_id == JobRole.id)
        .order_by(Candidate.created_at.desc())
        .all()
    )

    result = []

    for candidate, job in candidates_query:
        skills = (
            db.query(CandidateSkill)
            .filter(CandidateSkill.candidate_id == candidate.id)
            .limit(5)
            .all()
        )

        ranking = (
            db.query(RankingResult)
            .filter(RankingResult.candidate_id == candidate.id)
            .first()
        )

        result.append({
            "candidate_id": candidate.id,
            "name": candidate.name,
            "email": candidate.email,
            "phone": candidate.phone,
            "experience_years": candidate.experience_years,
            "domain": candidate.domain,
            "job_title": job.title,
            "top_skills": [skill.skill_name for skill in skills],
            "compatibility_score": ranking.compatibility_score if ranking else None,
            "status": ranking.status if ranking else "NOT_RANKED",
            "created_at": candidate.created_at
        })

    return {
        "total_candidates": len(result),
        "candidates": result
    }


@router.get("/resume-uploads")
def get_resume_uploads(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    batches_query = (
        db.query(ResumeBatch, JobRole, User)
        .join(JobRole, ResumeBatch.job_role_id == JobRole.id)
        .join(User, JobRole.recruiter_id == User.id)
        .order_by(ResumeBatch.created_at.desc())
        .all()
    )

    result = []

    for batch, job, recruiter in batches_query:
        result.append({
            "batch_id": batch.id,
            "batch_name": batch.batch_name,
            "job_title": job.title,
            "recruiter_name": recruiter.name,
            "recruiter_email": recruiter.email,
            "total_files": batch.total_files,
            "parsed_files": batch.parsed_files,
            "failed_files": batch.failed_files,
            "created_at": batch.created_at
        })

    return {
        "total_batches": len(result),
        "batches": result
    }


@router.get("/rankings")
def get_all_rankings(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    rankings_query = (
        db.query(RankingResult, Candidate, JobRole)
        .join(Candidate, RankingResult.candidate_id == Candidate.id)
        .join(JobRole, RankingResult.job_role_id == JobRole.id)
        .order_by(RankingResult.compatibility_score.desc())
        .all()
    )

    result = []

    for ranking, candidate, job in rankings_query:
        result.append({
            "ranking_id": ranking.id,
            "candidate_name": candidate.name,
            "candidate_email": candidate.email,
            "job_title": job.title,
            "compatibility_score": ranking.compatibility_score,
            "skill_score": ranking.skill_score,
            "experience_score": ranking.experience_score,
            "project_score": ranking.project_score,
            "education_score": ranking.education_score,
            "resume_quality_score": ranking.resume_quality_score,
            "status": ranking.status,
            "ai_justification": ranking.ai_justification,
            "created_at": ranking.created_at
        })

    return {
        "total_rankings": len(result),
        "rankings": result
    }


@router.put("/recruiters/{recruiter_id}/toggle-status")
def toggle_recruiter_status(
    recruiter_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    recruiter = (
        db.query(User)
        .filter(
            User.id == recruiter_id,
            User.role == "RECRUITER"
        )
        .first()
    )

    if not recruiter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recruiter not found"
        )

    recruiter.is_active = not recruiter.is_active

    db.commit()
    db.refresh(recruiter)

    return {
        "message": "Recruiter status updated successfully",
        "recruiter_id": recruiter.id,
        "name": recruiter.name,
        "email": recruiter.email,
        "is_active": recruiter.is_active
    }