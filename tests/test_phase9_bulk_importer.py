import os
import sys
import json
import tempfile

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PIPE_DIR = os.path.join(BASE_DIR, "scripts", "data_pipeline")
if PIPE_DIR not in sys.path:
    sys.path.insert(0, PIPE_DIR)

from bulk_importer import detect_schema, load_tabular_file, validate_and_dedup_dataframe, extract_pdf_text_pages, run_bulk_dry_run


def test_csv_and_josaa_template():
    tpl = os.path.join(BASE_DIR, "data", "external", "josaa", "JOSAA_ORCR_TEMPLATE.csv")
    rep = run_bulk_dry_run(tpl)
    assert rep["schema_detected"] == "josaa_orcr"
    assert rep["valid_unique_rows"] == 1
    assert rep["rejected_rows"] == 0


def test_json_and_duplicate_rejection():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as tf:
        json.dump([
            {"college_name": "Valid College A", "state": "Maharashtra"},
            {"college_name": "Valid College A", "state": "Maharashtra"},
            {"college_name": "X", "state": "Maharashtra"},
        ], tf)
        path = tf.name
    try:
        df = load_tabular_file(path)
        assert detect_schema(df.columns) == "college_directory"
        valid, rejected, dups = validate_and_dedup_dataframe(df, "college_directory", "tmp.json")
        assert len(valid) == 1
        assert dups == 1
        assert len(rejected) == 1
    finally:
        os.remove(path)


def test_pdf_extraction():
    ini_pdf = os.path.join(BASE_DIR, "data", "external", "raw", "dohe_institutions_of_national_importance.pdf")
    if os.path.exists(ini_pdf):
        pages = extract_pdf_text_pages(ini_pdf)
        assert len(pages) == 37
        assert pages[0]["page"] == 1 and len(pages[0]["text"]) > 50
