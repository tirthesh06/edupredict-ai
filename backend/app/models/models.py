from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, Index
)
from sqlalchemy.orm import relationship
from app.database.config import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(30), nullable=False, index=True)  # admin, consultant, student
    is_active = Column(Boolean, default=True, nullable=False)
    phone = Column(String(30), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class Consultant(Base):
    __tablename__ = "consultants"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    phone = Column(String(30), nullable=True)
    specialization = Column(String(120), default="Engineering & Medical Admissions")
    experience_years = Column(Integer, default=5)
    city = Column(String(80), default="Pune")
    state = Column(String(80), default="Maharashtra")
    active_students_count = Column(Integer, default=0)
    status = Column(String(30), default="active")
    created_at = Column(DateTime(timezone=True), default=utcnow)


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    consultant_id = Column(Integer, ForeignKey("consultants.id", ondelete="SET NULL"), nullable=True)
    full_name = Column(String(120), nullable=False, index=True)
    email = Column(String(150), unique=True, nullable=False, index=True)
    mobile_number = Column(String(30), nullable=True)
    date_of_birth = Column(String(20), nullable=True)
    entrance_exam = Column(String(40), nullable=False, index=True)
    entrance_score = Column(Float, nullable=False)
    entrance_rank = Column(Integer, nullable=False, index=True)
    category = Column(String(20), nullable=False, index=True)
    gender = Column(String(20), default="Male")
    home_state = Column(String(80), nullable=False)
    preferred_state = Column(String(80), nullable=True)
    preferred_city = Column(String(80), nullable=True)
    preferred_branch = Column(String(120), nullable=False)
    annual_budget = Column(Integer, default=200000)
    hostel_required = Column(Boolean, default=True)
    placement_preference = Column(String(60), default="High Package")
    tenth_percentage = Column(Float, default=88.0)
    twelfth_percentage = Column(Float, default=85.0)
    status = Column(String(30), default="active")
    data_source = Column(String(40), default="SYNTHETIC_DEMO")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class EntranceExam(Base):
    __tablename__ = "entrance_exams"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    conducting_body = Column(String(120), nullable=False)
    score_scale = Column(String(60), nullable=False)
    counselling_authority = Column(String(120), nullable=False)
    description = Column(Text, nullable=True)


class College(Base):
    __tablename__ = "colleges"

    id = Column(Integer, primary_key=True, index=True)
    college_name = Column(String(200), nullable=False, index=True)
    college_code = Column(String(40), unique=True, nullable=False, index=True)
    state = Column(String(80), nullable=False, index=True)
    city = Column(String(80), nullable=False, index=True)
    institution_type = Column(String(80), nullable=False)
    entrance_exam = Column(String(40), nullable=False, index=True)
    available_branches = Column(Text, nullable=False)
    tuition_fees = Column(Integer, nullable=False)
    nirf_ranking = Column(Integer, nullable=True, index=True)
    accreditation = Column(String(80), nullable=True)
    placement_rate = Column(Float, default=80.0)
    avg_package_lpa = Column(Float, default=8.0)
    hostel_available = Column(Boolean, default=True)
    official_website = Column(String(255), nullable=True)
    data_source = Column(String(80), default="SYNTHETIC_DEMO")
    verification_status = Column(String(40), default="SYNTHETIC_DEMO", index=True)
    source_url = Column(String(500), nullable=True)
    affiliating_university = Column(String(200), nullable=True)
    academic_year = Column(Integer, default=2025)


class CollegeBranch(Base):
    __tablename__ = "college_branches"

    id = Column(Integer, primary_key=True, index=True)
    college_id = Column(Integer, ForeignKey("colleges.id", ondelete="CASCADE"), nullable=False, index=True)
    branch_name = Column(String(120), nullable=False, index=True)
    intake_capacity = Column(Integer, default=60)
    degree_type = Column(String(40), default="B.Tech / B.E.")


class StudentExamResult(Base):
    __tablename__ = "student_exam_results"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    exam_name = Column(String(40), nullable=False)
    exam_year = Column(Integer, default=2025)
    score = Column(Float, nullable=False)
    rank = Column(Integer, nullable=False)
    percentile = Column(Float, nullable=True)


class AdmissionCutoff(Base):
    __tablename__ = "admission_cutoffs"

    id = Column(Integer, primary_key=True, index=True)
    college_id = Column(Integer, ForeignKey("colleges.id", ondelete="CASCADE"), nullable=False, index=True)
    college_code = Column(String(40), nullable=False)
    college_name = Column(String(200), nullable=False)
    entrance_exam = Column(String(40), nullable=False, index=True)
    branch = Column(String(120), nullable=False, index=True)
    academic_year = Column(Integer, nullable=False, index=True)
    category = Column(String(20), nullable=False, index=True)
    counselling_round = Column(String(30), nullable=False)
    opening_rank = Column(Integer, nullable=False)
    closing_rank = Column(Integer, nullable=False, index=True)
    cutoff_score = Column(Float, nullable=False)
    seat_quota = Column(String(40), default="All India")
    raw_category = Column(String(40), nullable=True)
    source_file = Column(String(160), nullable=True)
    source_url = Column(String(500), nullable=True)
    verification_status = Column(String(40), default="SYNTHETIC_DEMO", index=True)
    data_source = Column(String(60), default="SYNTHETIC_DEMO")

    __table_args__ = (
        Index("ix_cutoff_lookup", "entrance_exam", "academic_year", "category"),
    )


class AdmissionRecord(Base):
    __tablename__ = "admission_records"

    id = Column(Integer, primary_key=True, index=True)
    academic_year = Column(Integer, nullable=False, index=True)
    entrance_exam = Column(String(40), nullable=False, index=True)
    entrance_score = Column(Float, nullable=False)
    entrance_rank = Column(Integer, nullable=False)
    category = Column(String(20), nullable=False, index=True)
    gender = Column(String(20), nullable=False)
    home_state = Column(String(80), nullable=False)
    college_id = Column(Integer, ForeignKey("colleges.id", ondelete="CASCADE"), nullable=False)
    college_name = Column(String(200), nullable=False)
    branch = Column(String(120), nullable=False)
    counselling_round = Column(String(30), nullable=False)
    previous_closing_rank = Column(Integer, nullable=False)
    tuition_fees = Column(Integer, nullable=False)
    annual_budget = Column(Integer, nullable=False)
    admitted = Column(Boolean, nullable=False)
    data_source = Column(String(40), default="SYNTHETIC_DEMO")


class CollegeRecommendation(Base):
    __tablename__ = "college_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    college_id = Column(Integer, ForeignKey("colleges.id", ondelete="CASCADE"), nullable=False)
    branch = Column(String(120), nullable=False)
    tier = Column(String(20), nullable=False)  # Dream, Target, Safe
    probability = Column(Float, nullable=False)
    reason = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class SavedCollege(Base):
    __tablename__ = "saved_colleges"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    college_id = Column(Integer, ForeignKey("colleges.id", ondelete="CASCADE"), nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class CounsellingHistory(Base):
    __tablename__ = "counselling_history"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    consultant_id = Column(Integer, ForeignKey("consultants.id", ondelete="SET NULL"), nullable=True)
    session_date = Column(DateTime(timezone=True), default=utcnow)
    topic = Column(String(200), nullable=False)
    notes = Column(Text, nullable=False)
    recommended_tier_summary = Column(String(200), nullable=True)
    status = Column(String(40), default="Completed")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    title = Column(String(150), nullable=False)
    message = Column(Text, nullable=False)
    category = Column(String(40), default="info")
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class ReportRecord(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    report_type = Column(String(80), nullable=False)
    format = Column(String(20), nullable=False)  # PDF, CSV
    title = Column(String(200), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class DatasetMetadata(Base):
    __tablename__ = "datasets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), unique=True, nullable=False)
    exam_type = Column(String(40), nullable=False)
    source = Column(String(120), nullable=False)
    academic_year = Column(String(20), nullable=False)
    record_count = Column(Integer, default=0)
    missing_values = Column(Integer, default=0)
    duplicate_records = Column(Integer, default=0)
    quality_score = Column(Float, default=100.0)
    is_synthetic = Column(Boolean, default=True)
    last_updated = Column(DateTime(timezone=True), default=utcnow)


class ModelMetadata(Base):
    __tablename__ = "model_metadata"

    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(80), nullable=False, index=True)
    version = Column(String(40), nullable=False)
    dataset_version = Column(String(40), default="v1.0-synthetic")
    accuracy = Column(Float, nullable=True)
    precision_score = Column(Float, nullable=True)
    recall_score = Column(Float, nullable=True)
    f1_score = Column(Float, nullable=True)
    roc_auc = Column(Float, nullable=True)
    artifact_path = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    trained_at = Column(DateTime(timezone=True), default=utcnow)


class ModelTrainingHistory(Base):
    __tablename__ = "model_training_history"

    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(80), nullable=False)
    status = Column(String(30), nullable=False)
    records_used = Column(Integer, default=0)
    duration_seconds = Column(Float, default=0.0)
    metrics_json = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class PredictionHistory(Base):
    __tablename__ = "prediction_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="SET NULL"), nullable=True)
    entrance_exam = Column(String(40), nullable=False)
    score = Column(Float, nullable=False)
    rank = Column(Integer, nullable=False)
    category = Column(String(20), nullable=False)
    preferred_branch = Column(String(120), nullable=False)
    predicted_probability = Column(Float, nullable=False)
    eligibility_status = Column(String(60), nullable=False)
    model_version = Column(String(60), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class SparkJobHistory(Base):
    __tablename__ = "spark_job_history"

    id = Column(Integer, primary_key=True, index=True)
    job_name = Column(String(120), nullable=False)
    job_type = Column(String(60), nullable=False)  # spark_sql, mllib, streaming, graph
    status = Column(String(30), nullable=False)  # COMPLETED, NOT_RUN, FAILED
    records_processed = Column(Integer, default=0)
    execution_time_sec = Column(Float, default=0.0)
    output_summary = Column(Text, nullable=True)
    log_path = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    action = Column(String(120), nullable=False)
    resource = Column(String(120), nullable=False)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
