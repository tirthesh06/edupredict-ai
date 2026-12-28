"""
Phase 6: Backup Restore Verification & Foreign Key Dependency Audit.
Does NOT modify edupredict.db.
"""

import os
import json
import shutil
import sqlite3
from datetime import datetime, timezone

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DB_PATH = os.path.join(BASE_DIR, "edupredict.db")
BACKUP_PATH = os.path.join(BASE_DIR, "backups", "edupredict_pre_cleanup_backup.db")
TEMP_RESTORE = os.path.join(BASE_DIR, "backups", "temp_restore_verify.db")
DOC_DIR = os.path.join(BASE_DIR, "documentation")


def run_audit():
    assert os.path.exists(BACKUP_PATH), f"Backup missing: {BACKUP_PATH}"
    shutil.copy2(BACKUP_PATH, TEMP_RESTORE)

    r_conn = sqlite3.connect(TEMP_RESTORE)
    integrity = r_conn.execute("PRAGMA integrity_check").fetchone()[0]
    tables = [r[0] for r in r_conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
    restored_counts = {t: r_conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in tables}
    r_conn.close()
    os.remove(TEMP_RESTORE)

    p_conn = sqlite3.connect(DB_PATH)
    # Check FK dependencies of synthetic colleges & students
    syn_col_ids = [r[0] for r in p_conn.execute("SELECT id FROM colleges WHERE data_source='SYNTHETIC_DEMO'").fetchall()]
    syn_stu_ids = [r[0] for r in p_conn.execute("SELECT id FROM students WHERE data_source='SYNTHETIC_DEMO'").fetchall()]

    fk_saved = p_conn.execute(f"SELECT COUNT(*) FROM saved_colleges WHERE college_id IN ({','.join(map(str, syn_col_ids)) or '0'})").fetchone()[0]
    fk_recs = p_conn.execute(f"SELECT COUNT(*) FROM college_recommendations WHERE college_id IN ({','.join(map(str, syn_col_ids)) or '0'})").fetchone()[0]
    fk_branches = p_conn.execute(f"SELECT COUNT(*) FROM college_branches WHERE college_id IN ({','.join(map(str, syn_col_ids)) or '0'})").fetchone()[0]
    fk_counselling = p_conn.execute(f"SELECT COUNT(*) FROM counselling_history WHERE student_id IN ({','.join(map(str, syn_stu_ids)) or '0'})").fetchone()[0]
    fk_preds = p_conn.execute(f"SELECT COUNT(*) FROM prediction_history WHERE student_id IN ({','.join(map(str, syn_stu_ids)) or '0'})").fetchone()[0]
    real_users = p_conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    official_cols = p_conn.execute("SELECT COUNT(*) FROM colleges WHERE data_source!='SYNTHETIC_DEMO'").fetchone()[0]
    official_cuts = p_conn.execute("SELECT COUNT(*) FROM admission_cutoffs WHERE data_source!='SYNTHETIC_DEMO'").fetchone()[0]
    p_conn.close()

    res = {
        "audited_at": datetime.now(timezone.utc).isoformat(),
        "backup_exists": True,
        "temp_restore_integrity": integrity,
        "tables_verified": len(tables),
        "restored_colleges_count": restored_counts.get("colleges", 0),
        "restored_cutoffs_count": restored_counts.get("admission_cutoffs", 0),
        "fk_dependencies_on_synthetic": {
            "saved_colleges_referencing_synthetic": fk_saved,
            "college_recommendations_referencing_synthetic": fk_recs,
            "college_branches_referencing_synthetic": fk_branches,
            "counselling_history_referencing_synthetic": fk_counselling,
            "prediction_history_referencing_synthetic": fk_preds,
        },
        "preserved_counts": {
            "official_colleges": official_cols,
            "official_cutoffs": official_cuts,
            "registered_users": real_users,
        },
    }
    print(json.dumps(res, indent=2))
    return res


if __name__ == "__main__":
    run_audit()
