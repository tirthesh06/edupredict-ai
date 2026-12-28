from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database.config import get_db
from app.models.models import Student, User, CounsellingHistory, AuditLog
from app.schemas.schemas import StudentCreate, StudentUpdate, CounsellingCreate
from app.auth.security import get_current_user, require_roles

router = APIRouter(prefix="/api/students", tags=["Students"])


@router.get("")
def list_students(
    search: Optional[str] = None,
    exam: Optional[str] = None,
    category: Optional[str] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(15, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "consultant"])),
):
    q = db.query(Student)
    if search:
        like = f"%{search}%"
        q = q.filter(or_(Student.full_name.ilike(like), Student.email.ilike(like), Student.preferred_branch.ilike(like)))
    if exam and exam != "ALL":
        q = q.filter(Student.entrance_exam == exam)
    if category and category != "ALL":
        q = q.filter(Student.category == category)

    total = q.count()
    items = q.order_by(Student.id.desc()).offset((page - 1) * limit).limit(limit).all()
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "items": [
            {
                "id": s.id,
                "full_name": s.full_name,
                "email": s.email,
                "mobile_number": s.mobile_number,
                "date_of_birth": s.date_of_birth,
                "entrance_exam": s.entrance_exam,
                "entrance_score": s.entrance_score,
                "entrance_rank": s.entrance_rank,
                "category": s.category,
                "gender": s.gender,
                "home_state": s.home_state,
                "preferred_state": s.preferred_state,
                "preferred_city": s.preferred_city,
                "preferred_branch": s.preferred_branch,
                "annual_budget": s.annual_budget,
                "hostel_required": s.hostel_required,
                "placement_preference": s.placement_preference,
                "tenth_percentage": s.tenth_percentage,
                "twelfth_percentage": s.twelfth_percentage,
                "status": s.status,
                "data_source": s.data_source,
            }
            for s in items
        ],
    }


@router.get("/me/profile")
def get_my_student_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    student = db.query(Student).filter(or_(Student.user_id == current_user.id, Student.email == current_user.email)).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")
    return student


@router.put("/me/profile")
def update_my_student_profile(
    payload: StudentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    student = db.query(Student).filter(or_(Student.user_id == current_user.id, Student.email == current_user.email)).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student profile not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(student, k, v)
    db.commit()
    db.refresh(student)
    return student


@router.post("", status_code=201)
def create_student(
    payload: StudentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "consultant"])),
):
    if db.query(Student).filter(Student.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Student with this email already exists")
    student = Student(**payload.model_dump(), data_source="MANUAL_ENTRY")
    db.add(student)
    db.add(AuditLog(user_id=current_user.id, action="CREATE_STUDENT", resource="students", details=payload.email))
    db.commit()
    db.refresh(student)
    return student


@router.get("/{student_id}")
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "consultant", "student"])),
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    if current_user.role == "student" and student.user_id != current_user.id and student.email != current_user.email:
        raise HTTPException(status_code=403, detail="Access denied")
    return student


@router.put("/{student_id}")
def update_student(
    student_id: int,
    payload: StudentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "consultant"])),
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(student, k, v)
    db.add(AuditLog(user_id=current_user.id, action="UPDATE_STUDENT", resource="students", details=f"id={student_id}"))
    db.commit()
    db.refresh(student)
    return student


@router.delete("/{student_id}")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "consultant"])),
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    db.delete(student)
    db.add(AuditLog(user_id=current_user.id, action="DELETE_STUDENT", resource="students", details=f"id={student_id}"))
    db.commit()
    return {"message": "Student deleted successfully"}


@router.get("/counselling/history")
def list_counselling_history(
    student_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(CounsellingHistory)
    if student_id:
        q = q.filter(CounsellingHistory.student_id == student_id)
    elif current_user.role == "student":
        st = db.query(Student).filter(or_(Student.user_id == current_user.id, Student.email == current_user.email)).first()
        if st:
            q = q.filter(CounsellingHistory.student_id == st.id)
        else:
            return []
    return q.order_by(CounsellingHistory.id.desc()).limit(50).all()


@router.post("/counselling/history", status_code=201)
def add_counselling_history(
    payload: CounsellingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "consultant"])),
):
    entry = CounsellingHistory(**payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry
