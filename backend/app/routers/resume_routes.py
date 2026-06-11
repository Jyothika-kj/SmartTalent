import os
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, JobRole, ResumeBatch, UploadedFile, Candidate, CandidateSkill
from app.dependencies import require_recruiter
from app.utils.file_validator import validate_resume_file, validate_file_size
from app.services.resume_parser_service import parse_resume_file


router = APIRouter(
    prefix="/resumes",
    tags=["Resume Upload"]
)

UPLOAD_DIR = "app/uploads/resumes"


def ensure_upload_dir():
    os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload/{job_id}")
async def upload_resumes(
    job_id: int,
    file: UploadFile = File(...),
    batch_name: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_recruiter)
):
    job = (
        db.query(JobRole)
        .filter(
            JobRole.id == job_id,
            JobRole.recruiter_id == current_user.id,
            JobRole.is_active == True
        )
        .first()
    )

    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active job role not found"
        )

    ensure_upload_dir()

    if not batch_name:
        batch_name = f"{job.title} Resume Batch"

    new_batch = ResumeBatch(
        job_role_id=job.id,
        batch_name=batch_name,
        total_files=1,
        parsed_files=0,
        failed_files=0
    )

    db.add(new_batch)
    db.commit()
    db.refresh(new_batch)

    try:
        extension = validate_resume_file(file)

        content = await file.read()
        file_size = len(content)

        validate_file_size(file_size)

        unique_filename = f"{uuid.uuid4().hex}{extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)

        with open(file_path, "wb") as buffer:
            buffer.write(content)

        file_record = UploadedFile(
            batch_id=new_batch.id,
            original_filename=file.filename,
            saved_filename=unique_filename,
            file_path=file_path,
            file_type=extension.replace(".", "").upper(),
            parsing_status="PENDING",
            error_message=None
        )

        db.add(file_record)
        db.commit()
        db.refresh(file_record)

        return {
            "message": "1 file uploaded successfully.",
            "batch": new_batch,
            "uploaded_files": [file_record]
        }

    except HTTPException as e:
        new_batch.failed_files = 1

        failed_file_record = UploadedFile(
            batch_id=new_batch.id,
            original_filename=file.filename,
            saved_filename="",
            file_path="",
            file_type="UNKNOWN",
            parsing_status="FAILED",
            error_message=e.detail
        )

        db.add(failed_file_record)
        db.commit()
        db.refresh(failed_file_record)

        return {
            "message": "File upload failed.",
            "batch": new_batch,
            "uploaded_files": [failed_file_record]
        }
    

@router.get("/job/{job_id}")
def get_resumes_by_job(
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

    batches = (
        db.query(ResumeBatch)
        .filter(ResumeBatch.job_role_id == job_id)
        .order_by(ResumeBatch.created_at.desc())
        .all()
    )

    result = []

    for batch in batches:
        files = (
            db.query(UploadedFile)
            .filter(UploadedFile.batch_id == batch.id)
            .order_by(UploadedFile.uploaded_at.desc())
            .all()
        )

        result.append({
            "batch": batch,
            "files": files
        })

    return result


@router.get("/batch/{batch_id}")
def get_batch_status(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_recruiter)
):
    batch = (
        db.query(ResumeBatch)
        .join(JobRole, ResumeBatch.job_role_id == JobRole.id)
        .filter(
            ResumeBatch.id == batch_id,
            JobRole.recruiter_id == current_user.id
        )
        .first()
    )

    if not batch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume batch not found"
        )

    files = (
        db.query(UploadedFile)
        .filter(UploadedFile.batch_id == batch.id)
        .order_by(UploadedFile.uploaded_at.desc())
        .all()
    )

    return {
        "batch": batch,
        "files": files
    }


@router.post("/parse-batch/{batch_id}")
def parse_resume_batch(
    batch_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_recruiter)
):
    batch = (
        db.query(ResumeBatch)
        .join(JobRole, ResumeBatch.job_role_id == JobRole.id)
        .filter(
            ResumeBatch.id == batch_id,
            JobRole.recruiter_id == current_user.id
        )
        .first()
    )

    if not batch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume batch not found"
        )

    files = (
        db.query(UploadedFile)
        .filter(
            UploadedFile.batch_id == batch.id,
            UploadedFile.parsing_status == "PENDING"
        )
        .all()
    )

    if not files:
        return {
            "message": "No pending files found for parsing",
            "parsed_count": 0,
            "failed_count": 0
        }

    parsed_count = 0
    failed_count = 0
    results = []

    for file_record in files:
        try:
            parsed_data = parse_resume_file(
                file_path=file_record.file_path,
                file_type=file_record.file_type
            )

            profile = parsed_data["profile"]

            candidate = Candidate(
                job_role_id=batch.job_role_id,
                batch_id=batch.id,
                uploaded_file_id=file_record.id,
                name=profile.get("name"),
                email=profile.get("email"),
                phone=profile.get("phone"),
                education=profile.get("education"),
                experience_years=profile.get("experience_years", 0),
                current_role=None,
                domain=profile.get("domain"),
                raw_resume_text=parsed_data["raw_text"],
                parsed_profile_json=parsed_data["profile_json"]
            )

            db.add(candidate)
            db.commit()
            db.refresh(candidate)

            for skill in profile.get("skills", []):
                candidate_skill = CandidateSkill(
                    candidate_id=candidate.id,
                    skill_name=skill.get("skill_name"),
                    skill_category=skill.get("skill_category"),
                    confidence_score=skill.get("confidence_score", 0.0)
                )

                db.add(candidate_skill)

            file_record.parsing_status = "PARSED"
            file_record.error_message = None

            parsed_count += 1

            db.commit()

            results.append({
                "file_id": file_record.id,
                "filename": file_record.original_filename,
                "status": "PARSED",
                "candidate_id": candidate.id,
                "candidate_name": candidate.name
            })

        except Exception as e:
            file_record.parsing_status = "FAILED"
            file_record.error_message = str(e)

            failed_count += 1

            db.commit()

            results.append({
                "file_id": file_record.id,
                "filename": file_record.original_filename,
                "status": "FAILED",
                "error": str(e)
            })

    batch.parsed_files = (
        db.query(UploadedFile)
        .filter(
            UploadedFile.batch_id == batch.id,
            UploadedFile.parsing_status == "PARSED"
        )
        .count()
    )

    batch.failed_files = (
        db.query(UploadedFile)
        .filter(
            UploadedFile.batch_id == batch.id,
            UploadedFile.parsing_status == "FAILED"
        )
        .count()
    )

    db.commit()
    db.refresh(batch)

    return {
        "message": "Resume batch parsing completed",
        "batch_id": batch.id,
        "parsed_count": parsed_count,
        "failed_count": failed_count,
        "batch": batch,
        "results": results
    }