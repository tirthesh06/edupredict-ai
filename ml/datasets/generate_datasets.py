"""
Dataset Generator for EduPredict AI (Clearly Labelled Synthetic Demonstration Data).

Generates:
1. data/sample/sample_colleges.csv
2. data/sample/sample_cutoffs.csv
3. data/sample/sample_students.csv
4. data/sample/sample_admissions.csv

IMPORTANT: All records are marked with data_source='SYNTHETIC_DEMO' so they are never
confused with verified official JoSAA / MHT-CET / MCC / NTA datasets.
"""

import os
import csv
import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SAMPLE_DIR = os.path.join(BASE_DIR, "data", "sample")
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
os.makedirs(SAMPLE_DIR, exist_ok=True)
os.makedirs(RAW_DIR, exist_ok=True)

COLLEGES_CATALOG = [
    # MHT CET Engineering Colleges (Maharashtra)
    ("COEP Technological University", "COEP-MH-01", "Maharashtra", "Pune", "Government Autonomous", "MHT CET", "Computer Engineering|IT|ENTC|Mechanical|Civil|Electrical", 92000, 72, "NAAC A+", 94.5, 11.8, True, "https://www.coep.org.in"),
    ("VJTI Mumbai", "VJTI-MH-02", "Maharashtra", "Mumbai", "Government Aided", "MHT CET", "Computer Engineering|IT|ENTC|Mechanical|Electrical|Civil", 85500, 88, "NAAC A+", 93.2, 12.4, True, "https://vjti.ac.in"),
    ("ICT Mumbai", "ICT-MH-03", "Maharashtra", "Mumbai", "Deemed/Government", "MHT CET", "Chemical Engineering|Polymer|Food Tech|Biotech", 89000, 24, "NAAC A++", 91.0, 9.6, True, "https://www.ictmumbai.edu.in"),
    ("SPIT Mumbai", "SPIT-MH-04", "Maharashtra", "Mumbai", "Private Autonomous", "MHT CET", "Computer Engineering|CSE Data Science|AI & ML|ENTC", 175000, 145, "NAAC A+", 95.0, 13.5, False, "https://www.spit.ac.in"),
    ("PICT Pune", "PICT-MH-05", "Maharashtra", "Pune", "Private Unaided", "MHT CET", "Computer Engineering|IT|ENTC|AI & DS", 118000, 185, "NAAC A+", 92.8, 11.2, True, "https://pict.edu"),
    ("Walchand College of Engineering", "WCE-MH-06", "Maharashtra", "Sangli", "Government Aided", "MHT CET", "Computer Science|IT|ENTC|Mechanical|Civil|Electrical", 84000, 195, "NAAC A", 88.4, 8.5, True, "https://www.walchandsangli.ac.in"),
    ("DJ Sanghvi College of Engineering", "DJS-MH-07", "Maharashtra", "Mumbai", "Private Autonomous", "MHT CET", "Computer Engineering|IT|AI & DS|AI & ML|ENTC|Mechanical", 215000, 210, "NAAC A+", 90.5, 10.6, False, "https://www.djsce.ac.in"),
    ("VIT Pune", "VITP-MH-08", "Maharashtra", "Pune", "Private Autonomous", "MHT CET", "Computer Engineering|IT|AI & DS|ENTC|Mechanical", 192000, 225, "NAAC A++", 87.2, 8.9, True, "https://www.vit.edu"),
    ("Cummins College of Engineering", "CCEW-MH-09", "Maharashtra", "Pune", "Private Autonomous", "MHT CET", "Computer Engineering|IT|ENTC|Mechanical|Instrumentation", 168000, 240, "NAAC A+", 91.2, 10.2, True, "https://www.cumminscollege.org"),
    ("PCCOE Pune", "PCCOE-MH-10", "Maharashtra", "Pune", "Private Autonomous", "MHT CET", "Computer Engineering|IT|AI & ML|ENTC|Mechanical|Civil", 142000, 260, "NAAC A", 84.5, 7.2, True, "https://www.pccoepune.com"),
    ("KJSCE Mumbai", "KJSCE-MH-11", "Maharashtra", "Mumbai", "Private University", "MHT CET", "Computer Engineering|IT|AI & DS|ENTC|Mechanical", 390000, 275, "NAAC A", 86.0, 9.4, True, "https://kjsce.somaiya.edu"),
    ("MIT-WPU Pune", "MITP-MH-12", "Maharashtra", "Pune", "Private University", "MHT CET", "Computer Science|AI & DS|ENTC|Mechanical|Civil", 325000, 290, "NAAC A", 81.0, 6.8, True, "https://mitwpu.edu.in"),
    ("RCOEM Nagpur", "RCOEM-MH-13", "Maharashtra", "Nagpur", "Private Autonomous", "MHT CET", "Computer Science|IT|AI & ML|ENTC|Mechanical|Electrical", 158000, 250, "NAAC A+", 83.5, 6.9, True, "https://www.rknec.edu"),
    ("Government College of Engineering Aurangabad", "GECA-MH-14", "Maharashtra", "Chhatrapati Sambhajinagar", "Government Autonomous", "MHT CET", "Computer Science|IT|ENTC|Mechanical|Civil|Electrical", 72000, 295, "NAAC A", 76.0, 5.8, True, "https://geca.ac.in"),
    ("VIIT Pune", "VIIT-MH-15", "Maharashtra", "Pune", "Private Autonomous", "MHT CET", "Computer Engineering|IT|AI & DS|ENTC|Mechanical|Civil", 165000, 310, "NAAC A", 82.0, 7.1, True, "https://www.viit.ac.in"),

    # JEE Main / NIT / IIIT Colleges
    ("NIT Trichy", "NITT-TN-01", "Tamil Nadu", "Tiruchirappalli", "NIT (INI)", "JEE Main", "Computer Science|ECE|EEE|Mechanical|Chemical|Civil", 165000, 9, "INI / NIRF Top 10", 96.4, 17.2, True, "https://www.nitt.edu"),
    ("NIT Surathkal", "NITK-KA-02", "Karnataka", "Mangaluru", "NIT (INI)", "JEE Main", "Computer Science|IT|ECE|EEE|Mechanical|Civil", 165000, 17, "INI / NAAC A+", 95.1, 16.5, True, "https://www.nitk.ac.in"),
    ("NIT Warangal", "NITW-TS-03", "Telangana", "Warangal", "NIT (INI)", "JEE Main", "Computer Science|ECE|EEE|Mechanical|Chemical|Civil", 165000, 21, "INI", 94.0, 15.8, True, "https://www.nitw.ac.in"),
    ("MNNIT Allahabad", "MNNIT-UP-04", "Uttar Pradesh", "Prayagraj", "NIT (INI)", "JEE Main", "Computer Science|IT|ECE|EE|Mechanical|Civil", 162000, 49, "INI", 92.5, 14.9, True, "https://www.mnnit.ac.in"),
    ("VNIT Nagpur", "VNIT-MH-05", "Maharashtra", "Nagpur", "NIT (INI)", "JEE Main", "Computer Science|ECE|EEE|Mechanical|Chemical|Civil", 162000, 41, "INI", 89.2, 12.1, True, "https://vnit.ac.in"),
    ("IIIT Hyderabad", "IIITH-TS-06", "Telangana", "Hyderabad", "Private Deemed", "JEE Main", "Computer Science|ECE|Computational Linguistics", 400000, 47, "NAAC A+", 98.0, 24.5, True, "https://www.iiit.ac.in"),
    ("IIIT Allahabad", "IIITA-UP-07", "Uttar Pradesh", "Prayagraj", "IIIT (INI)", "JEE Main", "IT|IT Business Informatics|ECE", 185000, 89, "INI", 95.8, 19.8, True, "https://www.iiita.ac.in"),
    ("IIIT Pune", "IIITP-MH-08", "Maharashtra", "Pune", "IIIT (PPP)", "JEE Main", "Computer Science|ECE", 230000, 155, "INI", 88.0, 13.4, True, "https://www.iiitp.ac.in"),
    ("DTU Delhi", "DTU-DL-09", "Delhi", "New Delhi", "State University", "JEE Main", "Computer Science|IT|Software Engineering|ECE|Mechanical", 229000, 27, "NAAC A+", 92.0, 15.1, True, "https://dtu.ac.in"),
    ("NSUT Delhi", "NSUT-DL-10", "Delhi", "New Delhi", "State University", "JEE Main", "Computer Science|IT|AI & ML|ECE|Mechanical", 229000, 57, "NAAC A", 91.5, 14.6, True, "https://www.nsut.ac.in"),
    ("SVNIT Surat", "SVNIT-GJ-11", "Gujarat", "Surat", "NIT (INI)", "JEE Main", "Computer Science|AI|ECE|Electrical|Mechanical|Chemical", 162000, 59, "INI", 87.5, 11.4, True, "https://www.svnit.ac.in"),
    ("MANIT Bhopal", "MANIT-MP-12", "Madhya Pradesh", "Bhopal", "NIT (INI)", "JEE Main", "Computer Science|ECE|Electrical|Mechanical|Civil", 162000, 72, "INI", 86.0, 10.9, True, "https://www.manit.ac.in"),

    # JEE Advanced (IITs)
    ("IIT Bombay", "IITB-MH-01", "Maharashtra", "Mumbai", "IIT (INI)", "JEE Advanced", "Computer Science|Electrical|Mechanical|Aerospace|Chemical", 228000, 3, "INI", 97.5, 23.5, True, "https://www.iitb.ac.in"),
    ("IIT Delhi", "IITD-DL-02", "Delhi", "New Delhi", "IIT (INI)", "JEE Advanced", "Computer Science|Mathematics & Computing|Electrical|Mechanical", 228000, 2, "INI", 97.2, 22.8, True, "https://home.iitd.ac.in"),
    ("IIT Madras", "IITM-TN-03", "Tamil Nadu", "Chennai", "IIT (INI)", "JEE Advanced", "Computer Science|Data Science & AI|Electrical|Mechanical", 228000, 1, "INI", 97.8, 22.4, True, "https://www.iitm.ac.in"),
    ("IIT Kanpur", "IITK-UP-04", "Uttar Pradesh", "Kanpur", "IIT (INI)", "JEE Advanced", "Computer Science|Electrical|Mechanical|Aerospace|Civil", 228000, 4, "INI", 96.8, 21.6, True, "https://www.iitk.ac.in"),
    ("IIT Kharagpur", "IITKGP-WB-05", "West Bengal", "Kharagpur", "IIT (INI)", "JEE Advanced", "Computer Science|ECE|Electrical|Mechanical|Civil", 228000, 5, "INI", 95.5, 19.8, True, "https://www.iitkgp.ac.in"),
    ("IIT Roorkee", "IITR-UK-06", "Uttarakhand", "Roorkee", "IIT (INI)", "JEE Advanced", "Computer Science|Data Science & AI|ECE|Electrical|Mechanical", 228000, 6, "INI", 95.2, 19.2, True, "https://www.iitr.ac.in"),
    ("IIT Hyderabad", "IITH-TS-07", "Telangana", "Hyderabad", "IIT (INI)", "JEE Advanced", "Computer Science|AI|Electrical|Mechanical", 228000, 8, "INI", 94.8, 18.9, True, "https://www.iith.ac.in"),

    # NEET Medical Colleges
    ("AIIMS New Delhi", "AIIMS-DL-01", "Delhi", "New Delhi", "Central Autonomous", "NEET", "MBBS", 5856, 1, "INI", 99.0, 14.5, True, "https://www.aiims.edu"),
    ("Grant Medical College Mumbai", "GMC-MH-02", "Maharashtra", "Mumbai", "Government Medical", "NEET", "MBBS|BDS", 125000, 22, "NMC Approved", 95.0, 10.5, True, "https://www.gmcjjh.org"),
    ("Seth GS Medical College (KEM)", "KEM-MH-03", "Maharashtra", "Mumbai", "Municipal Medical", "NEET", "MBBS", 128000, 14, "NMC Approved", 96.5, 11.2, True, "https://www.kem.edu"),
    ("BJ Medical College Pune", "BJMC-MH-04", "Maharashtra", "Pune", "Government Medical", "NEET", "MBBS", 125000, 28, "NMC Approved", 94.0, 10.0, True, "https://bjmcpune.org"),
    ("Christian Medical College Vellore", "CMC-TN-05", "Tamil Nadu", "Vellore", "Private Minority", "NEET", "MBBS", 55000, 3, "NAAC A++", 97.5, 12.0, True, "https://www.cmch-vellore.edu"),
    ("Madras Medical College", "MMC-TN-06", "Tamil Nadu", "Chennai", "Government Medical", "NEET", "MBBS", 18000, 11, "NMC Approved", 95.5, 10.4, True, "https://www.tnmgrmu.ac.in"),
    ("KGMU Lucknow", "KGMU-UP-07", "Uttar Pradesh", "Lucknow", "State Medical University", "NEET", "MBBS|BDS", 54900, 19, "NAAC A+", 93.8, 9.8, True, "https://www.kgmu.org"),
    ("Kasturba Medical College Manipal", "KMC-KA-08", "Karnataka", "Manipal", "Private Deemed", "NEET", "MBBS", 1770000, 9, "NAAC A++", 92.0, 9.5, True, "https://manipal.edu/kmc-manipal"),

    # CUET Central Universities
    ("University of Delhi (North Campus - SRCC/Hindu/Hansraj)", "DU-DL-01", "Delhi", "New Delhi", "Central University", "CUET", "B.Com Hons|B.A. Economics|B.Sc Computer Science|B.Sc Mathematics", 24000, 6, "NAAC A++", 89.0, 9.8, True, "https://www.du.ac.in"),
    ("Banaras Hindu University (BHU)", "BHU-UP-02", "Uttar Pradesh", "Varanasi", "Central University", "CUET", "B.Sc Hons|B.Com Hons|B.A. Social Sciences|B.Tech Food Tech", 12000, 5, "NAAC A", 82.0, 7.6, True, "https://www.bhu.ac.in"),
    ("Jawaharlal Nehru University (JNU)", "JNU-DL-03", "Delhi", "New Delhi", "Central University", "CUET", "B.A. Hons Foreign Languages|B.Sc-M.Sc Ayurveda", 6500, 2, "NAAC A++", 80.5, 7.2, True, "https://www.jnu.ac.in"),
    ("University of Hyderabad", "UOH-TS-04", "Telangana", "Hyderabad", "Central University", "CUET", "Integrated M.Sc CS|Integrated M.A. Economics|Integrated M.Sc Physics", 14500, 17, "NAAC A+", 84.0, 8.1, True, "https://uohyd.ac.in"),
    ("Jamia Millia Islamia", "JMI-DL-05", "Delhi", "New Delhi", "Central University", "CUET", "B.A. Economics|B.Com Hons|B.Sc Biosciences|BBA", 16000, 3, "NAAC A++", 81.0, 7.4, True, "https://www.jmi.ac.in"),
]

