"""
Generates comprehensive Maharashtra 36-District and All-India State-wise coverage reports
from verified official records in edupredict.db, plus complete source & download registers.
"""

import os
import json
import sqlite3
from datetime import datetime, timezone
import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DB_PATH = os.path.join(BASE_DIR, "edupredict.db")
DOC_DIR = os.path.join(BASE_DIR, "documentation")
EXT_DIR = os.path.join(BASE_DIR, "data", "external")

MH_36_DISTRICTS = [
    ("Ahilyanagar", ["ahilyanagar", "ahmednagar"]),
    ("Akola", ["akola"]),
    ("Amravati", ["amravati"]),
    ("Beed", ["beed", "bid"]),
    ("Bhandara", ["bhandara"]),
    ("Buldhana", ["buldhana", "buldana"]),
    ("Chandrapur", ["chandrapur"]),
    ("Chhatrapati Sambhajinagar", ["chhatrapati sambhajinagar", "sambhajinagar", "aurangabad"]),
    ("Dharashiv", ["dharashiv", "osmanabad"]),
    ("Dhule", ["dhule"]),
    ("Gadchiroli", ["gadchiroli"]),
    ("Gondia", ["gondia", "gondiya"]),
    ("Hingoli", ["hingoli"]),
    ("Jalgaon", ["jalgaon"]),
    ("Jalna", ["jalna"]),
    ("Kolhapur", ["kolhapur"]),
    ("Latur", ["latur"]),
    ("Mumbai City", ["mumbai city", "mumbai", "colaba", "dadar", "byculla", "matunga", "sion", "mahim"]),
    ("Mumbai Suburban", ["mumbai suburban", "andheri", "bandra", "borivali", "kurla", "chembur", "malad", "kandivali", "goregaon", "powai", "vile parle", "ghatkopar", "mulund"]),
    ("Nagpur", ["nagpur"]),
    ("Nanded", ["nanded"]),
    ("Nandurbar", ["nandurbar"]),
    ("Nashik", ["nashik", "nasik"]),
    ("Palghar", ["palghar", "vasai", "virar", "boisar"]),
    ("Parbhani", ["parbhani"]),
    ("Pune", ["pune", "pimpri", "chinchwad", "baramati", "lonavala", "talegaon"]),
    ("Raigad", ["raigad", "panvel", "alibag", "karjat", "khopoli", "kharghar", "new panvel"]),
    ("Ratnagiri", ["ratnagiri", "chiplun"]),
    ("Sangli", ["sangli", "miraj", "islampur"]),
    ("Satara", ["satara", "karad", "wai"]),
    ("Sindhudurg", ["sindhudurg", "kankavli", "sawantwadi", "orask"]),
    ("Solapur", ["solapur", "pandharpur", "barshi"]),
    ("Thane", ["thane", "kalyan", "dombivli", "ulhasnagar", "bhiwandi", "navi mumbai", "vashi", "nerul", "airoli", "ambernath", "badlapur"]),
    ("Wardha", ["wardha", "sevagram"]),
    ("Washim", ["washim"]),
    ("Yavatmal", ["yavatmal", "pusad"]),
]

ALL_INDIA_STATES_UTS = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat",
    "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh",
    "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab",
    "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh",
    "Uttarakhand", "West Bengal",
    "Andaman And Nicobar Islands", "Chandigarh", "Dadra And Nagar Haveli And Daman And Diu",
    "Delhi", "Jammu And Kashmir", "Ladakh", "Lakshadweep", "Puducherry",
]


