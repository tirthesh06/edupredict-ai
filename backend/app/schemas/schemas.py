from typing import Optional, List, Any
from datetime import datetime
from pydantic import BaseModel, Field


class UserRegister(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(..., min_length=6, max_length=128)
    role: str = Field(default="student")
    phone: Optional[str] = None


class UserLogin(BaseModel):
    email: str = Field(..., pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str


class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    is_active: bool
    phone: Optional[str] = None

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class StudentCreate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    mobile_number: Optional[str] = None
    date_of_birth: Optional[str] = None
    entrance_exam: str
    entrance_score: float
    entrance_rank: int = Field(..., ge=1)
    category: str = "OPEN"
    gender: str = "Male"
    home_state: str
    preferred_state: Optional[str] = None
    preferred_city: Optional[str] = None
    preferred_branch: str
    annual_budget: int = Field(default=200000, ge=0)
    hostel_required: bool = True
    placement_preference: str = "High Package"
    tenth_percentage: Optional[float] = 85.0
    twelfth_percentage: Optional[float] = 82.0


class StudentUpdate(BaseModel):
    full_name: Optional[str] = None
    mobile_number: Optional[str] = None
    date_of_birth: Optional[str] = None
    entrance_exam: Optional[str] = None
    entrance_score: Optional[float] = None
    entrance_rank: Optional[int] = None
    category: Optional[str] = None
    gender: Optional[str] = None
    home_state: Optional[str] = None
    preferred_state: Optional[str] = None
    preferred_city: Optional[str] = None
    preferred_branch: Optional[str] = None
    annual_budget: Optional[int] = None
    hostel_required: Optional[bool] = None
    placement_preference: Optional[str] = None
    tenth_percentage: Optional[float] = None
    twelfth_percentage: Optional[float] = None
    status: Optional[str] = None


class PredictionRequest(BaseModel):
    entrance_exam: str
    input_mode: str = "rank"  # "marks" | "rank" | "percentile"
    score: float = Field(default=0.0, ge=0)
    rank: Optional[int] = Field(default=None, ge=1)
    percentile: Optional[float] = Field(default=None, ge=0, le=100)
    marks: Optional[float] = Field(default=None, ge=0)
    category: str = "OPEN"
    gender: str = "Male"
    home_state: str = "Maharashtra"
    preferred_branch: str = "Computer Engineering"
    preferred_location: Optional[str] = None
    budget: int = Field(default=250000, ge=0)
    hostel_required: bool = True
    counselling_round: str = "Round 1"
    student_id: Optional[int] = None


class RecommendationRequest(BaseModel):
    entrance_exam: str
    score: float
    rank: int = Field(..., ge=1)
    category: str = "OPEN"
    gender: str = "Male"
    home_state: str = "Maharashtra"
    preferred_branch: str = "Computer Engineering"
    preferred_state: Optional[str] = None
    preferred_city: Optional[str] = None
    budget: int = Field(default=250000, ge=0)
    hostel_required: bool = True
    placement_preference: str = "High Package"
    student_id: Optional[int] = None


class CounsellingCreate(BaseModel):
    student_id: int
    topic: str
    notes: str
    recommended_tier_summary: Optional[str] = None
    status: str = "Completed"


class SaveCollegeRequest(BaseModel):
    college_id: int
    notes: Optional[str] = None


class ReportGenerateRequest(BaseModel):
    report_type: str
    format: str = "PDF"
    title: Optional[str] = None
    student_id: Optional[int] = None
