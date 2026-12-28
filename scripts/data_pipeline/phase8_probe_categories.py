import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

HEADERS = {"User-Agent": "EduPredictAI-AcademicResearch/1.0"}

URLS = [
    ("MBA2025", "https://mba2025.mahacet.org.in/"),
    ("MCA2025", "https://mca2025.mahacet.org.in/"),
    ("ARCH2025", "https://arch2025.mahacet.org.in/arch/home"),
    ("POLY26", "https://poly26.dtemaharashtra.gov.in/poly_26/home"),
    ("NMC", "https://www.nmc.org.in/information-desk/for-students-to-study-in-india/list-of-college-teaching-mbbs/"),
    ("MCAER", "https://www.mcaer.org/"),
    ("MAFSU", "https://www.mafsu.ac.in/"),
]

for name, u in URLS:
    try:
        r = requests.get(u, headers=HEADERS, timeout=18, verify=False)
        soup = BeautifulSoup(r.text, "lxml")
        pdfs = [urljoin(u, a["href"]) for a in soup.find_all("a", href=True) if ".pdf" in a["href"].lower() and any(k in a["href"].lower() for k in ["cutoff", "cap", "inst", "college", "list", "merit", "seat"])]
        print(f"{name}: status={r.status_code}, len={len(r.text)}, pdfs={len(pdfs)}")
        for p in pdfs[:6]:
            print("  ->", p)
    except Exception as e:
        print(f"{name}: ERR -> {str(e)[:120]}")
