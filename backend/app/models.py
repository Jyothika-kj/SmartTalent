from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Float,
    ForeignKey,
    Boolean,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)

    # ADMIN or RECRUITER
    role = Column(String(20), nullable=False, default="RECRUITER")

    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    job_roles = relationship("JobRole", back_populates="recruiter")


class JobRole(Base):
    __tablename__ = "job_roles"

    id = Column(Integer, primary_key=True, index=True)

    recruiter_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    title = Column(String(150), nullable=False)
    department = Column(String(100), nullable=True)

    min_experience = Column(Float, default=0)

    required_skills = Column(Text, nullable=True)
    job_description = Column(Text, nullable=True)

    # Parsed JD information stored as JSON string
    jd_profile_json = Column(Text, nullable=True)

    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    recruiter = relationship("User", back_populates="job_roles")
    batches = relationship("ResumeBatch", back_populates="job_role")
    candidates = relationship("Candidate", back_populates="job_role")
    ranking_results = relationship("RankingResult", back_populates="job_role")


class ResumeBatch(Base):
    __tablename__ = "resume_batches"

    id = Column(Integer, primary_key=True, index=True)

    job_role_id = Column(Integer, ForeignKey("job_roles.id"), nullable=False)

    batch_name = Column(String(100), nullable=False)

    total_files = Column(Integer, default=0)
    parsed_files = Column(Integer, default=0)
    failed_files = Column(Integer, default=0)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    job_role = relationship("JobRole", back_populates="batches")
    uploaded_files = relationship("UploadedFile", back_populates="batch")
    candidates = relationship("Candidate", back_populates="batch")


class UploadedFile(Base):
    __tablename__ = "uploaded_files"

    id = Column(Integer, primary_key=True, index=True)

    batch_id = Column(Integer, ForeignKey("resume_batches.id"), nullable=False)

    original_filename = Column(String(255), nullable=False)
    saved_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(20), nullable=False)

    # PENDING, PARSED, FAILED
    parsing_status = Column(String(30), default="PENDING")

    error_message = Column(Text, nullable=True)

    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())

    batch = relationship("ResumeBatch", back_populates="uploaded_files")
    candidate = relationship("Candidate", back_populates="uploaded_file", uselist=False)


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)

    job_role_id = Column(Integer, ForeignKey("job_roles.id"), nullable=False)
    batch_id = Column(Integer, ForeignKey("resume_batches.id"), nullable=False)
    uploaded_file_id = Column(Integer, ForeignKey("uploaded_files.id"), nullable=True)

    name = Column(String(150), nullable=True)
    email = Column(String(150), nullable=True)
    phone = Column(String(50), nullable=True)

    education = Column(Text, nullable=True)
    experience_years = Column(Float, default=0)

    current_role = Column(String(150), nullable=True)
    domain = Column(String(100), nullable=True)

    raw_resume_text = Column(Text, nullable=True)

    # Full parsed candidate profile stored as JSON string
    parsed_profile_json = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    job_role = relationship("JobRole", back_populates="candidates")
    batch = relationship("ResumeBatch", back_populates="candidates")
    uploaded_file = relationship("UploadedFile", back_populates="candidate")

    skills = relationship("CandidateSkill", back_populates="candidate")
    ranking_results = relationship("RankingResult", back_populates="candidate")


class CandidateSkill(Base):
    __tablename__ = "candidate_skills"

    id = Column(Integer, primary_key=True, index=True)

    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)

    skill_name = Column(String(100), nullable=False)

    # Backend, Frontend, Database, AI/ML, DevOps, Soft Skill
    skill_category = Column(String(100), nullable=True)

    confidence_score = Column(Float, default=0.0)

    candidate = relationship("Candidate", back_populates="skills")


class RankingResult(Base):
    __tablename__ = "ranking_results"

    id = Column(Integer, primary_key=True, index=True)

    job_role_id = Column(Integer, ForeignKey("job_roles.id"), nullable=False)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)

    compatibility_score = Column(Float, default=0.0)

    skill_score = Column(Float, default=0.0)
    experience_score = Column(Float, default=0.0)
    project_score = Column(Float, default=0.0)
    education_score = Column(Float, default=0.0)
    resume_quality_score = Column(Float, default=0.0)

    matched_skills = Column(Text, nullable=True)
    missing_skills = Column(Text, nullable=True)

    ai_justification = Column(Text, nullable=True)

    # NEW, SHORTLISTED, HOLD, REJECTED
    status = Column(String(30), default="NEW")

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    job_role = relationship("JobRole", back_populates="ranking_results")
    candidate = relationship("Candidate", back_populates="ranking_results")