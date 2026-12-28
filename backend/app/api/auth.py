from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.database.config import get_db
from app.models.models import User, Student, AuditLog
from app.schemas.schemas import UserRegister, UserLogin, TokenResponse, UserOut
from app.auth.security import hash_password, verify_password, create_access_token, get_current_user, require_roles

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class RoleUpdateRequest(BaseModel):
    role: str


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email is already registered")

    requested_role = payload.role.lower().strip()
    if requested_role == "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Public registration as Administrator is not permitted. Admin accounts must be provisioned by an authorized administrator.",
        )
    allowed_self_roles = {"student", "consultant"}
    role = requested_role if requested_role in allowed_self_roles else "student"

    user = User(
        full_name=payload.full_name,
        email=payload.email,
        password_hash=hash_password(payload.password),
        role=role,
        phone=payload.phone,
    )
    db.add(user)
    db.flush()

    if role == "student":
        db.add(Student(
            user_id=user.id,
            full_name=payload.full_name,
            email=payload.email,
            mobile_number=payload.phone,
            entrance_exam="MHT CET",
            entrance_score=0.0,
            entrance_rank=99999,
            category="OPEN",
            home_state="Maharashtra",
            preferred_branch="Computer Engineering",
            data_source="USER_REGISTERED",
        ))

    db.add(AuditLog(user_id=user.id, action="REGISTER", resource="users", details=f"Registered as {role}"))
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": str(user.id), "role": user.role, "email": user.email})
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated")

    db.add(AuditLog(user_id=user.id, action="LOGIN", resource="auth", details=f"Role: {user.role}"))
    db.commit()

    token = create_access_token({"sub": str(user.id), "role": user.role, "email": user.email})
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)


@router.get("/users")
def list_users_admin(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    users = db.query(User).order_by(User.id.desc()).limit(100).all()
    return [UserOut.model_validate(u) for u in users]


@router.put("/users/{user_id}/role")
def update_user_role_admin(
    user_id: int,
    payload: RoleUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    new_role = payload.role.lower().strip()
    if new_role not in {"student", "consultant", "admin"}:
        raise HTTPException(status_code=400, detail="Invalid role")
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    old_role = u.role
    u.role = new_role
    db.add(AuditLog(user_id=current_user.id, action="ROLE_CHANGE", resource="users", details=f"user_id={user_id} {old_role}->{new_role}"))
    db.commit()
    return UserOut.model_validate(u)
