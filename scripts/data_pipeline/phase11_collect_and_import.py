import csv
import hashlib
import json
import os
import re
import sqlite3
import ssl
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser

BASE_DIR = r"d:\EDUPREDICT AI\edupredict-ai"
DB_PATH = os.path.join(BASE_DIR, "edupredict.db")
RAW_DIR = os.path.join(BASE_DIR, "data", "external", "raw", "nirf_2024")
DOC_DIR = os.path.join(BASE_DIR, "documentation")
os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(DOC_DIR, exist_ok=True)

NIRF_SOURCES = [
    ("Overall", "Overall", "https://www.nirfindia.org/Rankings/2024/OverallRanking.html"),
    ("Engineering", "Engineering", "https://www.nirfindia.org/Rankings/2024/EngineeringRanking.html"),
    ("Medical", "Medical", "https://www.nirfindia.org/Rankings/2024/MedicalRanking.html"),
    ("Dental", "Dental", "https://www.nirfindia.org/Rankings/2024/DentalRanking.html"),
    ("Pharmacy", "Pharmacy", "https://www.nirfindia.org/Rankings/2024/PharmacyRanking.html"),
    ("Law", "Law", "https://www.nirfindia.org/Rankings/2024/LawRanking.html"),
    ("Management", "Management", "https://www.nirfindia.org/Rankings/2024/ManagementRanking.html"),
    ("Architecture", "Architecture", "https://www.nirfindia.org/Rankings/2024/ArchitectureRanking.html"),
    ("Agriculture", "Agriculture", "https://www.nirfindia.org/Rankings/2024/AgricultureRanking.html"),
    ("University", "University", "https://www.nirfindia.org/Rankings/2024/UniversityRanking.html"),
    ("College", "Arts, Science & Commerce", "https://www.nirfindia.org/Rankings/2024/CollegeRanking.html"),
]

STATE_NORMALIZATION = {
    "Maharastra": "Maharashtra",
    "Kerala Apj Abdul Kalam Technological University, Thiruvananthapuram.": "Kerala",
    "Rajasthan Bikaner Technical University, Bikaner.": "Rajasthan",
    "- Pondicherry": "Puducherry",
    "Pondicherry": "Puducherry",
    "Chhatisgarh": "Chhattisgarh",
    "Uttrakhand": "Uttarakhand",
    "Jammu & Kashmir": "Jammu and Kashmir",
    "Orissa": "Odisha",
    "New Delhi": "Delhi",
    "Delhi NCR": "Delhi",
    "Andaman & Nicobar Islands": "Andaman and Nicobar Islands",
    "Dadra & Nagar Haveli": "Dadra and Nagar Haveli and Daman and Diu",
    "Daman & Diu": "Dadra and Nagar Haveli and Daman and Diu",
}

ALL_28_STATES_8_UTS = [
    ("Andhra Pradesh", "State"),
    ("Arunachal Pradesh", "State"),
    ("Assam", "State"),
    ("Bihar", "State"),
    ("Chhattisgarh", "State"),
    ("Goa", "State"),
    ("Gujarat", "State"),
    ("Haryana", "State"),
    ("Himachal Pradesh", "State"),
    ("Jharkhand", "State"),
    ("Karnataka", "State"),
    ("Kerala", "State"),
    ("Madhya Pradesh", "State"),
    ("Maharashtra", "State"),
    ("Manipur", "State"),
    ("Meghalaya", "State"),
    ("Mizoram", "State"),
    ("Nagaland", "State"),
    ("Odisha", "State"),
    ("Punjab", "State"),
    ("Rajasthan", "State"),
    ("Sikkim", "State"),
    ("Tamil Nadu", "State"),
    ("Telangana", "State"),
    ("Tripura", "State"),
    ("Uttar Pradesh", "State"),
    ("Uttarakhand", "State"),
    ("West Bengal", "State"),
    ("Andaman and Nicobar Islands", "Union Territory"),
    ("Chandigarh", "Union Territory"),
    ("Dadra and Nagar Haveli and Daman and Diu", "Union Territory"),
    ("Delhi", "Union Territory"),
    ("Jammu and Kashmir", "Union Territory"),
    ("Ladakh", "Union Territory"),
    ("Lakshadweep", "Union Territory"),
    ("Puducherry", "Union Territory"),
]


class NIRFTableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_table = False
        self.in_row = False
        self.in_cell = False
        self.rows = []
        self.current_row = []
        self.current_cell = []
        self.table_depth = 0

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if tag == "table":
            if "tbl_overall" in attrs_dict.get("id", "") or self.table_depth == 0:
                self.in_table = True
            self.table_depth += 1
        elif self.in_table and tag == "tr" and self.table_depth == 1:
            self.in_row = True
            self.current_row = []
        elif self.in_row and tag in ("td", "th") and self.table_depth == 1:
            self.in_cell = True
            self.current_cell = []

    def handle_endtag(self, tag):
        if tag == "table":
            self.table_depth = max(0, self.table_depth - 1)
            if self.table_depth == 0:
                self.in_table = False
        elif self.in_row and tag in ("td", "th") and self.table_depth == 1:
            self.in_cell = False
            text = re.sub(r"\s+", " ", "".join(self.current_cell)).strip()
            self.current_row.append(text)
        elif self.in_row and tag == "tr" and self.table_depth == 1:
            self.in_row = False
            if len(self.current_row) >= 5:
                self.rows.append(self.current_row)

    def handle_data(self, data):
        if self.in_cell and self.table_depth == 1:
            self.current_cell.append(data)


def norm_name(s: str) -> str:
    s = re.sub(r"More Details.*$", "", s, flags=re.I)
    s = re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
    return s


def norm_state(s: str) -> str:
    s = re.sub(r"\s+", " ", (s or "")).strip()
    return STATE_NORMALIZATION.get(s, s)


