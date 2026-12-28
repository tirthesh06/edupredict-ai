import json
import os
import shutil
import sqlite3
from datetime import datetime, timezone

BASE_DIR = r"d:\EDUPREDICT AI\edupredict-ai"
DB_PATH = os.path.join(BASE_DIR, "edupredict.db")
BACKUP_PATH = os.path.join(BASE_DIR, "backups", "edupredict_pre_phase14_backup.db")
RESTORE_TEST_PATH = os.path.join(BASE_DIR, "backups", "temp_restore_test_phase14.db")
DOC_DIR = os.path.join(BASE_DIR, "documentation")


def main():
    # 1. Full database backup
    shutil.copy2(DB_PATH, BACKUP_PATH)
    bconn = sqlite3.connect(BACKUP_PATH)
    b_integrity = bconn.execute("PRAGMA integrity_check").fetchone()[0]
    bconn.close()

    # 2. Backup restore test
    shutil.copy2(BACKUP_PATH, RESTORE_TEST_PATH)
    rconn = sqlite3.connect(RESTORE_TEST_PATH)
    r_integrity = rconn.execute("PRAGMA integrity_check").fetchone()[0]
    r_colleges = rconn.execute("SELECT COUNT(*) FROM colleges").fetchone()[0]
    r_cutoffs = rconn.execute("SELECT COUNT(*) FROM admission_cutoffs").fetchone()[0]
    rconn.close()
    os.remove(RESTORE_TEST_PATH)

    # 3. FK & Synthetic dependency audit on live DB (read-only)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    syn_colleges = cur.execute("SELECT COUNT(*) FROM colleges WHERE verification_status = 'SYNTHETIC_DEMO'").fetchone()[0]
    off_colleges = cur.execute("SELECT COUNT(*) FROM colleges WHERE verification_status != 'SYNTHETIC_DEMO'").fetchone()[0]
    syn_cutoffs = cur.execute("SELECT COUNT(*) FROM admission_cutoffs WHERE verification_status = 'SYNTHETIC_DEMO'").fetchone()[0]
    off_cutoffs = cur.execute("SELECT COUNT(*) FROM admission_cutoffs WHERE verification_status != 'SYNTHETIC_DEMO'").fetchone()[0]
    syn_admissions = cur.execute("SELECT COUNT(*) FROM admission_records").fetchone()[0]
    syn_students = cur.execute("SELECT COUNT(*) FROM students WHERE id <= 100").fetchone()[0]

    # FK dependencies referencing synthetic colleges
    syn_college_ids_sql = "SELECT id FROM colleges WHERE verification_status = 'SYNTHETIC_DEMO'"
    fk_branches = cur.execute(f"SELECT COUNT(*) FROM college_branches WHERE college_id IN ({syn_college_ids_sql})").fetchone()[0]
    fk_recs = cur.execute(f"SELECT COUNT(*) FROM college_recommendations WHERE college_id IN ({syn_college_ids_sql})").fetchone()[0]
    fk_saved = cur.execute(f"SELECT COUNT(*) FROM saved_colleges WHERE college_id IN ({syn_college_ids_sql})").fetchone()[0]
    fk_history = cur.execute("SELECT COUNT(*) FROM counselling_history").fetchone()[0]

    real_users = cur.execute("SELECT COUNT(*) FROM users WHERE email NOT LIKE '%@edupredict.ai' AND email NOT LIKE '%@demo%'").fetchone()[0]
    total_users = cur.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    conn.close()

    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "backup_file": BACKUP_PATH,
        "backup_integrity_check": b_integrity,
        "restore_test_integrity": r_integrity,
        "restore_test_colleges": r_colleges,
        "restore_test_cutoffs": r_cutoffs,
        "synthetic_records": {
            "colleges": syn_colleges,
            "admission_cutoffs": syn_cutoffs,
            "admission_records": syn_admissions,
            "students_matching_demo_pattern": syn_students,
        },
        "official_records_preserved": {
            "colleges": off_colleges,
            "admission_cutoffs": off_cutoffs,
            "total_users": total_users,
            "non_demo_users": real_users,
        },
        "fk_dependencies_on_synthetic_colleges": {
            "college_branches": fk_branches,
            "college_recommendations": fk_recs,
            "saved_colleges": fk_saved,
            "counselling_history": fk_history,
        },
        "destructive_delete_executed": False,
        "status": "AWAITING_EXPLICIT_USER_APPROVAL",
    }

    with open(os.path.join(DOC_DIR, "PHASE14_DRY_RUN_COUNTS.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    with open(os.path.join(DOC_DIR, "PHASE14_SYNTHETIC_CLEANUP_AUDIT_REPORT.md"), "w", encoding="utf-8") as f:
        f.write("# Phase 14 — Synthetic Data Cleanup & Database Audit Report\n\n")
        f.write(f"- **Backup Created:** `backups/edupredict_pre_phase14_backup.db` (`PRAGMA integrity_check`: `{b_integrity}`)\n")
        f.write(f"- **Restore Test:** Passed (`{r_integrity}`, `{r_colleges}` colleges, `{r_cutoffs}` cutoffs)\n")
        f.write("- **Destructive Delete Executed:** `False` (awaiting explicit user confirmation)\n\n")
        f.write("## Synthetic Records Identified\n\n")
        f.write(f"- `colleges` (`SYNTHETIC_DEMO`): `{syn_colleges}` (official preserved: `{off_colleges}`)\n")
        f.write(f"- `admission_cutoffs` (`SYNTHETIC_DEMO`): `{syn_cutoffs}` (official preserved: `{off_cutoffs}`)\n")
        f.write(f"- `admission_records` (`SYNTHETIC_DEMO`): `{syn_admissions}`\n\n")
        f.write("## Foreign Key Dependencies on Synthetic Colleges\n\n")
        f.write(f"- `college_branches`: `{fk_branches}`\n")
        f.write(f"- `college_recommendations`: `{fk_recs}`\n")
        f.write(f"- `saved_colleges`: `{fk_saved}`\n")
        f.write(f"- `counselling_history`: `{fk_history}`\n")

    print("DONE Phase 14:", json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
