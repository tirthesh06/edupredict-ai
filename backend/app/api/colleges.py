from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database.config import get_db
from app.models.models import College, AdmissionCutoff, SavedCollege, User
from app.schemas.schemas import SaveCollegeRequest
from app.auth.security import get_current_user

router = APIRouter(prefix="/api/colleges", tags=["Colleges"])


@router.get("")
def list_colleges(
    search: Optional[str] = None,
    exam: Optional[str] = None,
    state: Optional[str] = None,
    source_filter: Optional[str] = None,
    max_fees: Optional[int] = None,
    hostel: Optional[bool] = None,
    sort_by: str = "nirf_ranking",
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    q = db.query(College)
    if search:
        like = f"%{search}%"
        q = q.filter(or_(College.college_name.ilike(like), College.city.ilike(like), College.state.ilike(like), College.available_branches.ilike(like)))
    if exam and exam != "ALL":
        q = q.filter(College.entrance_exam.ilike(f"%{exam}%"))
    if state and state != "ALL":
        q = q.filter(College.state == state)
    if source_filter == "OFFICIAL":
        q = q.filter(College.verification_status != "SYNTHETIC_DEMO")
    elif source_filter == "SYNTHETIC_DEMO":
        q = q.filter(College.verification_status == "SYNTHETIC_DEMO")
    elif source_filter != "ALL":
        # Default: exclude synthetic demo records from production/student search
        q = q.filter(College.verification_status != "SYNTHETIC_DEMO")
    if max_fees:
        q = q.filter(College.tuition_fees <= max_fees)
    if hostel is not None:
        q = q.filter(College.hostel_available == hostel)

    if sort_by == "tuition_fees":
        q = q.order_by(College.tuition_fees.asc())
    elif sort_by == "placement_rate":
        q = q.order_by(College.placement_rate.desc())
    elif sort_by == "avg_package_lpa":
        q = q.order_by(College.avg_package_lpa.desc())
    else:
        q = q.order_by(College.nirf_ranking.asc())

    total = q.count()
    items = q.offset((page - 1) * limit).limit(limit).all()
    return {"total": total, "page": page, "limit": limit, "items": items}


@router.get("/compare")
def compare_colleges(
    ids: str = Query(..., description="Comma-separated college IDs"),
    db: Session = Depends(get_db),
):
    id_list = [int(x.strip()) for x in ids.split(",") if x.strip().isdigit()][:4]
    if not id_list:
        raise HTTPException(status_code=400, detail="Provide at least one valid college ID")
    colleges = db.query(College).filter(College.id.in_(id_list)).all()
    results = []
    for c in colleges:
        cutoff = (
            db.query(AdmissionCutoff)
            .filter(AdmissionCutoff.college_id == c.id, AdmissionCutoff.academic_year == 2025, AdmissionCutoff.category == "OPEN", AdmissionCutoff.counselling_round == "Round 1")
            .first()
        )
        results.append({
            "id": c.id,
            "college_name": c.college_name,
            "college_code": c.college_code,
            "city": c.city,
            "state": c.state,
            "institution_type": c.institution_type,
            "entrance_exam": c.entrance_exam,
            "available_branches": c.available_branches.split("|"),
            "tuition_fees": c.tuition_fees,
            "nirf_ranking": c.nirf_ranking,
            "accreditation": c.accreditation,
            "placement_rate": c.placement_rate,
            "avg_package_lpa": c.avg_package_lpa,
            "hostel_available": c.hostel_available,
            "official_website": c.official_website,
            "sample_closing_rank_2025": cutoff.closing_rank if cutoff else None,
            "data_source": c.data_source,
        })
    return results


@router.get("/saved/list")
def get_saved_colleges(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(SavedCollege, College)
        .join(College, SavedCollege.college_id == College.id)
        .filter(SavedCollege.user_id == current_user.id)
        .order_by(SavedCollege.id.desc())
        .all()
    )
    return [
        {
            "saved_id": sc.id,
            "notes": sc.notes,
            "created_at": sc.created_at,
            "college": col,
        }
        for sc, col in rows
    ]


@router.post("/saved", status_code=201)
def save_college(
    payload: SaveCollegeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = db.query(SavedCollege).filter(
        SavedCollege.user_id == current_user.id,
        SavedCollege.college_id == payload.college_id,
    ).first()
    if existing:
        return {"message": "Already saved", "id": existing.id}
    sc = SavedCollege(user_id=current_user.id, college_id=payload.college_id, notes=payload.notes)
    db.add(sc)
    db.commit()
    db.refresh(sc)
    return sc


@router.delete("/saved/{saved_id}")
def remove_saved_college(
    saved_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sc = db.query(SavedCollege).filter(SavedCollege.id == saved_id, SavedCollege.user_id == current_user.id).first()
    if not sc:
        raise HTTPException(status_code=404, detail="Saved college not found")
    db.delete(sc)
    db.commit()
    return {"message": "Removed from saved colleges"}


@router.get("/{college_id}")
def get_college_detail(college_id: int, db: Session = Depends(get_db)):
    col = db.query(College).filter(College.id == college_id).first()
    if not col:
        raise HTTPException(status_code=404, detail="College not found")
    cutoffs = (
        db.query(AdmissionCutoff)
        .filter(AdmissionCutoff.college_id == college_id, AdmissionCutoff.academic_year == 2025)
        .limit(30)
        .all()
    )
    return {"college": col, "cutoffs": cutoffs}
