# EduPredict AI — Spark Installation Readiness

- **Execution Status:** `NOT_RUN` (No fake Spark execution claimed)
- **Java 17 Check:** `java -version` → Not installed (`CommandNotFoundException`).
- **PySpark Check:** `pyspark` → Not installed (`No module named 'pyspark'`).
- **D Drive Space Available:** `83.49 GB` free on `D:` (sufficient for Java 17 ~180 MB + PySpark 3.5.4 ~317 MB; ~1 GB recommended).
- **Network Download Blocker:** Earlier large binary downloads (`pyspark-3.5.4.tar.gz` and Temurin JDK 17 ZIP) stalled at `0 MB` in this environment.
- **Prepared D-Drive Install Commands (when network permits):**
  ```powershell
  $env:TEMP = "D:\EDUPREDICT_TEMP"
  $env:TMP = "D:\EDUPREDICT_TEMP"
  $env:PIP_CACHE_DIR = "D:\EDUPREDICT_TEMP\pip-cache"
  # Extract Eclipse Temurin JDK 17 to D:\tools\jdk17 and set:
  $env:JAVA_HOME = "D:\tools\jdk17"
  python -m pip install --target "D:\tools\py_packages" pyspark==3.5.4
  python spark/jobs/run_spark_pipeline.py
  ```
