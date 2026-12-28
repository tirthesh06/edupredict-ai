import json
import os
import sqlite3
from datetime import datetime, timezone

BASE_DIR = r"d:\EDUPREDICT AI\edupredict-ai"
DB_PATH = os.path.join(BASE_DIR, "edupredict.db")
DOC_DIR = os.path.join(BASE_DIR, "documentation")
EXT_DIR = os.path.join(BASE_DIR, "data", "external")

OFFICIAL_SCHOLARSHIPS = [
    {
        "name": "National Scholarship Portal (NSP) — Central Sector Scheme of Scholarships",
        "authority": "Ministry of Education, Government of India",
        "scope": "Central Government",
        "eligibility": "Top 20th percentile in Class 12 board exams; family income <= Rs. 4.5 Lakh/annum",
        "official_url": "https://scholarships.gov.in/",
        "status": "VERIFIED_OFFICIAL",
    },
    {
        "name": "MahaDBT — Rajarshi Chhatrapati Shahu Maharaj Shikshan Shulkh Shishyavritti Scheme (EBC)",
        "authority": "Directorate of Technical Education / Higher Education, Government of Maharashtra",
        "scope": "Maharashtra State",
        "eligibility": "Maharashtra domicile admitted via CAP; family income <= Rs. 8 Lakh/annum",
        "official_url": "https://mahadbt.maharashtra.gov.in/",
        "status": "VERIFIED_OFFICIAL",
    },
    {
        "name": "MahaDBT — Post-Matric Scholarship to SC / ST / OBC / VJNT / SBC Students",
        "authority": "Social Justice & Tribal Development Dept, Government of Maharashtra",
        "scope": "Maharashtra State",
        "eligibility": "Maharashtra domicile belonging to eligible reserved categories",
        "official_url": "https://mahadbt.maharashtra.gov.in/",
        "status": "VERIFIED_OFFICIAL",
    },
    {
        "name": "AICTE Pragati Scholarship Scheme for Girl Students",
        "authority": "All India Council for Technical Education (AICTE)",
        "scope": "Central Government (Technical)",
        "eligibility": "Girl students admitted to 1st year AICTE-approved Degree/Diploma; income <= Rs. 8 Lakh",
        "official_url": "https://www.aicte-india.org/schemes/students-development-schemes/Pragati",
        "status": "VERIFIED_OFFICIAL",
    },
    {
        "name": "AICTE Saksham Scholarship Scheme for Specially Abled Students",
        "authority": "All India Council for Technical Education (AICTE)",
        "scope": "Central Government (Technical)",
        "eligibility": "Specially-abled students (>=40% disability) in AICTE-approved institutions",
        "official_url": "https://www.aicte-india.org/schemes/students-development-schemes/Saksham",
        "status": "VERIFIED_OFFICIAL",
    },
]


def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    official_total = cur.execute(
        "SELECT COUNT(*) FROM colleges WHERE verification_status != 'SYNTHETIC_DEMO'"
    ).fetchone()[0]
    official_with_nirf = cur.execute(
        "SELECT COUNT(*) FROM colleges WHERE verification_status != 'SYNTHETIC_DEMO' AND nirf_ranking IS NOT NULL"
    ).fetchone()[0]
    official_with_fees = cur.execute(
        "SELECT COUNT(*) FROM colleges WHERE verification_status != 'SYNTHETIC_DEMO' AND tuition_fees > 0"
    ).fetchone()[0]
    official_with_placement = cur.execute(
        "SELECT COUNT(*) FROM colleges WHERE verification_status != 'SYNTHETIC_DEMO' AND (COALESCE(placement_rate, 0) > 0 OR COALESCE(avg_package_lpa, 0) > 0)"
    ).fetchone()[0]
    conn.close()

    with open(os.path.join(EXT_DIR, "official_scholarships_reference.json"), "w", encoding="utf-8") as f:
        json.dump(OFFICIAL_SCHOLARSHIPS, f, indent=2)

    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "official_colleges_total": official_total,
        "official_with_nirf_2024_rank": official_with_nirf,
        "official_with_published_tuition_fees": official_with_fees,
        "official_with_published_placements": official_with_placement,
        "official_scholarships_cataloged": len(OFFICIAL_SCHOLARSHIPS),
    }
    with open(os.path.join(DOC_DIR, "PHASE13_METRICS.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    with open(os.path.join(DOC_DIR, "PHASE13_FEES_NIRF_PLACEMENTS_SCHOLARSHIPS_REPORT.md"), "w", encoding="utf-8") as f:
        f.write("# Phase 13 — Fees, NIRF, Placements & Scholarships Report\n\n")
        f.write("## 1. Official Data Availability (Strict No-Fabrication Policy)\n\n")
        f.write(f"- **Official Institutions Total:** `{official_total}`\n")
        f.write(f"- **Official Institutions with NIRF 2024 Rank:** `{official_with_nirf}` (imported from `https://www.nirfindia.org/Rankings/2024/`)\n")
        f.write(f"- **Official Institutions with Published Tuition Fees:** `{official_with_fees}` (missing values displayed as `Not Published`)\n")
        f.write(f"- **Official Institutions with Published Placements:** `{official_with_placement}` (missing values displayed as `Not Published`)\n\n")
        f.write("## 2. Verified Official Scholarship Portals\n\n")
        f.write("| Scheme | Authority | Official URL |\n|---|---|---|\n")
        for s in OFFICIAL_SCHOLARSHIPS:
            f.write(f"| {s['name']} | {s['authority']} | {s['official_url']} |\n")

    print("DONE Phase 13:", json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
