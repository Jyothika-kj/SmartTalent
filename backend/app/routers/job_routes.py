from typing import List
import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import JobRole, User
from app.schemas import JobRoleCreate, JobRoleUpdate, JobRoleResponse
from app.dependencies import require_recruiter
from app.services.jd_parser_service import build_jd_profile, build_jd_profile_json

router = APIRouter(
    prefix="/jobs",
    tags=["Job Roles"]
)


@router.post("/", response_model=JobRoleResponse, status_code=status.HTTP_201_CREATED)
def create_job_role(
    job_data: JobRoleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_recruiter)
):
    jd_profile_json = build_jd_profile_json(
        job_title=job_data.title,
        department=job_data.department,
        required_skills_text=job_data.required_skills,
        job_description=job_data.job_description,
        min_experience=job_data.min_experience
    )

    new_job = JobRole(
        recruiter_id=current_user.id,
        title=job_data.title,
        department=job_data.department,
        min_experience=job_data.min_experience,
        required_skills=job_data.required_skills,
        job_description=job_data.job_description,
        jd_profile_json=jd_profile_json,
        is_active=True
    )

    db.add(new_job)
    db.commit()
    db.refresh(new_job)

    return new_job

@router.get("/", response_model=List[JobRoleResponse])
def get_my_job_roles(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_recruiter)
):
    jobs = (
        db.query(JobRole)
        .filter(JobRole.recruiter_id == current_user.id)
        .order_by(JobRole.created_at.desc())
        .all()
    )

    return jobs


@router.get("/{job_id}", response_model=JobRoleResponse)
def get_single_job_role(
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

    return job


@router.put("/{job_id}", response_model=JobRoleResponse)
def update_job_role(
    job_id: int,
    job_data: JobRoleUpdate,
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

    update_data = job_data.dict(exclude_unset=True)

    for key, value in update_data.items():
        setattr(job, key, value)

    job.jd_profile_json = build_jd_profile_json(
        job_title=job.title,
        department=job.department,
        required_skills_text=job.required_skills,
        job_description=job.job_description,
        min_experience=job.min_experience
    )

    db.commit()
    db.refresh(job)

    return job


@router.delete("/{job_id}")
def delete_job_role(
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

    # Soft delete: we are not removing from database.
    # We only mark the job as inactive.
    job.is_active = False

    db.commit()
    db.refresh(job)

    return {
        "message": "Job role deactivated successfully",
        "job_id": job.id,
        "is_active": job.is_active
    }

@router.post("/{job_id}/parse-jd")
def parse_job_description(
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

    jd_profile = build_jd_profile(
        job_title=job.title,
        department=job.department,
        required_skills_text=job.required_skills,
        job_description=job.job_description,
        min_experience=job.min_experience
    )

    job.jd_profile_json = json.dumps(jd_profile)

    db.commit()
    db.refresh(job)

    return {
        "message": "Job description parsed successfully",
        "job_id": job.id,
        "jd_profile": jd_profile
    }


@router.get("/{job_id}/jd-profile")
def get_jd_profile(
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
        jd_profile = build_jd_profile(
            job_title=job.title,
            department=job.department,
            required_skills_text=job.required_skills,
            job_description=job.job_description,
            min_experience=job.min_experience
        )

        job.jd_profile_json = json.dumps(jd_profile)

        db.commit()
        db.refresh(job)

        return {
            "job_id": job.id,
            "job_title": job.title,
            "jd_profile": jd_profile
        }

    try:
        jd_profile = json.loads(job.jd_profile_json)
    except Exception:
        jd_profile = {}

    return {
        "job_id": job.id,
        "job_title": job.title,
        "jd_profile": jd_profile
    }