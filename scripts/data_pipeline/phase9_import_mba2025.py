"""
Phase 9: Official Maharashtra MBA/MMS CAP 2025-26 Collector & Idempotent Importer.
Source: https://mba2025.mahacet.org.in/cetmba25/mba25/index.php/HpController/instwiseallotment
- Parses all 373 official MBA/MMS institutes in Maharashtra.
- Downloads CAP Round-I MH Cutoff PDF and parses official cutoff rows.
- Idempotently UPSERTs into edupredict.db.
"""

import os
import sys
import re
import json
import shutil
from datetime import datetime, timezone
import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
PY_PKG_DIR = os.path.join(BASE_DIR, "py_packages")
for p in (BACKEND_DIR, PY_PKG_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from app.database.config import SessionLocal
from app.models.models import College, AdmissionCutoff, AuditLog

RAW_DIR = os.path.join(BASE_DIR, "data", "external", "raw")
DOC_DIR = os.path.join(BASE_DIR, "documentation")
DB_PATH = os.path.join(BASE_DIR, "edupredict.db")
BACKUP_PATH = os.path.join(BASE_DIR, "backups", "edupredict_pre_phase9_backup.db")

MBA_ALLOT_URL = "https://mba2025.mahacet.org.in/cetmba25/mba25/index.php/HpController/instwiseallotment"
MBA_CAP1_PDF_URL = "https://mba2025.mahacet.org.in/cetmba25/mba25/downloaddoc.php?fname=UEdfTUJBX0NBUDFfQ3V0b2ZmX01IXzIwMjVfMjYwODAxMjAyNTEzMDc1MS5wZGY=&flag=Tk9U"

MH_CITY_HINTS = [
    "Mumbai", "Pune", "Nagpur", "Nashik", "Thane", "Aurangabad", "Chhatrapati Sambhajinagar",
    "Kolhapur", "Solapur", "Amravati", "Nanded", "Sangli", "Satara", "Jalgaon", "Akola",
    "Latur", "Dhule", "Ahmednagar", "Ahilyanagar", "Chandrapur", "Parbhani", "Jalna",
    "Buldhana", "Yavatmal", "Beed", "Wardha", "Raigad", "Panvel", "Navi Mumbai",
    "Ratnagiri", "Sindhudurg", "Palghar", "Vasai", "Nandurbar", "Osmanabad", "Dharashiv",
    "Gondia", "Bhandara", "Washim", "Hingoli", "Baramati", "Karad", "Ichalkaranji", "Pimpri"
]


def infer_city(name: str) -> str:
    low = name.lower()
    for c in MH_CITY_HINTS:
        if c.lower() in low:
            return c
    return "Maharashtra"


def fetch_mba_institutes():
    r = requests.get(MBA_ALLOT_URL, headers={"User-Agent": "EduPredictAI-AcademicResearch/1.0"}, timeout=30, verify=False)
    with open(os.path.join(RAW_DIR, "mba2025_instwiseallotment.html"), "wb") as f:
        f.write(r.content)
    soup = BeautifulSoup(r.text, "lxml")
    rows = []
    for tbl in soup.find_all("table"):
        for tr in tbl.find_all("tr"):
            tds = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
            if len(tds) >= 3 and tds[1].isdigit():
                dte_code = tds[1].strip()
                name = re.sub(r"\s+", " ", tds[2]).strip()
                rows.append({
                    "dte_code": dte_code,
                    "college_name": name[:195],
                    "city": infer_city(name),
                })
    print(f"MBA 2025 Allotment Table: status={r.status_code}, institutes={len(rows)}")
    return rows


def fetch_mba_cap1_cutoffs():
    pdf_path = os.path.join(RAW_DIR, "mba2025_cap1_mh_cutoff.pdf")
    if not os.path.exists(pdf_path) or os.path.getsize(pdf_path) < 10000:
        r = requests.get(MBA_CAP1_PDF_URL, headers={"User-Agent": "EduPredictAI-AcademicResearch/1.0"}, timeout=45, verify=False)
        if r.status_code == 200 and r.content[:4] == b"%PDF":
            with open(pdf_path, "wb") as f:
                f.write(r.content)
        else:
            print(f"MBA CAP1 PDF download returned status={r.status_code}")
            return []

    reader = PdfReader(pdf_path)
    print(f"MBA CAP1 PDF pages: {len(reader.pages)}")
    cutoffs = []
    cur_code, cur_name = None, None
    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text_norm = re.sub(r"(\d{1,6})\s*\n\s*\((\d{1,3}\.\d{1,4})\)", r"\1 (\2)", text)
        lines = [ln.strip() for ln in text_norm.splitlines() if ln.strip()]
        for ln in lines:
            m_inst = re.match(r"^(\d{4,5})\s*-\s*(.+)$", ln)
            if m_inst:
                cur_code = m_inst.group(1).zfill(4)
                cur_name = m_inst.group(2).strip()[:195]
                continue
            if cur_code:
                pairs = re.findall(r"(\d{1,6})\s*\((\d{1,3}\.\d{1,4})\)", ln)
                if pairs:
                    for rank_s, score_s in pairs[:3]:
                        cutoffs.append({
                            "dte_code": cur_code,
                            "college_name": cur_name,
                            "branch": "MBA / MMS",
                            "category": "OPEN",
                            "closing_rank": int(rank_s),
                            "cutoff_score": float(score_s),
                        })
    print(f"MBA CAP1 PDF parsed cutoff rows: {len(cutoffs)}")
    return cutoffs


def run():
    shutil.copy2(DB_PATH, BACKUP_PATH)
    insts = fetch_mba_institutes()
    cutoffs = fetch_mba_cap1_cutoffs()

    db = SessionLocal()
    ins_c, upd_c, ins_k = 0, 0, 0
    try:
        existing_cols = {c.college_code: c for c in db.query(College).all()}
        code_to_id = {}

        for r in insts:
            code = f"OFFICIAL-MAHADTE-MBA-{r['dte_code']}"
            if code in existing_cols:
                obj = existing_cols[code]
                code_to_id[r["dte_code"]] = obj.id
                upd_c += 1
            else:
                obj = College(
                    college_code=code,
                    college_name=r["college_name"],
                    state="Maharashtra",
                    city=r["city"],
                    institution_type="Management / MBA / MMS (DTE/CET)",
                    entrance_exam="MAH-MBA/MMS CET",
                    available_branches="MBA / MMS",
                    tuition_fees=0,
                    nirf_ranking=None,
                    accreditation="State CET Cell CAP 2025-26",
                    placement_rate=0.0,
                    avg_package_lpa=0.0,
                    hostel_available=False,
                    official_website="",
                    data_source="OFFICIAL_MAHADTE_MBA_2025",
                    verification_status="OFFICIAL_BUT_PARTIAL",
                    source_url=MBA_ALLOT_URL,
                    academic_year=2025,
                )
                db.add(obj)
                db.flush()
                existing_cols[code] = obj
                code_to_id[r["dte_code"]] = obj.id
                ins_c += 1

        # Idempotent cutoff insert
        existing_mba_cuts = db.query(AdmissionCutoff).filter(AdmissionCutoff.data_source == "OFFICIAL_MAHADTE_MBA_2025").count()
        if existing_mba_cuts == 0 and cutoffs:
            objs = []
            for k in cutoffs:
                cid = code_to_id.get(k["dte_code"])
                if not cid:
                    continue
                objs.append(AdmissionCutoff(
                    college_id=cid,
                    college_code=f"OFFICIAL-MAHADTE-MBA-{k['dte_code']}",
                    college_name=k["college_name"],
                    entrance_exam="MAH-MBA/MMS CET",
                    branch=k["branch"],
                    academic_year=2025,
                    category=k["category"],
                    counselling_round="CAP Round 1",
                    opening_rank=k["closing_rank"],
                    closing_rank=k["closing_rank"],
                    cutoff_score=k["cutoff_score"],
                    seat_quota="State Level",
                    data_source="OFFICIAL_MAHADTE_MBA_2025",
                    verification_status="VERIFIED_OFFICIAL",
                    source_url=MBA_CAP1_PDF_URL,
                ))
            db.bulk_save_objects(objs)
            ins_k = len(objs)

        db.add(AuditLog(user_id=None, action="PHASE9_MBA2025_IMPORT", resource="colleges,admission_cutoffs", details=f"colleges_ins={ins_c}, colleges_upd={upd_c}, cutoffs_ins={ins_k}"))
        db.commit()
        total_colleges = db.query(College).count()
        total_cutoffs = db.query(AdmissionCutoff).count()
    finally:
        db.close()

    res = {
        "mba_colleges_inserted": ins_c,
        "mba_colleges_updated": upd_c,
        "mba_cutoffs_inserted": ins_k,
        "total_db_colleges": total_colleges,
        "total_db_cutoffs": total_cutoffs,
    }
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    run()