CATEGORIES = ["OPEN", "OBC", "SC", "ST", "EWS"]
CAT_MULTIPLIER = {
    "OPEN": 1.0,
    "EWS": 1.15,
    "OBC": 1.35,
    "SC": 2.4,
    "ST": 3.5,
}
GENDERS = ["Male", "Female"]
STATES = ["Maharashtra", "Delhi", "Uttar Pradesh", "Karnataka", "Tamil Nadu", "Telangana", "Gujarat", "West Bengal", "Madhya Pradesh", "Rajasthan"]
YEARS = [2021, 2022, 2023, 2024, 2025]
ROUNDS = ["Round 1", "Round 2", "Round 3"]


def generate_colleges():
    rows = []
    for idx, c in enumerate(COLLEGES_CATALOG, start=1):
        rows.append({
            "college_id": idx,
            "college_name": c[0],
            "college_code": c[1],
            "state": c[2],
            "city": c[3],
            "institution_type": c[4],
            "entrance_exam": c[5],
            "available_branches": c[6],
            "tuition_fees": c[7],
            "nirf_ranking": c[8],
            "accreditation": c[9],
            "placement_rate": c[10],
            "avg_package_lpa": c[11],
            "hostel_available": c[12],
            "official_website": c[13],
            "data_source": "SYNTHETIC_DEMO",
            "academic_year": 2025,
        })
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(SAMPLE_DIR, "sample_colleges.csv"), index=False)
    return df