def main():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Step 1: Normalize existing dirty state names
    norm_updates = 0
    for old_s, new_s in STATE_NORMALIZATION.items():
        res = cur.execute(
            "UPDATE colleges SET state = ? WHERE state = ? AND verification_status != 'SYNTHETIC_DEMO'",
            (new_s, old_s),
        )
        norm_updates += res.rowcount
    conn.commit()
    print(f"Normalized {norm_updates} existing college state names.")

    # Step 2: Download & parse NIRF 2024 tables
    source_results = []
    parsed_records = []
    seen_nirf = set()

    for cat_key, inst_type, url in NIRF_SOURCES:
        raw_path = os.path.join(RAW_DIR, f"nirf_2024_{cat_key.lower()}.html")
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
                html_bytes = resp.read()
                status = resp.status
            with open(raw_path, "wb") as f:
                f.write(html_bytes)
            sha256 = hashlib.sha256(html_bytes).hexdigest()
            html_text = html_bytes.decode("utf-8", errors="ignore")
            parser = NIRFTableParser()
            parser.feed(html_text)
            rows_parsed = 0
            for row in parser.rows:
                # Expected NIRF row: [Institute ID, Name, City, State, Score, Rank]
                inst_id = row[0].strip()
                if not inst_id.startswith("IR-"):
                    continue
                raw_name = re.sub(r"More Details.*$", "", row[1]).strip()
                city = row[2].strip()
                state = norm_state(row[3])
                try:
                    rank_val = int(re.sub(r"[^0-9]", "", row[-1]))
                except Exception:
                    rank_val = None
                rows_parsed += 1
                key = (inst_id, cat_key)
                if key not in seen_nirf:
                    seen_nirf.add(key)
                    parsed_records.append({
                        "nirf_id": inst_id,
                        "college_name": raw_name,
                        "city": city,
                        "state": state,
                        "institution_type": inst_type,
                        "nirf_ranking": rank_val,
                        "category": cat_key,
                        "source_url": url,
                        "raw_file": os.path.basename(raw_path),
                    })
            source_results.append({
                "source": f"NIRF 2024 {cat_key}",
                "url": url,
                "status": "IMPORTED" if rows_parsed > 0 else "PARSED",
                "http_status": status,
                "sha256": sha256,
                "rows_parsed": rows_parsed,
            })
            print(f"NIRF {cat_key}: HTTP {status}, parsed {rows_parsed} rows")
        except Exception as e:
            source_results.append({
                "source": f"NIRF 2024 {cat_key}",
                "url": url,
                "status": "BLOCKED",
                "http_status": None,
                "sha256": None,
                "rows_parsed": 0,
                "error": str(e),
            })
            print(f"NIRF {cat_key}: ERROR {e}")

    # Deduplicate parsed NIRF records across categories (preferring specific category over Overall)
    by_name_state = {}
    for rec in parsed_records:
        k = (norm_name(rec["college_name"]), rec["state"].lower())
        if k not in by_name_state:
            by_name_state[k] = rec
        else:
            # Prefer non-Overall category and lowest rank
            existing = by_name_state[k]
            if existing["category"] == "Overall" and rec["category"] != "Overall":
                if existing["nirf_ranking"] and (not rec["nirf_ranking"] or existing["nirf_ranking"] < rec["nirf_ranking"]):
                    rec["nirf_ranking"] = existing["nirf_ranking"]
                by_name_state[k] = rec

    unique_nirf = list(by_name_state.values())
    print(f"Total parsed NIRF rows: {len(parsed_records)}, unique institutions: {len(unique_nirf)}")

    # Build lookup of existing official colleges
    existing_rows = cur.execute(
        "SELECT id, college_code, college_name, state, nirf_ranking FROM colleges WHERE verification_status != 'SYNTHETIC_DEMO'"
    ).fetchall()
    code_map = {r[1]: r[0] for r in existing_rows if r[1]}
    name_state_map = {(norm_name(r[2]), (r[3] or "").lower()): r[0] for r in existing_rows}

    inserted = 0
    updated = 0
    for rec in unique_nirf:
        cid = code_map.get(rec["nirf_id"]) or name_state_map.get((norm_name(rec["college_name"]), rec["state"].lower()))
        if cid:
            cur.execute(
                """
                UPDATE colleges
                SET nirf_ranking = COALESCE(?, nirf_ranking),
                    city = CASE WHEN city IS NULL OR city = '' THEN ? ELSE city END
                WHERE id = ?
                """,
                (rec["nirf_ranking"], rec["city"], cid),
            )
            updated += 1
        else:
            cur.execute(
                """
                INSERT INTO colleges (
                    college_name, college_code, state, city, institution_type,
                    entrance_exam, available_branches, tuition_fees, nirf_ranking,
                    data_source, academic_year, verification_status, source_url
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec["college_name"],
                    rec["nirf_id"],
                    rec["state"],
                    rec["city"],
                    rec["institution_type"],
                    "CUET / JEE / NEET / National",
                    "Not Published",
                    0,
                    rec["nirf_ranking"],
                    "OFFICIAL_NIRF_2024",
                    2024,
                    "OFFICIAL_BUT_PARTIAL",
                    rec["source_url"],
                ),
            )
            inserted += 1

    conn.commit()

    total_colleges = cur.execute("SELECT COUNT(*) FROM colleges").fetchone()[0]
    official_colleges = cur.execute("SELECT COUNT(*) FROM colleges WHERE verification_status != 'SYNTHETIC_DEMO'").fetchone()[0]
    state_counts = dict(
        cur.execute(
            "SELECT state, COUNT(*) FROM colleges WHERE verification_status != 'SYNTHETIC_DEMO' GROUP BY state"
        ).fetchall()
    )
    conn.close()

    # Write PHASE11_STATE_UT_COVERAGE.csv & PHASE11_PENDING_COLLEGE_REGISTER.csv
    cov_path = os.path.join(DOC_DIR, "PHASE11_STATE_UT_COVERAGE.csv")
    pending_path = os.path.join(DOC_DIR, "PHASE11_PENDING_COLLEGE_REGISTER.csv")
    covered_count = 0
    pending_rows = []
    with open(cov_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["State_or_UT", "Type", "Official_Colleges_Imported", "Sources_Checked", "Coverage_Status", "Data_Gaps"])
        for st, st_type in ALL_28_STATES_8_UTS:
            cnt = state_counts.get(st, 0)
            if cnt > 0:
                covered_count += 1
            status = "PARTIAL_OFFICIAL" if cnt > 0 else "PENDING_VERIFICATION"
            gap = "Full state university/AICTE/AISHE college census pending" if cnt < 50 else "Fees/Placements/Non-technical affiliated colleges pending"
            if cnt == 0:
                gap = "No verified institutions imported yet; AISHE/State portal manual export required"
                pending_rows.append([
                    st, "All Districts", "State/Central Universities & Affiliated Colleges",
                    "All Higher Education Categories", "Full Institution Directory, Courses, Cutoffs, Fees",
                    "AISHE / UGC / NIRF 2024", "Not present in UGC Autonomous or NIRF 2024 ranked lists",
                    "Download official AISHE State Directory / University Affiliated List & run bulk importer"
                ])
            w.writerow([st, st_type, cnt, "UGC + DoHE + NIRF 2024 (+ Mah DTE/UniGug for MH)", status, gap])

    with open(pending_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "State", "District", "University", "Expected_College_Category",
            "Missing_Information", "Source_Investigated", "Reason_Pending", "Next_Verification_Action"
        ])
        w.writerows(pending_rows)

    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "state_names_normalized": norm_updates,
        "nirf_sources": source_results,
        "nirf_rows_parsed": len(parsed_records),
        "nirf_unique_institutions": len(unique_nirf),
        "colleges_inserted": inserted,
        "colleges_updated_with_nirf": updated,
        "total_colleges_db": total_colleges,
        "official_colleges_db": official_colleges,
        "synthetic_colleges_db": total_colleges - official_colleges,
        "states_uts_with_official_records": covered_count,
        "total_states_uts": 36,
    }
    with open(os.path.join(DOC_DIR, "PHASE11_IMPORT_REPORT.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    with open(os.path.join(DOC_DIR, "PHASE11_ALL_INDIA_SOURCE_REGISTER.md"), "w", encoding="utf-8") as f:
        f.write("# Phase 11 — All India Official Source Register\n\n")
        f.write("| Source | URL | Status | Rows Parsed | SHA-256 |\n")
        f.write("|---|---|---|---|---|\n")
        for s in source_results:
            f.write(f"| {s['source']} | {s['url']} | {s['status']} | {s['rows_parsed']} | `{s.get('sha256') or 'N/A'}` |\n")
        f.write("| UGC University Lists | https://www.ugc.gov.in/universitylist/centraluniversity | BLOCKED (JS/empty static table) | 0 | N/A |\n")
        f.write("| AISHE Portal | https://aishe.gov.in/ | BLOCKED (SPA/no static table) | 0 | N/A |\n")
        f.write("| AICTE Dashboard | https://facilities.aicte-india.org/dashboard/pages/dashboardaicte.php | BLOCKED (HTTP 404) | 0 | N/A |\n")
        f.write("| NMC MBBS List | https://www.nmc.org.in/information-desk/for-students-to-study-in-india/list-of-college-teaching-mbbs/ | BLOCKED (HTTP 404) | 0 | N/A |\n")

    with open(os.path.join(DOC_DIR, "PHASE11_FINAL_REPORT.md"), "w", encoding="utf-8") as f:
        f.write("# Phase 11 — All India College Database Report\n\n")
        f.write(f"- **State Names Normalized:** `{norm_updates}` dirty UGC/legacy state strings cleaned\n")
        f.write(f"- **NIRF 2024 Records Parsed:** `{len(parsed_records)}` across accessible official NIRF tables (`{len(unique_nirf)}` unique institutions)\n")
        f.write(f"- **New Official Institutions Inserted:** `{inserted}`\n")
        f.write(f"- **Existing Institutions Enriched with Official NIRF Rank:** `{updated}`\n")
        f.write(f"- **States & UTs with Official Records:** `{covered_count} / 36`\n")
        f.write(f"- **Total Official Institutions in DB:** `{official_colleges}` (Total DB: `{total_colleges}` including `47` `SYNTHETIC_DEMO`)\n")
        f.write(f"- **Pending States/UTs Registered:** `{len(pending_rows)}` in `PHASE11_PENDING_COLLEGE_REGISTER.csv`\n")

    print("DONE Phase 11:", json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
