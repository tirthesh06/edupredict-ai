import urllib.request
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

URLS = {
    "NIRF_2024_OVERALL": "https://www.nirfindia.org/Rankings/2024/OverallRanking.html",
    "NIRF_2024_ENG": "https://www.nirfindia.org/Rankings/2024/EngineeringRanking.html",
    "NIRF_2024_MED": "https://www.nirfindia.org/Rankings/2024/MedicalRanking.html",
    "NIRF_2024_COLLEGE": "https://www.nirfindia.org/Rankings/2024/CollegeRanking.html",
    "NIRF_2024_UNIV": "https://www.nirfindia.org/Rankings/2024/UniversityRanking.html",
    "NIRF_2024_LAW": "https://www.nirfindia.org/Rankings/2024/LawRanking.html",
    "NIRF_2024_MGMT": "https://www.nirfindia.org/Rankings/2024/ManagementRanking.html",
    "NIRF_2024_PHARMA": "https://www.nirfindia.org/Rankings/2024/PharmacyRanking.html",
    "UGC_CENTRAL": "https://www.ugc.gov.in/universitylist/centraluniversity",
    "UGC_STATE": "https://www.ugc.gov.in/universitylist/stateuniversity",
    "UGC_DEEMED": "https://www.ugc.gov.in/universitylist/deemeduniversity",
    "UGC_PRIVATE": "https://www.ugc.gov.in/universitylist/privateuniversity",
    "AISHE_PORTAL": "https://aishe.gov.in/",
    "AICTE_DASH": "https://facilities.aicte-india.org/dashboard/pages/dashboardaicte.php",
    "NMC_COLLEGES": "https://www.nmc.org.in/information-desk/for-students-to-study-in-india/list-of-college-teaching-mbbs/",
}

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
for name, url in URLS.items():
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
            body = resp.read(20000).decode("utf-8", errors="ignore")
            has_table = "<table" in body.lower()
            print(f"{name}: HTTP {resp.status}, len>={len(body)}, has_table={has_table}")
    except Exception as e:
        print(f"{name}: ERROR {type(e).__name__}: {e}")
