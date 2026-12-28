import sqlite3
import json

conn = sqlite3.connect(r"d:\EDUPREDICT AI\edupredict-ai\edupredict.db")
cur = conn.cursor()

for tbl in ["colleges", "admission_cutoffs"]:
    cols = [r[1] for r in cur.execute(f"PRAGMA table_info({tbl})").fetchall()]
    print(f"{tbl} COLS:", cols)

print("COLLEGES BY verification_status:", cur.execute("SELECT verification_status, COUNT(*) FROM colleges GROUP BY verification_status").fetchall())
print("COLLEGES BY data_source:", cur.execute("SELECT data_source, COUNT(*) FROM colleges GROUP BY data_source").fetchall())
print("CUTOFFS BY verification_status:", cur.execute("SELECT verification_status, COUNT(*) FROM admission_cutoffs GROUP BY verification_status").fetchall())
print("OFFICIAL CUTOFFS BY entrance_exam:", cur.execute("SELECT entrance_exam, COUNT(*) FROM admission_cutoffs WHERE verification_status != 'SYNTHETIC_DEMO' GROUP BY entrance_exam").fetchall())
print("MAHARASHTRA OFFICIAL COLLEGES:", cur.execute("SELECT COUNT(*) FROM colleges WHERE state='Maharashtra' AND verification_status != 'SYNTHETIC_DEMO'").fetchone()[0])
print("MAHARASHTRA CITIES/DISTRICTS:", cur.execute("SELECT COUNT(DISTINCT city) FROM colleges WHERE state='Maharashtra' AND verification_status != 'SYNTHETIC_DEMO' AND city IS NOT NULL AND city != ''").fetchone()[0])
print("STATES COVERED (OFFICIAL):", cur.execute("SELECT COUNT(DISTINCT state) FROM colleges WHERE verification_status != 'SYNTHETIC_DEMO'").fetchone()[0])
print("STATES BREAKDOWN (OFFICIAL):", cur.execute("SELECT state, COUNT(*) FROM colleges WHERE verification_status != 'SYNTHETIC_DEMO' GROUP BY state ORDER BY COUNT(*) DESC").fetchall())
