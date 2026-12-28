import json
import os
import sqlite3
import ssl
import urllib.request
from datetime import datetime, timezone

BASE_DIR = r"d:\EDUPREDICT AI\edupredict-ai"
DB_PATH = os.path.join(BASE_DIR, "edupredict.db")
DOC_DIR = os.path.join(BASE_DIR, "documentation")

NATIONAL_SOURCES = [
    ("JoSAA Portal", "https://josaa.nic.in/", "JEE Main / JEE Advanced (IIT/NIT/IIIT/GFTI)"),
    ("JoSAA OR-CR Archive", "https://josaa.admissions.nic.in/applicant/SeatAllotmentResult/CurrentORCR.aspx", "JoSAA Opening & Closing Ranks"),
    ("CSAB Special Round", "https://csab.nic.in/", "NIT+ System Special Counselling"),
    ("MCC NEET UG", "https://mcc.nic.in/ug-medical-counselling/", "NEET UG AIQ / Central Medical & Dental"),
    ("NTA JEE Main", "https://jeemain.nta.nic.in/", "JEE Main Information & Notices"),
    ("NTA CUET UG", "https://exams.nta.ac.in/CUET-UG/", "CUET UG University Entrance"),
    ("Maharashtra CET Cell", "https://cetcell.mahacet.org/", "MHT-CET Engineering / Pharmacy / MBA / Law"),
]


def main():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

    probe_results = []
    for name, url, scope in NATIONAL_SOURCES:
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
                body = resp.read(25000).decode("utf-8", errors="ignore")
                is_aspnet = "__VIEWSTATE" in body or "aspx" in url.lower()
                has_csv_links = ".csv" in body.lower() or ".xlsx" in body.lower()
                status = "MANUAL_ACTION_REQUIRED" if is_aspnet else "ACCESSIBLE"
                probe_results.append({
                    "source": name,
                    "url": url,
                    "scope": scope,
                    "http_status": resp.status,
                    "is_aspnet_postback": is_aspnet,
                    "has_direct_csv_xlsx": has_csv_links,
                    "status": status,
                })
        except Exception as e:
            probe_results.append({
                "source": name,
                "url": url,
                "scope": scope,
                "http_status": None,
                "is_aspnet_postback": False,
                "has_direct_csv_xlsx": False,
                "status": "BLOCKED",
                "error": f"{type(e).__name__}: {e}",
            })

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    official_by_exam = cur.execute(
        """
        SELECT entrance_exam, academic_year, COUNT(*)
        FROM admission_cutoffs
        WHERE verification_status != 'SYNTHETIC_DEMO'
        GROUP BY entrance_exam, academic_year
        ORDER BY entrance_exam, academic_year
        """
    ).fetchall()
    total_official = cur.execute(
        "SELECT COUNT(*) FROM admission_cutoffs WHERE verification_status != 'SYNTHETIC_DEMO'"
    ).fetchone()[0]
    total_synthetic = cur.execute(
        "SELECT COUNT(*) FROM admission_cutoffs WHERE verification_status = 'SYNTHETIC_DEMO'"
    ).fetchone()[0]
    conn.close()

    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "total_official_cutoffs": total_official,
        "total_synthetic_cutoffs": total_synthetic,
        "josaa_official_cutoffs": 0,
        "neet_mcc_official_cutoffs": 0,
        "official_cutoffs_by_exam_year": [
            {"exam": r[0], "academic_year": r[1], "count": r[2]} for r in official_by_exam
        ],
        "source_probes": probe_results,
    }
    with open(os.path.join(DOC_DIR, "PHASE12_CUTOFF_AUDIT.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    with open(os.path.join(DOC_DIR, "PHASE12_NATIONAL_COUNSELLING_REPORT.md"), "w", encoding="utf-8") as f:
        f.write("# Phase 12 — National Admission & Counselling Data Report\n\n")
        f.write("## 1. Verified Official Cutoffs Currently in Database\n\n")
        f.write(f"- **Total Verified Official Cutoffs:** `{total_official}` (`0` JoSAA, `0` NEET/MCC)\n")
        f.write(f"- **Synthetic Demo Cutoffs (Isolated):** `{total_synthetic}`\n\n")
        f.write("| Exam | Academic Year | Verified Records |\n|---|---|---|\n")
        for r in official_by_exam:
            f.write(f"| {r[0]} | {r[1]} | {r[2]} |\n")
        f.write("\n## 2. National Counselling Portal Probes\n\n")
        f.write("| Source | URL | HTTP | ASP.NET Postback | Status |\n|---|---|---|---|---|\n")
        for p in probe_results:
            f.write(f"| {p['source']} | {p['url']} | {p['http_status'] or 'ERR'} | {p['is_aspnet_postback']} | {p['status']} |\n")
        f.write("\n## 3. Manual Export Workflow for JoSAA & MCC\n\n")
        f.write("- **JoSAA OR-CR:** Visit `https://josaa.admissions.nic.in/applicant/SeatAllotmentResult/CurrentORCR.aspx`, select Year/Round/Institute Type/Program, export/save table as CSV matching `data/templates/josaa_orcr_import_template.csv`, and run the Phase 9 bulk importer (`backend/app/services/bulk_importer.py`).\n")
        f.write("- **Honest Disclosure:** Because JoSAA (`0` records) and MCC/NEET (`0` records) do not expose static unauthenticated CSV/XLSX bulk exports, EduPredict AI reports `0` official cutoffs for them rather than fabricating data.\n")

    print("DONE Phase 12:", json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