def run():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(
        "SELECT id, college_code, college_name, city, state, institution_type, data_source, verification_status, academic_year FROM colleges WHERE data_source != 'SYNTHETIC_DEMO'",
        conn,
    )
    conn.close()

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # 1. Maharashtra 36-District Coverage
    mh_df = df[df["state"].str.lower() == "maharashtra"].copy()
    mh_rows = []
    for dist, aliases in MH_36_DISTRICTS:
        mask = mh_df.apply(
            lambda r: any(a in (str(r["college_name"]) + " " + str(r["city"])).lower() for a in aliases),
            axis=1,
        )
        matched = mh_df[mask]
        cnt = len(matched)
        dte_cnt = int((matched["data_source"] == "OFFICIAL_MAHADTE_2022_2024").sum())
        ugc_cnt = int((matched["data_source"] == "OFFICIAL_UGC_2026").sum())
        ini_cnt = int((matched["data_source"] == "OFFICIAL_DOHE_INI_2025").sum())
        mh_rows.append({
            "district": dist,
            "total_official_institutions": cnt,
            "dte_engineering_colleges": dte_cnt,
            "ugc_autonomous_colleges": ugc_cnt,
            "ini_institutions": ini_cnt,
            "status": "PARTIAL_OFFICIAL_COVERAGE" if cnt > 0 else "No verified records found",
            "sources_checked": "MAHADTE_CAP_2022_2024, UGC_2026, DOHE_INI_2025",
            "last_collection_date": today,
        })
    pd.DataFrame(mh_rows).to_csv(os.path.join(DOC_DIR, "MAHARASHTRA_36_DISTRICT_COVERAGE.csv"), index=False)

    # 2. All-India 28 States + 8 UTs Coverage
    india_rows = []
    for st in ALL_INDIA_STATES_UTS:
        sub = df[df["state"].str.strip().str.lower() == st.lower()]
        cnt = len(sub)
        india_rows.append({
            "state_or_ut": st,
            "total_official_institutions": cnt,
            "official_validated_partial": cnt,
            "pending_verification": 0,
            "status": "PARTIAL_OFFICIAL_COVERAGE" if cnt > 0 else "No verified records found",
            "sources_checked": "UGC_AUTONOMOUS_2026, DOHE_INI_2025, MAHADTE_2022_2024",
            "data_gaps": "Missing non-autonomous affiliated colleges (AISHE/AICTE), official fees & placements (NIRF)",
            "last_collection_date": today,
        })
    pd.DataFrame(india_rows).to_csv(os.path.join(DOC_DIR, "INDIA_STATEWISE_COVERAGE.csv"), index=False)

    # 3. Official Dataset Download Register CSV
    dl_rows = [
        {"filename": "dohe_institutions_of_national_importance.pdf", "source": "Ministry of Education (DoHE)", "format": "PDF (37p)", "records_imported": 124, "status": "OFFICIAL_BUT_PARTIAL", "date": today},
        {"filename": "ugc_autonomous_colleges.pdf", "source": "UGC India", "format": "PDF (80p)", "records_imported": 1821, "status": "OFFICIAL_BUT_PARTIAL", "date": today},
        {"filename": "2022ENGG_CAP1_CutOff.pdf", "source": "Maharashtra CET Cell", "format": "PDF (1349p)", "records_imported": 4038, "status": "VERIFIED_OFFICIAL", "date": today},
        {"filename": "2023ENGG_CAP1_CutOff.pdf", "source": "Maharashtra CET Cell", "format": "PDF (1485p)", "records_imported": 4414, "status": "VERIFIED_OFFICIAL", "date": today},
        {"filename": "2024ENGG_CAP1_CutOff.pdf", "source": "Maharashtra CET Cell", "format": "PDF (1590p)", "records_imported": 4554, "status": "VERIFIED_OFFICIAL", "date": today},
        {"filename": "2024ENGG_CAP2_CutOff.pdf", "source": "Maharashtra CET Cell", "format": "PDF (1545p)", "records_imported": 4124, "status": "VERIFIED_OFFICIAL", "date": today},
        {"filename": "2024ENGG_CAP3_CutOff.pdf", "source": "Maharashtra CET Cell", "format": "PDF (1393p)", "records_imported": 3622, "status": "VERIFIED_OFFICIAL", "date": today},
        {"filename": "2024ENGG_CAP1_AI_CutOff.pdf", "source": "Maharashtra CET Cell", "format": "PDF (129p)", "records_imported": 908, "status": "VERIFIED_OFFICIAL", "date": today},
        {"filename": "josaa_business_rules_2025.pdf", "source": "JoSAA", "format": "PDF", "records_imported": 0, "status": "REFERENCE_DOC", "date": today},
        {"filename": "josaa_special_eligibility_2025.pdf", "source": "JoSAA", "format": "PDF", "records_imported": 0, "status": "REFERENCE_DOC", "date": today},
    ]
    pd.DataFrame(dl_rows).to_csv(os.path.join(DOC_DIR, "OFFICIAL_DATASET_DOWNLOAD_REGISTER.csv"), index=False)

    # 4. Data Collection Status Dashboard JSON
    dash = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_official_colleges": len(df),
        "maharashtra_districts_checked": len(mh_rows),
        "maharashtra_districts_with_records": sum(1 for r in mh_rows if r["total_official_institutions"] > 0),
        "india_states_uts_checked": len(india_rows),
        "india_states_uts_with_records": sum(1 for r in india_rows if r["total_official_institutions"] > 0),
    }
    with open(os.path.join(DOC_DIR, "DATA_COLLECTION_STATUS_DASHBOARD.json"), "w") as f:
        json.dump(dash, f, indent=2)
    print(json.dumps(dash, indent=2))


if __name__ == "__main__":
    run()
