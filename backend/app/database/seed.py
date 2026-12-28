import os
import pandas as pd
from sqlalchemy.orm import Session
from app.database.config import engine, Base, SessionLocal
from app.models.models import (
    User, Consultant, Student, EntranceExam, College, CollegeBranch,
    AdmissionCutoff, AdmissionRecord, Notification, DatasetMetadata,
    CounsellingHistory, SavedCollege
)
from app.auth.security import hash_password

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SAMPLE_DIR = os.path.join(BASE_DIR, "data", "sample")


def init_and_seed():
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        if db.query(EntranceExam).count() > 0:
            return

        # 1. Consultants (reference directory)
        c1 = Consultant(
            full_name="Prof. Sneha Deshmukh",
            email="sneha.deshmukh@edupredict.ai",
            phone="+91-9822000002",
            specialization="MHT CET & JoSAA Engineering",
            experience_years=8,
            city="Pune",
            state="Maharashtra",
            active_students_count=42,
        )
        c2 = Consultant(
            full_name="Dr. Vikram Joshi",
            email="vikram.joshi@edupredict.ai",
            phone="+91-9822000010",
            specialization="NEET Medical & AIIMS Counselling",
            experience_years=11,
            city="Mumbai",
            state="Maharashtra",
            active_students_count=35,
        )
        c3 = Consultant(
            full_name="Anjali Verma",
            email="anjali.verma@edupredict.ai",
            phone="+91-9822000011",
            specialization="CUET & Central Universities",
            experience_years=6,
            city="New Delhi",
            state="Delhi",
            active_students_count=28,
        )
        db.add_all([c1, c2, c3])
        db.flush()

        # 3. Entrance Exams
        exams = [
            EntranceExam(name="MHT CET", conducting_body="State Common Entrance Test Cell, Maharashtra", score_scale="0 - 100 Percentile", counselling_authority="CET Cell CAP", description="Maharashtra State Engineering & Pharmacy Entrance"),
            EntranceExam(name="JEE Main", conducting_body="National Testing Agency (NTA)", score_scale="0 - 100 NTA Percentile", counselling_authority="JoSAA / CSAB", description="National Engineering Entrance for NITs, IIITs, GFTIs"),
            EntranceExam(name="JEE Advanced", conducting_body="IITs (Rotational)", score_scale="0 - 360 Marks", counselling_authority="JoSAA", description="Entrance for Indian Institutes of Technology (IITs)"),
            EntranceExam(name="NEET", conducting_body="National Testing Agency (NTA)", score_scale="0 - 720 Marks", counselling_authority="MCC / State DME", description="National Eligibility cum Entrance Test for MBBS/BDS"),
            EntranceExam(name="CUET", conducting_body="National Testing Agency (NTA)", score_scale="0 - 800 Normalized Score", counselling_authority="CSAS / University Portals", description="Common University Entrance Test for Central Universities"),
        ]
        db.add_all(exams)

        # 4. Colleges from CSV
        colleges_path = os.path.join(SAMPLE_DIR, "sample_colleges.csv")
        if os.path.exists(colleges_path):
            cdf = pd.read_csv(colleges_path)
            for _, row in cdf.iterrows():
                col = College(
                    id=int(row["college_id"]),
                    college_name=row["college_name"],
                    college_code=row["college_code"],
                    state=row["state"],
                    city=row["city"],
                    institution_type=row["institution_type"],
                    entrance_exam=row["entrance_exam"],
                    available_branches=row["available_branches"],
                    tuition_fees=int(row["tuition_fees"]),
                    nirf_ranking=int(row["nirf_ranking"]),
                    accreditation=row["accreditation"],
                    placement_rate=float(row["placement_rate"]),
                    avg_package_lpa=float(row["avg_package_lpa"]),
                    hostel_available=bool(row["hostel_available"]),
                    official_website=row["official_website"],
                    data_source=row["data_source"],
                    academic_year=int(row["academic_year"]),
                )
                db.add(col)
                for b in str(row["available_branches"]).split("|"):
                    db.add(CollegeBranch(college_id=int(row["college_id"]), branch_name=b.strip()))
            db.flush()

        # 5. Cutoffs from CSV (load subset or all)
        cutoffs_path = os.path.join(SAMPLE_DIR, "sample_cutoffs.csv")
        if os.path.exists(cutoffs_path):
            cutdf = pd.read_csv(cutoffs_path)
            cutoff_objs = [
                AdmissionCutoff(
                    college_id=int(r["college_id"]),
                    college_code=r["college_code"],
                    college_name=r["college_name"],
                    entrance_exam=r["entrance_exam"],
                    branch=r["branch"],
                    academic_year=int(r["academic_year"]),
                    category=r["category"],
                    counselling_round=r["counselling_round"],
                    opening_rank=int(r["opening_rank"]),
                    closing_rank=int(r["closing_rank"]),
                    cutoff_score=float(r["cutoff_score"]),
                    seat_quota=r["seat_quota"],
                    data_source=r["data_source"],
                )
                for _, r in cutdf.iterrows()
            ]
            db.bulk_save_objects(cutoff_objs)

        # 6. Students from CSV

        students_path = os.path.join(SAMPLE_DIR, "sample_students.csv")
        if os.path.exists(students_path):
            sdf = pd.read_csv(students_path).head(100)
            for idx, r in sdf.iterrows():
                db.add(Student(
                    consultant_id=c1.id if idx % 2 == 0 else c2.id,
                    full_name=r["full_name"],
                    email=r["email"],
                    mobile_number=r["mobile_number"],
                    date_of_birth=r["date_of_birth"],
                    entrance_exam=r["entrance_exam"],
                    entrance_score=float(r["entrance_score"]),
                    entrance_rank=int(r["entrance_rank"]),
                    category=r["category"],
                    gender=r["gender"],
                    home_state=r["home_state"],
                    preferred_state=r["preferred_state"],
                    preferred_city=r["preferred_city"],
                    preferred_branch=r["preferred_branch"],
                    annual_budget=int(r["annual_budget"]),
                    hostel_required=bool(r["hostel_required"]),
                    placement_preference=r["placement_preference"],
                    data_source=r["data_source"],
                ))

        # 7. Sample Admissions (first 1000 for DB queries)
        adm_path = os.path.join(SAMPLE_DIR, "sample_admissions.csv")
        if os.path.exists(adm_path):
            adf = pd.read_csv(adm_path).head(1000)
            adm_objs = [
                AdmissionRecord(
                    academic_year=int(r["academic_year"]),
                    entrance_exam=r["entrance_exam"],
                    entrance_score=float(r["entrance_score"]),
                    entrance_rank=int(r["entrance_rank"]),
                    category=r["category"],
                    gender=r["gender"],
                    home_state=r["home_state"],
                    college_id=int(r["college_id"]),
                    college_name=r["college_name"],
                    branch=r["branch"],
                    counselling_round=r["counselling_round"],
                    previous_closing_rank=int(r["previous_closing_rank"]),
                    tuition_fees=int(r["tuition_fees"]),
                    annual_budget=int(r["annual_budget"]),
                    admitted=bool(int(r["admitted"])),
                    data_source=r["data_source"],
                )
                for _, r in adf.iterrows()
            ]
            db.bulk_save_objects(adm_objs)

        # 8. Datasets metadata
        db.add_all([
            DatasetMetadata(name="sample_colleges.csv", exam_type="ALL", source="SYNTHETIC_DEMO (NIRF/AICTE-inspired)", academic_year="2025", record_count=47, missing_values=0, duplicate_records=0, quality_score=100.0, is_synthetic=True),
            DatasetMetadata(name="sample_cutoffs.csv", exam_type="MHT CET / JEE / NEET / CUET", source="SYNTHETIC_DEMO (CAP/JoSAA/MCC-inspired)", academic_year="2021-2025", record_count=11925, missing_values=0, duplicate_records=0, quality_score=100.0, is_synthetic=True),
            DatasetMetadata(name="sample_students.csv", exam_type="ALL", source="SYNTHETIC_DEMO", academic_year="2025", record_count=250, missing_values=0, duplicate_records=0, quality_score=100.0, is_synthetic=True),
            DatasetMetadata(name="sample_admissions.csv", exam_type="ALL", source="SYNTHETIC_DEMO", academic_year="2021-2025", record_count=6000, missing_values=0, duplicate_records=0, quality_score=100.0, is_synthetic=True),
        ])

        # 9. Counselling history & notifications
        db.add(CounsellingHistory(
            student_id=1,
            consultant_id=c1.id,
            topic="MHT CET CAP Round 1 Strategy",
            notes="Reviewed 98.45 percentile (Rank 2150). Shortlisted COEP, VJTI as Dream; PICT, SPIT as Target; VIT Pune, PCCOE as Safe.",
            recommended_tier_summary="2 Dream, 2 Target, 2 Safe",
            status="Completed",
        ))

        db.add_all([
            Notification(user_id=None, title="ML Models Ready", message="Trained Logistic Regression, Decision Tree, Random Forest, and Gradient Boosting artifacts.", category="success"),
            Notification(user_id=None, title="Platform Initialized", message="Historical cutoffs and college records are ready for prediction and counselling.", category="info"),
        ])

        db.commit()
    finally:
        db.close()
