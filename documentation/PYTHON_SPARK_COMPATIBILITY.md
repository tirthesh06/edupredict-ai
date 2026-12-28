# EduPredict AI — Python & Apache Spark Compatibility Report

- **Apache Spark / PySpark Target:** `3.5.4`
- **Official Python Compatibility (Spark 3.5.4):** Python `3.8` – `3.12` (Java `8` / `11` / `17`).
- **Python 3.11 Attempt on `D:`:** Downloaded `cpython-3.11.17-windows-x86_64-none` and created `D:\tools\py311_spark`, but Windows Application Control blocked execution of the newly downloaded unsigned `D:\tools\py311_spark\Scripts\python.exe` (`os error 4551`).
- **Compatibility Finding on Trusted `Python 3.13.3` + `Java 17`:**
  - `spark.createDataFrame(python_list)` hits a Python 3.13 Windows worker socket issue (`OSError: [WinError 10038]`).
  - **Working Solution:** Reading exported CSVs natively via Spark's JVM CSV reader (`spark.read.csv(..., header=True, inferSchema=True)`) and executing all DataFrame / Spark SQL aggregations inside the Spark 3.5.4 JVM (`local[*]`) runs cleanly with **exit code `0`** (`SPARK_EXIT=0`).
