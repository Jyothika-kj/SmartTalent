from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# -------------------------
# Auth / User Schemas
# -------------------------

class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    name: str
    email: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# -------------------------
# Job Role Schemas
# Later used in Phase 4
# -------------------------

class JobRoleCreate(BaseModel):
    title: str
    department: Optional[str] = None
    min_experience: Optional[float] = 0
    required_skills: Optional[str] = None
    job_description: Optional[str] = None


class JobRoleResponse(BaseModel):
    id: int
    recruiter_id: int
    title: str
    department: Optional[str]
    min_experience: float
    required_skills: Optional[str]
    job_description: Optional[str]
    jd_profile_json: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class JobRoleUpdate(BaseModel):
    title: Optional[str] = None
    department: Optional[str] = None
    min_experience: Optional[float] = None
    required_skills: Optional[str] = None
    job_description: Optional[str] = None
    is_active: Optional[bool] = None


    class Config:
        from_attributes = True



class DashboardStats(BaseModel):
    total_job_roles: int
    active_job_roles: int
    total_resumes: int
    parsed_resumes: int
    failed_resumes: int
    total_candidates: int
    shortlisted_candidates: int


class TopTalentItem(BaseModel):
    candidate_id: int
    candidate_name: str
    job_role: str
    compatibility_score: float
    top_skills: Optional[str] = None
    ai_justification: Optional[str] = None


class RecentBatchItem(BaseModel):
    batch_id: int
    batch_name: str
    job_role: str
    total_files: int
    parsed_files: int
    failed_files: int
    created_at: datetime


class RecruiterDashboardResponse(BaseModel):
    stats: DashboardStats
    top_talent: List[TopTalentItem]
    recent_batches: List[RecentBatchItem]



class UploadedFileResponse(BaseModel):
    id: int
    batch_id: int
    original_filename: str
    saved_filename: str
    file_path: str
    file_type: str
    parsing_status: str
    error_message: Optional[str]
    uploaded_at: datetime

    class Config:
        from_attributes = True


class ResumeBatchResponse(BaseModel):
    id: int
    job_role_id: int
    batch_name: str
    total_files: int
    parsed_files: int
    failed_files: int
    created_at: datetime

    class Config:
        from_attributes = True


class ResumeUploadResponse(BaseModel):
    message: str
    batch: ResumeBatchResponse
    uploaded_files: List[UploadedFileResponse]



class CandidateSkillResponse(BaseModel):
    id: int
    candidate_id: int
    skill_name: str
    skill_category: Optional[str]
    confidence_score: float

    class Config:
        from_attributes = True


class CandidateResponse(BaseModel):
    id: int
    job_role_id: int
    batch_id: int
    uploaded_file_id: Optional[int]
    name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    education: Optional[str]
    experience_years: float
    current_role: Optional[str]
    domain: Optional[str]
    raw_resume_text: Optional[str]
    parsed_profile_json: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class JDProfileResponse(BaseModel):
    job_id: int
    job_title: str
    jd_profile: dict


class JDParseResponse(BaseModel):
    message: str
    job_id: int
    jd_profile: dict


class RankingRunResponse(BaseModel):
    message: str
    job_id: int
    total_candidates: int
    ranked_candidates: int


class RankingStatusUpdate(BaseModel):
    status: str


class RankingResultResponse(BaseModel):
    id: int
    job_role_id: int
    candidate_id: int
    compatibility_score: float
    skill_score: float
    experience_score: float
    project_score: float
    education_score: float
    resume_quality_score: float
    matched_skills: Optional[str]
    missing_skills: Optional[str]
    ai_justification: Optional[str]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True



class AdminDashboardStats(BaseModel):
    total_recruiters: int
    total_job_roles: int
    active_job_roles: int
    total_resume_batches: int
    total_uploaded_resumes: int
    parsed_resumes: int
    failed_resumes: int
    total_candidates: int
    total_ranked_candidates: int
    shortlisted_candidates: int
    hold_candidates: int
    rejected_candidates: int


class AdminDashboardResponse(BaseModel):
    stats: AdminDashboardStats
    recent_job_roles: list
    recent_batches: list
    recent_rankings: list