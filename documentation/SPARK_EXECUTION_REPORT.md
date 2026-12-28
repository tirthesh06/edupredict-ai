# EduPredict AI — Apache Spark Execution Report

- **Overall Status:** `COMPLETED` (`SPARK_EXIT=0`)
- **Script:** `spark/jobs/run_spark_real_pipeline.py`
- **SparkSession:** `appName=EduPredict_AI_Distributed_Analytics`, `sparkVersion=3.5.4`, `master=local[*]`
- **Records Processed:** **`42,442`** (`colleges=3,697`, `admission_cutoffs=38,745`)
- **Official Cutoffs Analyzed:** **`26,820`** (`VERIFIED_OFFICIAL`)
- **Aggregations & Spark SQL Queries Executed:**
  1. College verification status breakdown (`3,650` `OFFICIAL_BUT_PARTIAL`, `47` `SYNTHETIC_DEMO`)
  2. State-wise official college & NIRF count (`32` States/UTs; Maharashtra `1,604`, Tamil Nadu `509`, Andhra Pradesh `296`, Telangana `212`, Karnataka `185`)
  3. Maharashtra city/district-wise breakdown (`96` distinct city/district entries)
  4. Year & exam-wise official cutoff analysis (`7` year-exam groups)
  5. Category-wise official cutoff rank bounds (top `15` categories)
- **Saved Outputs:**
  - `spark/jobs/spark_execution_report.json`
  - `spark/jobs/spark_execution.log`
