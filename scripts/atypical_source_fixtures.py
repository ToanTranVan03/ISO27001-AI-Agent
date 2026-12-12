"""New layout fixture for explicit header review, not an expert benchmark."""

import argparse
import csv
from io import StringIO
from pathlib import Path

from openpyxl import load_workbook

from scripts.new_company_source_fixtures import dataset


def create(output: Path, assessment: str) -> None:
    dataset(37, "complete", assessment, output)
    for path in output.glob("*.xlsx"):
        book = load_workbook(path)
        source = book.active
        records = list(source.values)
        header, values = list(records[0]), records[1:]
        id_column = header.index("Staff ID")
        header[id_column] = "Employee reference"
        book.remove(source)
        for title, members in (("Miền A", values[:15]), ("Miền B", values[15:])):
            sheet = book.create_sheet(title)
            sheet.append(["NOVA37 · SYNTHETIC ROSTER · không phải hồ sơ vận hành"])
            sheet.append([])
            sheet.append(header)
            for row in members:
                sheet.append([str(v).replace("LAB-ORION", "LAB-NOVA") for v in row])
        book.save(path)
    for path in output.glob("*.csv"):
        rows = list(csv.reader(StringIO(path.read_text(encoding="utf-8"))))
        aliases = {
            "Staff ID": "Mã NV",
            "System": "HT",
            "Assessment Period": "Kỳ",
            "Course Status": "Trạng thái",
            "Training Score": "Điểm",
            "Completion Time": "Hoàn thành lúc",
            "Expiry Time": "Hết hạn lúc",
        }
        stream = StringIO()
        writer = csv.writer(stream)
        writer.writerow(["NOVA37 SYNTHETIC TRAINING EXPORT"])
        writer.writerow([])
        writer.writerow([aliases.get(v, v) for v in rows[0]])
        for row in rows[1:]:
            writer.writerow([v.replace("LAB-ORION", "LAB-NOVA") for v in row])
        path.write_text(stream.getvalue(), encoding="utf-8", newline="")
    for path in output.glob("*.json"):
        text = path.read_text(encoding="utf-8").replace("LAB-ORION", "LAB-NOVA")
        path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--assessment", required=True)
    args = parser.parse_args()
    create(args.output, args.assessment)