def base_closing_rank(exam: str, nirf: int, branch: str) -> int:
    b_lower = branch.lower()
    branch_factor = 1.0
    if "computer" in b_lower or "cs" in b_lower or "ai" in b_lower or "mbbs" in b_lower:
        branch_factor = 0.65
    elif "it" in b_lower or "ece" in b_lower or "entc" in b_lower or "data" in b_lower:
        branch_factor = 0.9
    elif "electrical" in b_lower or "eee" in b_lower or "ee" in b_lower:
        branch_factor = 1.25
    else:
        branch_factor = 1.6

    if exam == "MHT CET":
        base = max(450, int(nirf * 95 * branch_factor))
    elif exam == "JEE Main":
        base = max(1200, int(nirf * 320 * branch_factor))
    elif exam == "JEE Advanced":
        base = max(180, int(nirf * 450 * branch_factor))
    elif exam == "NEET":
        base = max(100, int(nirf * 850 * branch_factor))
    else:  # CUET
        base = max(250, int(nirf * 180 * branch_factor))
    return base


def base_cutoff_score(exam: str, closing_rank: int) -> float:
    if exam == "MHT CET":
        # Percentile out of 100
        return round(max(65.0, min(99.95, 100.0 - (closing_rank / 1500.0))), 2)
    elif exam == "JEE Main":
        return round(max(72.0, min(99.98, 100.0 - (closing_rank / 12000.0))), 2)
    elif exam == "JEE Advanced":
        # Marks out of 360
        return round(max(95.0, min(315.0, 290.0 - (closing_rank / 110.0))), 1)
    elif exam == "NEET":
        # Marks out of 720
        return round(max(460.0, min(715.0, 705.0 - (closing_rank / 420.0))), 1)
    else:  # CUET out of 800
        return round(max(480.0, min(792.0, 775.0 - (closing_rank / 90.0))), 1)


