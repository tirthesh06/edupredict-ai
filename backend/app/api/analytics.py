from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database.config import get_db
from app.models.models import (
    Student, College, Consultant, AdmissionCutoff, AdmissionRecord,
    PredictionHistory, Notification, DatasetMetadata, User
)
from app.auth.security import get_current_user, require_roles

router = APIRouter(prefix="/api", tags=["Analytics & Platform"])


@router.get("/analytics/overview")
def analytics_overview(
    exam: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
):
    sq = db.query(Student)
    if exam and exam != "ALL":
        sq = sq.filter(Student.entrance_exam == exam)
    if category and category != "ALL":
        sq = sq.filter(Student.category == category)

    total_students = sq.count()
    total_colleges = db.query(College).count()
    active_consultants = db.query(Consultant).filter(Consultant.status == "active").count()
    total_predictions = db.query(PredictionHistory).count()
    total_cutoffs = db.query(AdmissionCutoff).count()

    # Admission success rate from admission_records
    adm_q = db.query(AdmissionRecord)
    if exam and exam != "ALL":
        adm_q = adm_q.filter(AdmissionRecord.entrance_exam == exam)
    if category and category != "ALL":
        adm_q = adm_q.filter(AdmissionRecord.category == category)
    adm_total = adm_q.count()
    adm_success = adm_q.filter(AdmissionRecord.admitted == True).count()
    success_rate = round((adm_success / adm_total) * 100, 1) if adm_total > 0 else 0.0

    # Exam distribution
    exam_rows = db.query(Student.entrance_exam, func.count(Student.id)).group_by(Student.entrance_exam).all()
    exam_distribution = [{"exam": r[0], "count": r[1]} for r in exam_rows]

    # Category distribution
    cat_rows = db.query(Student.category, func.count(Student.id)).group_by(Student.category).all()
    category_distribution = [{"category": r[0], "count": r[1]} for r in cat_rows]

    # State-wise distribution
    state_rows = db.query(Student.home_state, func.count(Student.id)).group_by(Student.home_state).all()
    state_distribution = [{"state": r[0], "count": r[1]} for r in state_rows]

    # Branch preferences
    branch_rows = db.query(Student.preferred_branch, func.count(Student.id)).group_by(Student.preferred_branch).limit(8).all()
    branch_preferences = [{"branch": r[0], "count": r[1]} for r in branch_rows]

    return {
        "kpis": {
            "total_students": total_students,
            "total_colleges": total_colleges,
            "active_consultants": active_consultants,
            "applications_under_process": total_students + total_predictions,
            "admission_success_rate": success_rate,
            "total_cutoff_records": total_cutoffs,
        },
        "exam_distribution": exam_distribution,
        "category_distribution": category_distribution,
        "state_distribution": state_distribution,
        "branch_preferences": branch_preferences,
        "data_label": "SYNTHETIC_DEMO",
    }


