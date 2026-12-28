# Apache Spark Setup & Execution Guide

## 1. Prerequisites
- **Java 17** (Eclipse Temurin JDK 17) with `JAVA_HOME` configured.
- **Python 3.10–3.13** with `pyspark==3.5.3`.
- On Windows, `HADOOP_HOME` with `winutils.exe` is required for local Hadoop/Spark file writes.

## 2. Installation
```bash
pip install pyspark==3.5.3
```

## 3. Running the Distributed Analytics Pipeline
```bash
python spark/jobs/run_spark_pipeline.py
```
This executes:
- **Spark SQL**: Exam-wise, category-wise, branch-wise, and year-wise cutoff & admission aggregations.
- **Spark MLlib**: `VectorAssembler`, `LogisticRegression`, and `RandomForestClassifier` with ROC-AUC evaluation.
- **Spark Structured Streaming**: Controlled local micro-batch stream processing.
- **Graph Analytics**: NetworkX graph analysis (explicitly noting that Spark GraphX requires Scala/Java APIs).

Execution logs and metrics are saved to `spark/jobs/spark_execution.log` and `spark/jobs/spark_execution_report.json`.