def generate_cutoffs(colleges_df: pd.DataFrame):
    rows = []
    cid = 1
    for _, col in colleges_df.iterrows():
        branches = col["available_branches"].split("|")[:4]
        for branch in branches:
            b_rank = base_closing_rank(col["entrance_exam"], int(col["nirf_ranking"]), branch)
            for year in YEARS:
                year_drift = 1.0 - (year - 2021) * 0.025  # Slightly tighter cutoffs over years
                for cat in CATEGORIES:
                    for r_idx, rnd in enumerate(ROUNDS, start=1):
                        round_relax = 1.0 + (r_idx - 1) * 0.14
                        noise = random.uniform(0.95, 1.05)
                        closing_rank = max(50, int(b_rank * CAT_MULTIPLIER[cat] * year_drift * round_relax * noise))
                        opening_rank = max(1, int(closing_rank * random.uniform(0.35, 0.65)))
                        cutoff_score = base_cutoff_score(col["entrance_exam"], closing_rank)
                        rows.append({
                            "cutoff_id": cid,
                            "college_id": int(col["college_id"]),
                            "college_code": col["college_code"],
                            "college_name": col["college_name"],
                            "entrance_exam": col["entrance_exam"],
                            "branch": branch,
                            "academic_year": year,
                            "category": cat,
                            "counselling_round": rnd,
                            "opening_rank": opening_rank,
                            "closing_rank": closing_rank,
                            "cutoff_score": cutoff_score,
                            "seat_quota": "Home State" if col["entrance_exam"] == "MHT CET" else "All India",
                            "data_source": "SYNTHETIC_DEMO",
                        })
                        cid += 1
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(SAMPLE_DIR, "sample_cutoffs.csv"), index=False)
    return df


