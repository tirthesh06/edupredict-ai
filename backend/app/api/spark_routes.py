import os
import json
import subprocess
import sys
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.config import get_db
from app.models.models import SparkJobHistory, User
from app.auth.security import require_roles, get_current_user

router = APIRouter(prefix="/api/spark", tags=["Apache Spark"])

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SPARK_REPORT_PATH = os.path.join(BASE_DIR, "spark", "jobs", "spark_execution_report.json")
SPARK_RUNNER_PATH = os.path.join(BASE_DIR, "spark", "jobs", "run_spark_pipeline.py")


@router.get("/jobs")
def list_spark_jobs(
    db: Session = Depends(get_db),
):
    db_jobs = db.query(SparkJobHistory).order_by(SparkJobHistory.id.desc()).limit(20).all()
    report = None
    if os.path.exists(SPARK_REPORT_PATH):
        with open(SPARK_REPORT_PATH, "r") as f:
            report = json.load(f)
    return {
        "jobs": db_jobs,
        "latest_report": report,
    }


@router.post("/jobs/run")
def run_spark_job(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "consultant"])),
):
    proc = subprocess.run(
        [sys.executable, SPARK_RUNNER_PATH],
        cwd=BASE_DIR,
        capture_output=True,
        text=True,
        timeout=120,
    )
    report = {}
    if os.path.exists(SPARK_REPORT_PATH):
        with open(SPARK_REPORT_PATH, "r") as f:
            report = json.load(f)

    status_val = report.get("overall_status", "NOT_RUN")
    rec = SparkJobHistory(
        job_name="EduPredict Distributed Analytics Pipeline",
        job_type="spark_sql_mllib_streaming",
        status=status_val,
        records_processed=report.get("records_processed", 0),
        execution_time_sec=report.get("execution_time_sec", 0.0),
        output_summary=json.dumps(report.get("summary", {})),
        log_path="spark/jobs/spark_execution_report.json",
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return {"job": rec, "report": report, "stdout": proc.stdout[-1500:]}
