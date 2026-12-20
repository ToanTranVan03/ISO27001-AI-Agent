"""Build a local, evidence-linked ABC handover from preserved acceptance outputs."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from html import escape
from pathlib import Path


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_pdf(output: Path, intro: str, rows: list[dict]) -> None:
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from backend.remediation_document_export import _unicode_font

    style = ParagraphStyle("abc", fontName=_unicode_font(), fontSize=10, leading=15)
    heading = ParagraphStyle("abc-heading", parent=style, fontSize=14, leading=20,
                             spaceBefore=8, spaceAfter=6)
    story = [Paragraph(escape(p.lstrip("# ")), heading if p.startswith("#") else style)
             for p in intro.split("\n\n")]
    for row in rows:
        text = (
            f"{row['control_id']} · {row.get('name', '')}: {row['actual']}. "
            f"Đáp án thiết kế: {row['expected']}. Mẫu đọc: {row['subjects']}. "
            f"Mã lượt: {row['job_id']}. Phạm vi: {row.get('sample_scope', '')}."
        )
        if row.get("after_actual"):
            text += f" Sau bổ sung: {row['after_actual']}; hành động: {row['action_state']}; thẩm định toàn control: {row['whole_review']}."
        story.extend((Spacer(1, 9), Paragraph(escape(text), style)))
    SimpleDocTemplate(str(output / "ABC_Bao_cao_mau.pdf")).build(story)


def build(roots: list[Path], output: Path) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    latest = {}
    attempts = []
    after = {}
    unindexed = []
    for root in roots:
        matrix = root / "record-matrix-56.json"
        if not matrix.exists():
            continue
        source_rows = json.loads(matrix.read_text(encoding="utf-8"))["results"]
        indexed = {row["control_id"] for row in source_rows}
        for raw in root.glob("abc-A.*-report.json"):
            cid = raw.name.removeprefix("abc-").removesuffix("-report.json")
            if cid not in indexed and "-after" not in cid:
                unindexed.append(dict(path=str(raw.resolve()), sha256=digest(raw)))
        proof = root / "abc-remediation-proof.json"
        if proof.exists():
            for item in json.loads(proof.read_text(encoding="utf-8")):
                after[item["control_id"]] = dict(
                    after_actual=item["after"]["conclusion"],
                    action_state=item["state"],
                    after_assessment_id=item["assessment_id"],
                    whole_review=item["review"].get("conclusion"),
                    remediation_proof=str(proof.resolve()),
                )
        for row in source_rows:
            raw = root / ("abc-" + row["control_id"] + "-report.json")
            report = json.loads(raw.read_text(encoding="utf-8"))
            detail = report.get("control_record_report") or {}
            item = dict(
                row,
                report_file=str(raw.resolve()),
                report_sha256=digest(raw),
                protocol=detail.get("protocol", "generic/no subject reader"),
                subjects=len(detail.get("subjects", [])),
                criteria=len(detail.get("criteria", [])),
                read_calls=sum(
                    str(e).startswith("REACT OBSERVE ") for e in report.get("audit_trail", [])
                ),
                trace=report.get("audit_trail", []),
                run_folder=str(root.resolve()),
            )
            attempts.append(item)
            latest[row["control_id"]] = item
    rows = sorted(
        latest.values(), key=lambda row: tuple(map(int, row["control_id"].split(".")[1:]))
    )
    for row in rows:
        row.update(after.get(row["control_id"], {}))
    summary = dict(
        protocol="abc-handover-v1",
        synthetic=True,
        expert_labels=0,
        controls_observed=len(rows),
        controls_total=56,
        matched_design=sum(r["matched"] for r in rows),
        attempts=len(attempts),
        unindexed_first_reports=unindexed,
        checklist_pass=11,
        checklist_total=15,
        scope="Representative research criteria on synthetic records, not full ISO audits",
        results=rows,
    )
    (output / "ket-qua.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    fields = [
        "control_id",
        "name",
        "case",
        "sample_scope",
        "protocol",
        "subjects",
        "criteria",
        "read_calls",
        "after_actual",
        "action_state",
        "whole_review",
        "after_assessment_id",
        "expected",
        "actual",
        "matched",
        "assessment_id",
        "job_id",
        "elapsed_wall_seconds",
        "report_file",
        "report_sha256",
    ]
    with (output / "ma-tran-56.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    intro = (
        "# Nghiệm thu doanh nghiệp ABC — dữ liệu mô phỏng\n\n"
        f"Đã mở và đánh giá {len(rows)}/56 control; khớp đáp án thiết kế "
        f"{summary['matched_design']}/{len(rows)}. Số này không phải tỷ lệ tuân thủ ISO hay điểm chuyên gia.\n\n"
        "150 nhân viên được khai báo; A.6.3 đối chiếu 150 hồ sơ, các control khác chỉ dùng mẫu đối tượng "
        "ghi trong từng báo cáo. Khai báo tài sản không chứng minh tài sản đó đã được đo.\n\n"
        "Thao tác tạo doanh nghiệp, nộp nguồn, chạy Agent, mở/tải báo cáo và reload qua Edge. "
        "149 dòng nhân sự còn lại và dữ liệu quản trị được nộp bằng API chính thức. "
        "Không phải mọi thao tác/role đã được bấm tay trên giao diện.\n\n"
        "Checklist giữ 11/15 PASS. AC06: chuyên gia 0/27; A.8.8: 0/2. "
        "AC03 và AC11 chưa đủ nguồn/quyền/môi trường. SoA thử là dự thảo, không thay quyết định vận hành.\n\n"
        "## Giới hạn và bảo toàn\n\n"
        "Giữ mọi kết quả lần đầu, kể cả lỗi runner và lượt Agent không thu nguồn. "
        "Các database thử đã dọn không có URL hồ sơ trực tuyến còn hiệu lực; dùng JSON/PDF/Excel/video "
        "được lưu và chạy lại bằng runner. Không ghép các mã đợt thành một hồ sơ duy nhất.\n\n"
        "## Bằng chứng theo control\n\n"
    )
    markdown = (
        intro
        + "| Control | Kết quả | Đáp án thiết kế | Đối tượng đọc | Báo cáo gốc |\n|---|---|---|---:|---|\n"
    )
    body = []
    for row in rows:
        url = Path(row["report_file"]).as_uri()
        markdown += f"| {row['control_id']} | {row['actual']} | {row['expected']} | {row['subjects']} | [{row['job_id']}]({url}) |\n"
        body.append(
            "<tr>"
            + "".join(
                f"<td>{escape(str(row.get(key, '')))}</td>"
                for key in ("control_id", "name", "actual", "expected", "subjects", "sample_scope")
            )
            + f'<td><a href="{escape(url)}">JSON · {escape(row["job_id"])}</a></td></tr>'
        )
    (output / "BAO_CAO_ABC.md").write_text(markdown, encoding="utf-8")
    links = []
    for raw in unindexed:
        path = Path(raw["path"])
        links.append(
            f'<li><a href="{escape(path.as_uri())}">Kết quả đầu chưa ghi vào ma trận: {escape(path.name)}</a></li>'
        )
    for root in roots:
        for pattern in (
            "abc-remediation-proof.json",
            "abc-business-handover.*",
            "abc-soa-final.json",
            "abc-videos/*.webm",
            "abc-chapters.json",
        ):
            for path in root.glob(pattern):
                links.append(
                    f'<li><a href="{escape(path.resolve().as_uri())}">{escape(root.name + "/" + path.name)}</a></li>'
                )
    html = '<!doctype html><html lang="vi"><meta charset="utf-8"><title>Nghiệm thu ABC</title><style>body{font:16px Arial;margin:32px;color:#172331}table{border-collapse:collapse;width:100%}td,th{border:1px solid #aaa;padding:9px;text-align:left}th{background:#edf1f5}a{color:#125699}p{line-height:1.6}</style><h1>Nghiệm thu doanh nghiệp ABC · MÔ PHỎNG</h1>'
    html += "".join(f"<p>{escape(p)}</p>" for p in intro.split("\n\n")[1:-1])
    html += (
        "<h2>Video và hồ sơ chu trình</h2><ul>"
        + "".join(links)
        + "</ul><h2>56 control — kết quả truy được về mã lượt</h2><table><tr><th>Control</th><th>Tên</th><th>Thực tế</th><th>Thiết kế</th><th>Đối tượng</th><th>Phạm vi mẫu</th><th>Nguồn gốc</th></tr>"
        + "".join(body)
        + "</table></html>"
    )
    (output / "ABC_Acceptance.html").write_text(html, encoding="utf-8")
    write_pdf(output, intro, rows)
    return {key: value for key, value in summary.items() if key != "results"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="append", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.run, args.output), ensure_ascii=False))