def generate_students(n: int = 250):
    first_names = ["Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan", "Krishna", "Ishaan",
                   "Ananya", "Diya", "Saanvi", "Aadhya", "Kiara", "Myra", "Pari", "Riya", "Sneha", "Tanvi",
                   "Rohan", "Pranav", "Siddharth", "Karan", "Nikhil", "Pooja", "Neha", "Shruti", "Omkar", "Yash"]
    last_names = ["Sharma", "Patil", "Deshmukh", "Kulkarni", "Joshi", "Verma", "Gupta", "Singh", "Nair", "Iyer",
                  "Reddy", "Rao", "Mehta", "Shah", "Banerjee", "Chatterjee", "Kaur", "Malhotra", "Bhosale", "Pawar"]
    exams = ["MHT CET", "JEE Main", "JEE Advanced", "NEET", "CUET"]
    exam_weights = [0.38, 0.30, 0.08, 0.14, 0.10]
    branches_by_exam = {
        "MHT CET": ["Computer Engineering", "IT", "ENTC", "AI & DS", "Mechanical"],
        "JEE Main": ["Computer Science", "ECE", "IT", "Electrical", "Mechanical"],
        "JEE Advanced": ["Computer Science", "Electrical", "Mechanical", "Data Science & AI"],
        "NEET": ["MBBS", "BDS"],
        "CUET": ["B.Com Hons", "B.A. Economics", "B.Sc Computer Science", "Integrated M.Sc CS"],
    }
    cities = ["Pune", "Mumbai", "New Delhi", "Hyderabad", "Bengaluru", "Nagpur", "Chennai", "Lucknow"]

    rows = []
    for i in range(1, n + 1):
        fn = random.choice(first_names)
        ln = random.choice(last_names)
        exam = random.choices(exams, weights=exam_weights, k=1)[0]
        if exam in ("MHT CET", "JEE Main"):
            score = round(random.uniform(75.0, 99.8), 2)
            rank = max(50, int((100.0 - score) * (1400 if exam == "MHT CET" else 11000) + random.randint(20, 400)))
        elif exam == "JEE Advanced":
            score = round(random.uniform(100.0, 310.0), 1)
            rank = max(50, int((330.0 - score) * 95 + random.randint(10, 300)))
        elif exam == "NEET":
            score = round(random.uniform(470.0, 712.0), 1)
            rank = max(20, int((720.0 - score) * 390 + random.randint(10, 400)))
        else:
            score = round(random.uniform(500.0, 790.0), 1)
            rank = max(20, int((800.0 - score) * 85 + random.randint(10, 200)))

        home_state = random.choice(STATES)
        pref_state = home_state if random.random() < 0.6 else random.choice(STATES)
        rows.append({
            "student_id": i,
            "full_name": f"{fn} {ln}",
            "email": f"{fn.lower()}.{ln.lower()}{i}@student.edupredict.demo",
            "mobile_number": f"+91-98{random.randint(10000000, 99999999)}",
            "date_of_birth": (datetime(2006, 1, 1) + timedelta(days=random.randint(0, 700))).strftime("%Y-%m-%d"),
            "entrance_exam": exam,
            "entrance_score": score,
            "entrance_rank": rank,
            "category": random.choices(CATEGORIES, weights=[0.42, 0.28, 0.14, 0.06, 0.10], k=1)[0],
            "gender": random.choice(GENDERS),
            "home_state": home_state,
            "preferred_state": pref_state,
            "preferred_city": random.choice(cities),
            "preferred_branch": random.choice(branches_by_exam[exam]),
            "annual_budget": random.choice([100000, 150000, 200000, 250000, 350000, 500000, 1800000]),
            "hostel_required": random.choice([True, False]),
            "placement_preference": random.choice(["High Package", "Core Engineering", "Research", "Balanced"]),
            "data_source": "SYNTHETIC_DEMO",
        })
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(SAMPLE_DIR, "sample_students.csv"), index=False)
    return df


