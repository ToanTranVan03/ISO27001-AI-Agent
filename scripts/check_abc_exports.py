"""Check the downloaded ABC report without assuming a per-subject reader ran."""

import argparse
import json
from pathlib import Path

from openpyxl import load_workbook
from pypdf import PdfReader

from scripts.check_training_exports import check as check_subjects


def check(path):
    path = Path(path)
    report = json.loads(path.read_text(encoding="utf-8"))
    if (report.get("control_record_report") or {}).get("subjects") is not None:
        return check_subjects(path)
    book = load_workbook(path.with_suffix(".xlsx"), read_only=True)
    metadata = dict(book.worksheets[0].values)
    text = "".join(page.extract_text() or "" for page in PdfReader(path.with_suffix(".pdf")).pages)
    for key in ("job_id", "assessment_id", "control_id", "conclusion"):
        assert metadata[key] == report[key], key
        assert str(report[key]) in text, key
    book.close()
    return {
        "passed": True,
        "job_id": report["job_id"],
        "subjects": None,
        "scope": "generic report metadata; no per-subject result was produced",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report")
    print(json.dumps(check(parser.parse_args().report)))
