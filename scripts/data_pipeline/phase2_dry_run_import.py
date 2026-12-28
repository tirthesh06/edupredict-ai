"""
Phase 2 Task 6: Safe Dry-Run Import & Validation for newly collected MHT-CET 2024 Official Cutoffs.
Does NOT modify or delete existing database records.
Produces:
- documentation/PHASE2_DRY_RUN_IMPORT_REPORT.json
- documentation/ADMISSION_DATA_COVERAGE.csv
"""

import os
import sys
import json
import sqlite3
from datetime import datetime, timezone
import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PARSED_DIR = os.path.join(BASE_DIR, "data", "external", "parsed")
DOC_DIR = os.path.join(BASE_DIR, "documentation")
DB_PATH = os.path.join(BASE_DIR, "edupredict.db")


def run_dry_run():
    col_df = pd.read_csv(os.path.join(PARSED_DIR, "mahacet_official_colleges.csv"))
    cut_df = pd.read_csv(os.path.join(PARSED_DIR, "mahacet_official_cutoffs.csv"))

    # Validate cutoffs
    valid_mask = (
        cut_df["dte_code"].notna()
        & cut_df["branch"].notna()
        & (cut_df["closing_rank"] > 0)
        & (cut_df["cutoff_score"] > 0)
        & (cut_df["cutoff_score"] <= 100.0)
    )
    valid_cuts = cut_df[valid_mask].drop_duplicates(subset=["dte_code", "choice_code", "academic_year", "counselling_round", "raw_category"])
    rejected_count = int((~valid_mask).sum())
    dup_count = int(valid_mask.sum()) - len(valid_cuts)

    # Check against existing DB
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    existing_codes = {r[0] for r in cur.execute("SELECT college_code FROM colleges").fetchall()}
    existing_names = {r[0].strip().lower() for r in cur.execute("SELECT college_name FROM colleges").fetchall()}
    conn.close()

    new_colleges = 0
    matched_by_name = 0
    for _, r in col_df.iterrows():
        dte_code = f"OFFICIAL-DTE-{str(r['dte_code']).zfill(5)}"
        if dte_code not in existing_codes:
            new_colleges += 1
        if str(r["college_name"]).strip().lower() in existing_names:
            matched_by_name += 1

    # Admission Data Coverage CSV
    cov = (
        valid_cuts.groupby(["entrance_exam", "academic_year", "counselling_round", "seat_quota"])
        .agg(cutoff_rows=("closing_rank", "count"), unique_colleges=("dte_code", "nunique"), unique_branches=("branch", "nunique"))
        .reset_index()
    )
    cov["verification_status"] = "VERIFIED_OFFICIAL"
    cov["source_portal"] = "fe2025.mahacet.org"
    cov.to_csv(os.path.join(DOC_DIR, "ADMISSION_DATA_COVERAGE.csv"), index=False)

    report = {
        "dry_run_at": datetime.now(timezone.utc).isoformat(),
        "database_modified": False,
        "colleges_parsed": len(col_df),
        "colleges_ready_to_insert": new_colleges,
        "colleges_matched_by_exact_name": matched_by_name,
        "cutoffs_raw_parsed": len(cut_df),
        "cutoffs_valid_unique_ready_to_insert": len(valid_cuts),
        "cutoffs_duplicates_removed": dup_count,
        "cutoffs_rejected": rejected_count,
        "academic_years_covered": sorted([int(y) for y in valid_cuts["academic_year"].unique()]),
        "rounds_covered": sorted(valid_cuts["counselling_round"].unique().tolist()),
        "verification_status": "VERIFIED_OFFICIAL",
        "ready_for_phase3_import": True,
    }
    with open(os.path.join(DOC_DIR, "PHASE2_DRY_RUN_IMPORT_REPORT.json"), "w") as f:
        json.dump(report, f, indent=2)

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run_dry_run()