def generate_admissions(colleges_df: pd.DataFrame, cutoffs_df: pd.DataFrame, n: int = 6000):
    """
    Generate realistic historical admission records with NO target leakage.
    Every record represents a student application to a specific (college, branch, year, round)
    where admission outcome depends realistically on rank vs historical cutoff, budget, and quota.
    """
    # Index cutoffs for fast lookup
    cutoff_records = cutoffs_df.to_dict("records")
    college_map = colleges_df.set_index("college_id").to_dict("index")

    rows = []
    for i in range(1, n + 1):
        c_rec = random.choice(cutoff_records)
        col = college_map[c_rec["college_id"]]
        closing_rank = c_rec["closing_rank"]
        exam = c_rec["entrance_exam"]
        cat = c_rec["category"]
        year = c_rec["academic_year"]

        # Generate student rank around the closing rank so we have balanced admitted/not-admitted examples
        ratio = random.uniform(0.35, 1.85)
        student_rank = max(1, int(closing_rank * ratio))
        student_score = base_cutoff_score(exam, student_rank)

        home_state = col["state"] if random.random() < 0.65 else random.choice(STATES)
        domicile_match = 1 if home_state == col["state"] else 0
        annual_budget = int(col["tuition_fees"] * random.uniform(0.7, 2.2))
        budget_ratio = round(annual_budget / max(1, col["tuition_fees"]), 3)
        hostel_pref = random.choice([0, 1])

        # Realistic probabilistic admission outcome (no deterministic target leakage, realistic boundary noise)
        rank_margin = (closing_rank - student_rank) / max(1.0, closing_rank)
        logit = 3.6 * rank_margin + 0.35 * domicile_match + 0.25 * min(1.0, budget_ratio - 0.8)
        prob = 1.0 / (1.0 + np.exp(-logit))
        admitted = 1 if random.random() < prob else 0

        rows.append({
            "record_id": i,
            "academic_year": year,
            "entrance_exam": exam,
            "entrance_score": student_score,
            "entrance_rank": student_rank,
            "category": cat,
            "gender": random.choice(GENDERS),
            "home_state": home_state,
            "domicile_match": domicile_match,
            "college_id": c_rec["college_id"],
            "college_name": c_rec["college_name"],
            "college_state": col["state"],
            "branch": c_rec["branch"],
            "counselling_round": c_rec["counselling_round"],
            "previous_closing_rank": closing_rank,
            "tuition_fees": col["tuition_fees"],
            "annual_budget": annual_budget,
            "nirf_ranking": col["nirf_ranking"],
            "placement_rate": col["placement_rate"],
            "hostel_required": hostel_pref,
            "admitted": admitted,
            "data_source": "SYNTHETIC_DEMO",
        })
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(SAMPLE_DIR, "sample_admissions.csv"), index=False)
    return df


if __name__ == "__main__":
    print("Generating EduPredict AI synthetic demonstration datasets...")
    cdf = generate_colleges()
    cutdf = generate_cutoffs(cdf)
    sdf = generate_students(250)
    adf = generate_admissions(cdf, cutdf, 6000)
    print(f"Generated: colleges={len(cdf)}, cutoffs={len(cutdf)}, students={len(sdf)}, admissions={len(adf)}")
    print(f"Saved to {SAMPLE_DIR}")
