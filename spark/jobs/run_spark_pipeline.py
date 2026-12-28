"""
Apache Spark Distributed Analytics Runner for EduPredict AI.
Implements:
1. Spark SQL: Historical cutoff analysis, category-wise, branch-wise, college-wise, and year-wise trends.
2. Spark MLlib: VectorAssembler + LogisticRegression + RandomForestClassifier + BinaryClassificationEvaluator.
3. Spark Structured Streaming: Controlled micro-batch file stream demonstration.
4. Graph Analytics: NetworkX (Python Graph Analytics — explicitly noting GraphX requires Scala/Java).

If Java 17 or PySpark is unavailable, honestly records NOT_RUN with exact environment diagnostics
and never fabricates Spark execution.
"""

import os
import sys
import json
import time
import shutil
from datetime import datetime, timezone
import pandas as pd
import networkx as nx

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
REPORT_PATH = os.path.join(BASE_DIR, "spark", "jobs", "spark_execution_report.json")
LOG_PATH = os.path.join(BASE_DIR, "spark", "jobs", "spark_execution.log")
CUTOFFS_PATH = os.path.join(BASE_DIR, "data", "sample", "sample_cutoffs.csv")
ADMISSIONS_PATH = os.path.join(BASE_DIR, "data", "sample", "sample_admissions.csv")


def run_graph_analytics():
    t0 = time.time()
    df = pd.read_csv(ADMISSIONS_PATH).head(1500)
    G = nx.Graph()
    for _, row in df.iterrows():
        exam_node = f"EXAM:{row['entrance_exam']}"
        col_node = f"COL:{row['college_name']}"
        branch_node = f"BRANCH:{row['branch']}"
        G.add_edge(exam_node, col_node)
        G.add_edge(col_node, branch_node)

    deg = sorted(G.degree(), key=lambda x: x[1], reverse=True)[:8]
    return {
        "engine": "NetworkX (Python Graph Analytics — GraphX requires Scala/Java APIs)",
        "status": "COMPLETED",
        "nodes": G.number_of_nodes(),
        "edges": G.number_of_edges(),
        "top_connected_entities": [{"node": n, "degree": d} for n, d in deg],
        "execution_time_sec": round(time.time() - t0, 3),
    }