@router.get("/analytics/cutoffs")
def analytics_cutoffs(
    exam: str = "MHT CET",
    category: str = "OPEN",
    year: Optional[int] = None,
    branch: Optional[str] = None,
    college_id: Optional[int] = None,
    counselling_round: Optional[str] = None,
    institute_type: Optional[str] = None,
    source_filter: str = "OFFICIAL",
    db: Session = Depends(get_db),
):
    q = db.query(AdmissionCutoff).filter(
        AdmissionCutoff.entrance_exam.ilike(f"%{exam}%"),
        AdmissionCutoff.category == category,
    )
    if source_filter == "OFFICIAL":
        q = q.filter(AdmissionCutoff.verification_status.in_(["VERIFIED_OFFICIAL", "VERIFIED_OFFICIAL_JOSAA"]))
    elif source_filter == "VERIFIED_OFFICIAL_JOSAA":
        q = q.filter(AdmissionCutoff.verification_status == "VERIFIED_OFFICIAL_JOSAA")
    elif source_filter == "SYNTHETIC_DEMO":
        q = q.filter(AdmissionCutoff.data_source == "SYNTHETIC_DEMO")
    if year:
        q = q.filter(AdmissionCutoff.academic_year == year)
    if branch and branch != "ALL":
        q = q.filter(AdmissionCutoff.branch.ilike(f"%{branch}%"))
    if college_id:
        q = q.filter(AdmissionCutoff.college_id == college_id)
    if counselling_round and counselling_round != "ALL":
        q = q.filter(AdmissionCutoff.counselling_round == counselling_round)
    if institute_type and institute_type != "ALL":
        if institute_type == "IIT":
            q = q.filter(AdmissionCutoff.college_name.ilike("%Indian Institute of Technology%"))
        elif institute_type == "NIT":
            q = q.filter(AdmissionCutoff.college_name.ilike("%National Institute of Technology%"))
        elif institute_type == "IIIT":
            q = q.filter(AdmissionCutoff.college_name.ilike("%Information Technology%"))
        elif institute_type == "GFTI":
            q = q.filter(
                ~AdmissionCutoff.college_name.ilike("%Indian Institute of Technology%"),
                ~AdmissionCutoff.college_name.ilike("%National Institute of Technology%"),
                ~AdmissionCutoff.college_name.ilike("%Information Technology%"),
            )

    records = q.order_by(AdmissionCutoff.academic_year.desc(), AdmissionCutoff.closing_rank.asc()).limit(150).all()

    # Year-wise average closing rank trend
    trend_base = db.query(
        AdmissionCutoff.academic_year,
        func.avg(AdmissionCutoff.closing_rank).label("avg_closing_rank"),
        func.avg(AdmissionCutoff.cutoff_score).label("avg_score"),
    ).filter(AdmissionCutoff.entrance_exam.ilike(f"%{exam}%"), AdmissionCutoff.category == category)
    if source_filter == "OFFICIAL":
        trend_base = trend_base.filter(AdmissionCutoff.verification_status == "VERIFIED_OFFICIAL")
    elif source_filter == "SYNTHETIC_DEMO":
        trend_base = trend_base.filter(AdmissionCutoff.data_source == "SYNTHETIC_DEMO")

    trend_q = trend_base.group_by(AdmissionCutoff.academic_year).order_by(AdmissionCutoff.academic_year.asc()).all()
    yearly_trends = [
        {
            "year": r[0],
            "avg_closing_rank": round(float(r[1]), 0),
            "avg_cutoff_score": round(float(r[2]), 2),
        }
        for r in trend_q
    ]

    # Round-wise comparison
    round_base = db.query(
        AdmissionCutoff.counselling_round,
        func.avg(AdmissionCutoff.closing_rank).label("avg_rank"),
    ).filter(AdmissionCutoff.entrance_exam.ilike(f"%{exam}%"), AdmissionCutoff.category == category)
    if year:
        round_base = round_base.filter(AdmissionCutoff.academic_year == year)
    if source_filter == "OFFICIAL":
        round_base = round_base.filter(AdmissionCutoff.verification_status == "VERIFIED_OFFICIAL")
    round_q = round_base.group_by(AdmissionCutoff.counselling_round).all()
    round_comparison = [{"round": r[0], "avg_closing_rank": round(float(r[1]), 0)} for r in round_q]

    return {
        "yearly_trends": yearly_trends,
        "round_comparison": round_comparison,
        "records": records[:60],
        "data_label": source_filter,
    }


@router.get("/consultants")
def list_consultants(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "consultant"])),
):
    return db.query(Consultant).order_by(Consultant.id.asc()).all()


@router.get("/datasets")
def list_datasets(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "consultant"])),
):
    return db.query(DatasetMetadata).order_by(DatasetMetadata.id.asc()).all()


@router.get("/notifications")
def list_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Notification)
        .filter((Notification.user_id == current_user.id) | (Notification.user_id == None))
        .order_by(Notification.id.desc())
        .limit(30)
        .all()
    )


@router.put("/notifications/{notif_id}/read")
def mark_notification_read(
    notif_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    n = db.query(Notification).filter(Notification.id == notif_id).first()
    if n:
        n.is_read = True
        db.commit()
    return {"status": "ok"}
