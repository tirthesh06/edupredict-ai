"""
Part 6: Safe Synthetic Data Inventory, Backup Verification & Cleanup Dry-Run.
Does NOT delete any records from edupredict.db.
"""

import os
import json
import shutil
import sqlite3
from datetime import datetime, timezone
import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DB_PATH = os.path.join(BASE_DIR, "edupredict.db")
BACKUP_PATH = os.path.join(BASE_DIR, "backups", "edupredict_pre_cleanup_backup.db")
ARCHIVE_DIR = os.path.join(BASE_DIR, "data", "archive_synthetic")
DOC_DIR = os.path.join(BASE_DIR, "documentation")
os.makedirs(ARCHIVE_DIR, exist_ok=True)


def run_dry_run():
    shutil.copy2(DB_PATH, BACKUP_PATH)
    b_conn = sqlite3.connect(BACKUP_PATH)
    integrity = b_conn.execute("PRAGMA integrity_check").fetchone()[0]
    b_conn.close()

    conn = sqlite3.connect(DB_PATH)
    # Export synthetic records to archive
    syn_cols = pd.read_sql_query("SELECT * FROM colleges WHERE data_source = 'SYNTHETIC_DEMO'", conn)
    syn_cuts = pd.read_sql_query("SELECT * FROM admission_cutoffs WHERE data_source = 'SYNTHETIC_DEMO'", conn)
    syn_adm = pd.read_sql_query("SELECT * FROM admission_records WHERE data_source = 'SYNTHETIC_DEMO'", conn)
    syn_stu = pd.read_sql_query("SELECT * FROM students WHERE data_source = 'SYNTHETIC_DEMO'", conn)

    syn_cols.to_csv(os.path.join(ARCHIVE_DIR, "db_export_synthetic_colleges.csv"), index=False)
    syn_cuts.to_csv(os.path.join(ARCHIVE_DIR, "db_export_synthetic_cutoffs.csv"), index=False)
    syn_adm.to_csv(os.path.join(ARCHIVE_DIR, "db_export_synthetic_admissions.csv"), index=False)
    syn_stu.to_csv(os.path.join(ARCHIVE_DIR, "db_export_synthetic_students.csv"), index=False)

    official_cols_count = conn.execute("SELECT COUNT(*) FROM colleges WHERE data_source != 'SYNTHETIC_DEMO'").fetchone()[0]
    official_cuts_count = conn.execute("SELECT COUNT(*) FROM admission_cutoffs WHERE data_source != 'SYNTHETIC_DEMO'").fetchone()[0]
    real_users_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    conn.close()

    dry_run = {
        "dry_run_at": datetime.now(timezone.utc).isoformat(),
        "database_modified": False,
        "backup_file": "backups/edupredict_pre_cleanup_backup.db",
        "backup_integrity_check": integrity,
        "synthetic_records_marked_for_removal": {
            "colleges": len(syn_cols),
            "admission_cutoffs": len(syn_cuts),
            "admission_records": len(syn_adm),
            "students": len(syn_stu),
        },
        "official_and_user_records_preserved": {
            "official_colleges": official_cols_count,
            "official_cutoffs": official_cuts_count,
            "registered_users": real_users_count,
        },
        "confirmation_required_for_destructive_cleanup": True,
    }
    with open(os.path.join(DOC_DIR, "DATABASE_CLEANUP_DRY_RUN.json"), "w") as f:
        json.dump(dry_run, f, indent=2)
    print(json.dumps(dry_run, indent=2))


if __name__ == "__main__":
    run_dry_run()
