import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

HEADERS = {"User-Agent": "EduPredictAI-AcademicResearch/1.0"}
UNIVS = [
    ("SPPU Pune", "http://www.unipune.ac.in/"),
    ("Mumbai Univ", "https://mu.ac.in/"),
    ("RTMNU Nagpur", "https://nagpuruniversity.ac.in/"),
    ("Shivaji Univ", "https://www.unishivaji.ac.in/"),
    ("SGBAU Amravati", "https://www.sgbau.ac.in/"),
    ("KBC NMU Jalgaon", "https://nmu.ac.in/"),
    ("SRTMUN Nanded", "https://www.srtmun.ac.in/"),
    ("BAMU Sambhajinagar", "https://www.bamu.ac.in/"),
    ("PAH Solapur", "https://su.digitaluniversity.ac/"),
    ("SNDT Women", "https://sndt.ac.in/"),
]

for name, u in UNIVS:
    try:
        r = requests.get(u, headers=HEADERS, timeout=12, verify=False)
        soup = BeautifulSoup(r.text, "lxml")
        hits = [urljoin(u, a["href"]) for a in soup.find_all("a", href=True) if any(k in (a.get_text(" ", strip=True) + " " + a["href"]).lower() for k in ["affiliat", "college list", "colleges", ".pdf"])]
        print(f"{name}: status={r.status_code}, len={len(r.text)}, hits={len(hits)}")
        for h in hits[:4]:
            print("  ->", h)
    except Exception as e:
        print(f"{name}: ERR -> {str(e)[:100]}")
