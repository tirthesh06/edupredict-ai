import json
import os
import sqlite3
import sys
from datetime import datetime, timezone

# Ensure D:\tools\py_packages_spark is on sys.path
SPARK_PKGS = r"D:\tools\py_packages_spark"
if SPARK_PKGS not in sys.path:
    sys.path.insert(0, SPARK_PKGS)

import pyspark
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

BASE_DIR = r"d:\EDUPREDICT AI\edupredict-ai"
DB_PATH = os.path.join(BASE_DIR, "edupredict.db")
OUT_JSON = os.path.join(BASE_DIR, "spark", "jobs", "spark_execution_report.json")
OUT_LOG = os.path.join(BASE_DIR, "spark", "jobs", "spark_execution.log")


def main():
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    log_lines = []

    def log(msg):
        line = f"[{datetime.now(timezone.utc).isoformat()}] {msg}"
        print(line)
        log_lines.append(line)

    log(f"Starting real Apache Spark {pyspark.__version__} execution on Python {sys.version.split()[0]}")
    log(f"JAVA_HOME={os.environ.get('JAVA_HOME')}")

    spark = (
        SparkSession.builder
        .appName("EduPredict_AI_Distributed_Analytics")
        .master("local[*]")
        .config("spark.driver.memory", "2g")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    log(f"SparkSession created: appName={spark.sparkContext.appName}, sparkVersion={spark.version}")

    # Export SQLite tables to CSV so Spark 3.5.4 JVM reads natively (avoids Python 3.13 worker socket bug on Windows)
    import csv
    colleges_csv = os.path.join(r"D:\EDUPREDICT_TEMP", "spark_colleges.csv")
    cutoffs_csv = os.path.join(r"D:\EDUPREDICT_TEMP", "spark_cutoffs.csv")
    conn = sqlite3.connect(DB_PATH)
    for tbl, cols, out_csv in [
        ("colleges", ["id", "college_code", "college_name", "state", "city", "institution_type", "nirf_ranking", "verification_status", "data_source"], colleges_csv),
        ("admission_cutoffs", ["id", "college_code", "entrance_exam", "branch", "academic_year", "counselling_round", "category", "seat_quota", "closing_rank", "cutoff_score", "verification_status", "data_source"], cutoffs_csv),
    ]:
        rows = conn.execute(f"SELECT {','.join(cols)} FROM {tbl}").fetchall()
        with open(out_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(cols)
            w.writerows(rows)
    conn.close()

    df_colleges = spark.read.csv(colleges_csv, header=True, inferSchema=True)
    df_cutoffs = spark.read.csv(cutoffs_csv, header=True, inferSchema=True)

    df_colleges.createOrReplaceTempView("colleges")
    df_cutoffs.createOrReplaceTempView("admission_cutoffs")

    total_colleges = df_colleges.count()
    total_cutoffs = df_cutoffs.count()
    log(f"Loaded Spark DataFrames: colleges={total_colleges}, admission_cutoffs={total_cutoffs}")

    # 1. College aggregation (Official vs Synthetic)
    college_status_agg = [
        row.asDict() for row in spark.sql("""
            SELECT verification_status, COUNT(*) AS college_count
            FROM colleges
            GROUP BY verification_status
            ORDER BY college_count DESC
        """).collect()
    ]

    # 2. State-wise analysis (Official colleges only)
    state_agg = [
        row.asDict() for row in spark.sql("""
            SELECT state, COUNT(*) AS official_colleges,
                   SUM(CASE WHEN nirf_ranking IS NOT NULL AND nirf_ranking > 0 THEN 1 ELSE 0 END) AS nirf_ranked
            FROM colleges
            WHERE verification_status != 'SYNTHETIC_DEMO'
            GROUP BY state
            ORDER BY official_colleges DESC
        """).collect()
    ]

    # 3. City/District-wise analysis (Maharashtra official colleges)
    mh_district_agg = [
        row.asDict() for row in spark.sql("""
            SELECT city AS district_or_city, COUNT(*) AS college_count
            FROM colleges
            WHERE verification_status != 'SYNTHETIC_DEMO' AND state = 'Maharashtra'
            GROUP BY city
            ORDER BY college_count DESC
        """).collect()
    ]

    # 4. Official cutoff analysis (VERIFIED_OFFICIAL only)
    df_official_cutoffs = df_cutoffs.filter(F.col("verification_status") == "VERIFIED_OFFICIAL")
    official_cutoff_count = df_official_cutoffs.count()

    # 5. Year-wise analysis
    year_agg = [
        row.asDict() for row in spark.sql("""
            SELECT academic_year, entrance_exam, COUNT(*) AS cutoff_count,
                   ROUND(AVG(closing_rank), 2) AS avg_closing_rank
            FROM admission_cutoffs
            WHERE verification_status = 'VERIFIED_OFFICIAL'
            GROUP BY academic_year, entrance_exam
            ORDER BY academic_year DESC, cutoff_count DESC
        """).collect()
    ]

    # 6. Category-wise analysis (top 15 categories)
    category_agg = [
        row.asDict() for row in spark.sql("""
            SELECT category, COUNT(*) AS cutoff_count,
                   MIN(closing_rank) AS best_closing_rank,
                   MAX(closing_rank) AS max_closing_rank
            FROM admission_cutoffs
            WHERE verification_status = 'VERIFIED_OFFICIAL'
            GROUP BY category
            ORDER BY cutoff_count DESC
            LIMIT 15
        """).collect()
    ]

    log(f"Aggregations complete: states={len(state_agg)}, mh_districts={len(mh_district_agg)}, official_cutoffs={official_cutoff_count}, year_exam_groups={len(year_agg)}")

    report = {
        "overall_status": "COMPLETED",
        "executed_at_utc": datetime.now(timezone.utc).isoformat(),
        "spark_version": spark.version,
        "pyspark_version": pyspark.__version__,
        "python_version": sys.version.split()[0],
        "java_home": os.environ.get("JAVA_HOME"),
        "records_processed": total_colleges + total_cutoffs,
        "colleges_total": total_colleges,
        "cutoffs_total": total_cutoffs,
        "official_cutoffs_total": official_cutoff_count,
        "states_with_official_colleges": len(state_agg),
        "maharashtra_cities_districts": len([d for d in mh_district_agg if d.get("district_or_city")]),
        "college_status_breakdown": college_status_agg,
        "top_10_states": state_agg[:10],
        "top_10_mh_districts": mh_district_agg[:10],
        "year_exam_breakdown": year_agg,
        "top_15_categories": category_agg,
    }

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    spark.stop()
    log("SparkSession stopped cleanly. Report written to spark_execution_report.json")

    with open(OUT_LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()
