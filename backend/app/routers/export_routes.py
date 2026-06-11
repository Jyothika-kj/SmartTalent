from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, JobRole, Candidate, RankingResult, CandidateSkill
from app.dependencies import require_recruiter
from app.services.csv_export_service import export_ranking_results_to_csv


router = APIRouter(
    prefix="/export",
    tags=["Export"]
)


def get_ranked_candidates_for_export(
    job_id: int,
    db: Session,
    current_user: User,
    only_shortlisted: bool = False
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

    if only_shortlisted:
        query = query.filter(RankingResult.status == "SHORTLISTED")

    results = query.order_by(RankingResult.compatibility_score.desc()).all()

    if not results:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No ranking results found for export"
        )

    export_items = []

    for ranking, candidate in results:
        skills = (
            db.query(CandidateSkill)
            .filter(CandidateSkill.candidate_id == candidate.id)
            .limit(8)
            .all()
        )

        export_items.append({
            "ranking": ranking,
            "candidate": candidate,
            "skills": [skill.skill_name for skill in skills]
        })

    return job, export_items


@router.get("/ranking/{job_id}")
def export_all_ranking_results(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_recruiter)
):
    job, export_items = get_ranked_candidates_for_export(
        job_id=job_id,
        db=db,
        current_user=current_user,
        only_shortlisted=False
    )

    file_path, filename = export_ranking_results_to_csv(
        job=job,
        ranked_candidates=export_items,
        export_type="all_ranking"
    )

    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="text/csv"
    )


@router.get("/shortlisted/{job_id}")
def export_shortlisted_candidates(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_recruiter)
):
    job, export_items = get_ranked_candidates_for_export(
        job_id=job_id,
        db=db,
        current_user=current_user,
        only_shortlisted=True
    )

    file_path, filename = export_ranking_results_to_csv(
        job=job,
        ranked_candidates=export_items,
        export_type="shortlisted"
    )

    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="text/csv"
    )