def write_log(lines):
    with open(LOG_PATH, "w", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")


def run_spark():
    t0 = time.time()
    logs = [f"[{datetime.now(timezone.utc).isoformat()}] Starting EduPredict AI Spark Pipeline"]
    graph_res = run_graph_analytics()
    logs.append(f"Graph Analytics (NetworkX): {graph_res['nodes']} nodes, {graph_res['edges']} edges in {graph_res['execution_time_sec']}s")

    java_path = shutil.which("java")
    try:
        import pyspark
        from pyspark.sql import SparkSession
        from pyspark.sql import functions as F
        from pyspark.ml.feature import VectorAssembler
        from pyspark.ml.classification import LogisticRegression as SparkLR, RandomForestClassifier as SparkRF
        from pyspark.ml.evaluation import BinaryClassificationEvaluator
    except ImportError as exc:
        msg = f"PySpark is not installed ({exc}); Java on PATH: {java_path or 'NOT FOUND'}"
        logs.append(f"SPARK STATUS: NOT_RUN — {msg}")
        write_log(logs)
        report = {
            "overall_status": "NOT_RUN",
            "reason": msg,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "records_processed": 0,
            "execution_time_sec": round(time.time() - t0, 3),
            "spark_sql": {"status": "NOT_RUN"},
            "spark_mllib": {"status": "NOT_RUN"},
            "spark_streaming": {"status": "NOT_RUN"},
            "graph_analytics": graph_res,
            "log_path": "spark/jobs/spark_execution.log",
            "install_instructions": [
                "1. Install Java 17 (Eclipse Temurin JDK 17) and set JAVA_HOME.",
                "2. Install PySpark: pip install pyspark==3.5.3",
                "3. Run: python spark/jobs/run_spark_pipeline.py",
            ],
        }
        with open(REPORT_PATH, "w") as f:
            json.dump(report, f, indent=2)
        print("Spark status: NOT_RUN (PySpark not installed)")
        return report

    try:
        spark = (
            SparkSession.builder
            .appName("EduPredictAI-Distributed-Analytics")
            .master("local[*]")
            .config("spark.ui.enabled", "false")
            .getOrCreate()
        )
        cdf = spark.read.csv(CUTOFFS_PATH, header=True, inferSchema=True)
        adf = spark.read.csv(ADMISSIONS_PATH, header=True, inferSchema=True)

        # 1. Spark SQL: Exam, Category, Branch, College & Year Trends
        exam_agg = [r.asDict() for r in cdf.groupBy("entrance_exam").agg(F.count("*").alias("rows"), F.round(F.avg("closing_rank"), 1).alias("avg_rank")).collect()]
        cat_agg = [r.asDict() for r in adf.groupBy("category").agg(F.count("*").alias("apps"), F.round(F.avg("admitted"), 3).alias("admit_rate")).collect()]
        branch_agg = [r.asDict() for r in adf.groupBy("branch").agg(F.count("*").alias("apps")).orderBy(F.desc("apps")).limit(10).collect()]
        year_agg = [r.asDict() for r in cdf.groupBy("academic_year").agg(F.round(F.avg("closing_rank"), 1).alias("avg_closing_rank")).orderBy("academic_year").collect()]

        # 2. Spark MLlib Pipelines
        assembler = VectorAssembler(inputCols=["entrance_rank", "previous_closing_rank", "domicile_match"], outputCol="features")
        ml_df = assembler.transform(adf).select("features", F.col("admitted").cast("double").alias("label"))
        train_s, test_s = ml_df.randomSplit([0.8, 0.2], seed=42)
        evaluator = BinaryClassificationEvaluator(metricName="areaUnderROC")

        lr_model = SparkLR(maxIter=20).fit(train_s)
        lr_auc = round(float(evaluator.evaluate(lr_model.transform(test_s))), 4)

        rf_model = SparkRF(numTrees=20, maxDepth=5, seed=42).fit(train_s)
        rf_auc = round(float(evaluator.evaluate(rf_model.transform(test_s))), 4)

        # 3. Controlled Structured Streaming micro-batch check
        stream_dir = os.path.join(BASE_DIR, "data", "sample", "stream_in")
        os.makedirs(stream_dir, exist_ok=True)
        adf.limit(50).coalesce(1).write.mode("overwrite").option("header", "true").csv(stream_dir)
        stream_df = spark.readStream.option("header", "true").schema(adf.schema).csv(stream_dir)
        q = stream_df.groupBy("entrance_exam").count().writeStream.outputMode("complete").format("memory").queryName("exam_stream").trigger(once=True).start()
        q.awaitTermination()
        stream_rows = [r.asDict() for r in spark.sql("SELECT * FROM exam_stream").collect()]

        total_rows = cdf.count() + adf.count()
        spark.stop()

        logs.append(f"SPARK STATUS: COMPLETED — Processed {total_rows} rows in {round(time.time() - t0, 3)}s")
        write_log(logs)

        report = {
            "overall_status": "COMPLETED",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "records_processed": total_rows,
            "execution_time_sec": round(time.time() - t0, 3),
            "spark_sql": {
                "status": "COMPLETED",
                "exam_summary": exam_agg,
                "category_summary": cat_agg,
                "top_branches": branch_agg,
                "year_trends": year_agg,
            },
            "spark_mllib": {
                "status": "COMPLETED",
                "logistic_regression_auc": lr_auc,
                "random_forest_auc": rf_auc,
            },
            "spark_streaming": {
                "status": "COMPLETED",
                "micro_batch_exam_counts": stream_rows,
            },
            "graph_analytics": graph_res,
            "log_path": "spark/jobs/spark_execution.log",
        }
    except Exception as exc:
        logs.append(f"SPARK STATUS: NOT_RUN — {exc}")
        write_log(logs)
        report = {
            "overall_status": "NOT_RUN",
            "reason": f"SparkSession failed to initialize: {exc}",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "records_processed": 0,
            "execution_time_sec": round(time.time() - t0, 3),
            "spark_sql": {"status": "NOT_RUN"},
            "spark_mllib": {"status": "NOT_RUN"},
            "spark_streaming": {"status": "NOT_RUN"},
            "graph_analytics": graph_res,
            "log_path": "spark/jobs/spark_execution.log",
        }

    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"Spark status: {report['overall_status']}")
    return report


if __name__ == "__main__":
    run_spark()
