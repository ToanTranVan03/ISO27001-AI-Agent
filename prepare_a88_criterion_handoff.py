"""Prepare and verify the source-only handoff for the saved A.8.8 criterion run."""

import argparse
import csv
import hashlib
import io
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from agent_core.a8_assessment import digest
from agent_core.a88_criteria import CRITERIA, FAIL, MISSING, PASS, REQUIRED, VERSION
from evidence_collectors.os_patch_preflight import instant

RUN_ID = "a8cb2edc-38c2-4595-94d0-6187422a44f5"
REPORT_SHA256 = "ac5fbd19c0f5b13390cfae391b4befdfbcd1cbfaec43494582c7c8a45e5d0599"
RUBRIC_SHA256 = "ae1b8f53c02661467713eaeeb3ca5e2d0ab91f146bd2daab04c2a5230b3bd6ef"
RUBRIC = "README-rubric.md"
FORM = "phieu-cham.csv"
GUIDE = "HUONG-DAN-NOP.md"
MANIFEST = "manifest.json"
LOCK_FIELDS = ("run_id", "packet_sha256", "rubric_version", "rubric_sha256", "criterion")
ANSWER_FIELDS = ("reviewer", "conclusion", "citations", "rationale",
                 "started_at", "submitted_at", "seen_agent_result")
FIELDS = LOCK_FIELDS + ANSWER_FIELDS
MAX_MEMBER_BYTES = 1_000_000
FIELD_PATH = re.compile(r"(?:\.[A-Za-z_][A-Za-z_0-9]*|\[\d+\])+")

INSTRUCTIONS = """# Giao chấm hai tiêu chí A.8.8

1. Giải nén gói và đọc `manifest.json`, ba tệp nguồn và `README-rubric.md`. Mã lượt có sẵn trong phiếu.
2. Mở bản sao `phieu-cham.csv` bằng Excel hoặc trình soạn CSV. Giữ cột và các mã đã điền sẵn.
3. Với mỗi tiêu chí, ghi họ tên hoặc mã người chấm ở `reviewer`, rồi điền `conclusion` bằng một trong
   ba giá trị `Compliant` (Đạt), `Non-Compliant` (Không đạt) hoặc `Insufficient Evidence` (Chưa đủ bằng chứng).
4. Trong `citations`, dùng tên tệp đúng trong gói và đường dẫn trường JSON theo mẫu
   `<tên-tệp>.json:$.observed_at`. Nếu dẫn nhiều trường, phân cách các viện dẫn bằng dấu chấm phẩy.
   Trong `rationale`, ghi dữ kiện đọc được, quy tắc rubric đã áp dụng và phần còn thiếu nếu có.
5. Ghi `started_at` và `submitted_at` theo ISO 8601 kèm múi giờ, ví dụ `2026-12-01T09:00:00+07:00`.
   Điền `seen_agent_result` là `no` nếu chưa xem kết quả Agent của đúng mã lượt này trước khi khóa phiếu,
   hoặc `yes` nếu đã xem. Ghi đúng điều kiện thực tế và lưu dưới dạng CSV UTF-8.
6. Gửi bản điền riêng cho điều phối viên. Nếu mới chấm một tiêu chí, để trống các ô trả lời của dòng còn lại.
"""


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_run(report_path):
    report = json.loads(report_path.read_text(encoding="utf-8"))
    if report["job_id"] != RUN_ID or report["control_id"] != "A.8.8" or report["status"] != "SUCCEEDED":
        raise ValueError("Báo cáo không thuộc lượt A.8.8 đã khóa.")
    if digest(report) != REPORT_SHA256:
        raise ValueError("Nội dung báo cáo khác bản của lượt đã khóa.")
    criterion_report = report["criterion_report"]
    rows = criterion_report["criteria"]
    if (criterion_report["rubric_version"] != VERSION or tuple(r["criterion_id"] for r in rows) != CRITERIA
            or any(r["gate"] != "accepted" or r["conclusion"] not in (PASS, FAIL, MISSING) for r in rows)):
        raise ValueError("Rubric hoặc các kết luận đã lưu không khớp lượt chấm.")
    anchors = {s["evidence_id"]: s["sha256"] for row in rows for s in row["sources"]}
    if (len(anchors) != 3 or set(report["evidence_ids"]) != set(anchors)
            or any(set(row["evidence_ids"]) != {s["evidence_id"] for s in row["sources"]} for row in rows)):
        raise ValueError("Báo cáo phải viện dẫn đúng ba nguồn đã khóa.")
    if any(not re.fullmatch(r"(?:WEB-[a-f0-9]{32}|LIVE-A88-[a-f0-9]{20})", key) for key in anchors):
        raise ValueError("Mã nguồn không đúng định dạng.")
    return report, anchors


def metadata(run, anchors):
    return {
        "schema": "a88-criterion-blind-v1", "run_id": run["job_id"],
        "assessment_id": run["assessment_id"], "asset_id": run["criterion_report"]["asset_id"],
        "rubric_version": VERSION, "rubric_sha256": RUBRIC_SHA256,
        "criteria": list(CRITERIA), "sources": {key + ".json": value for key, value in anchors.items()},
        "instructions_sha256": sha256(INSTRUCTIONS.encode()),
    }


def read_sources(run, anchors, baseline):
    live = {}
    for entry in run["audit_trail"]:
        if entry.startswith("REACT OBSERVE "):
            row = json.loads(entry.removeprefix("REACT OBSERVE "))
            for source in row.get("sources", []):
                key = source["evidence_id"]
                if key in anchors:
                    if key in live or row["assessment_id"] != run["assessment_id"] or row["control_id"] != "A.8.8":
                        raise ValueError("Nguồn LIVE bị trùng hoặc nằm ngoài đợt.")
                    live[key] = source["content"].encode("utf-8")
    sources = {key + ".json": (baseline.read_bytes() if key.startswith("WEB-") else live[key])
               for key in anchors}
    return sources


def locked_fields(manifest, criterion):
    return {**{key: manifest[key] for key in LOCK_FIELDS if key != "criterion"}, "criterion": criterion}


def blank_form(manifest):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(locked_fields(manifest, criterion) for criterion in CRITERIA)
    return output.getvalue().encode("utf-8-sig")


def verify_source(name, content, locked):
    if sha256(content) != locked["sources"][name]:
        raise ValueError(f"SHA-256 không khớp nguồn {name}.")
    source = json.loads(content)
    lab_source = name.startswith("WEB-")
    expected_keys = (
        {"kind", "assessment_id", "finding_id", "control_id", "scope", "container_id", "image_digest",
         "os_release", "dpkg_query_version", "probe_sha256", "advisory_sha256", "raw_probe",
         "inventory_nonempty", "no_critical_synthetic_match", "validated_history_runs",
         "periodicity_confirmed", "real_vulnerability_feed"}
        if lab_source else {"assessment_id", "asset_id", "image_digest", "observed_at", "output", "scope", "tool"}
    )
    id_key = "container_id" if lab_source else "asset_id"
    if (set(source) != expected_keys or source["assessment_id"] != locked["assessment_id"]
            or source[id_key] != locked["asset_id"] or (lab_source and source["control_id"] != "A.8.8")):
        raise ValueError(f"Định danh hoặc cấu trúc nguồn không khớp {name}.")
    return source


def write_packet(report_path, baseline, rubric_zip, output):
    run, anchors = read_run(report_path)
    locked = metadata(run, anchors)
    with ZipFile(rubric_zip) as archive:
        rubric = archive.read(RUBRIC)
    if sha256(rubric) != RUBRIC_SHA256:
        raise ValueError("Hash rubric khác bản a88-collab-rubric-v1 đã khóa.")
    sources = read_sources(run, anchors, baseline)
    for name, content in sources.items():
        verify_source(name, content, locked)
    manifest = {**locked, "packet_sha256": digest(locked)}
    form = blank_form(manifest)
    manifest["form_sha256"] = sha256(form)
    with ZipFile(output, "x", compression=ZIP_DEFLATED) as archive:
        for name, data in sorted(sources.items()):
            archive.writestr(name, data)
        archive.writestr(RUBRIC, rubric)
        archive.writestr(GUIDE, INSTRUCTIONS.encode())
        archive.writestr(FORM, form)
        archive.writestr(MANIFEST, json.dumps(manifest, ensure_ascii=False, indent=2).encode())


def open_packet(path, report_path):
    run, anchors = read_run(report_path)
    locked = metadata(run, anchors)
    expected = set(locked["sources"]) | {RUBRIC, GUIDE, FORM, MANIFEST}
    manifest = {**locked, "packet_sha256": digest(locked)}
    form = blank_form(manifest)
    manifest["form_sha256"] = sha256(form)
    with ZipFile(path) as archive:
        entries = archive.infolist()
        if (len(entries) != len(expected) or set(archive.namelist()) != expected
                or any(entry.file_size > MAX_MEMBER_BYTES for entry in entries)):
            raise ValueError("Danh sách tệp bàn giao không khớp gói đã khóa.")
        if (json.loads(archive.read(MANIFEST)) != manifest or sha256(archive.read(RUBRIC)) != RUBRIC_SHA256
                or archive.read(GUIDE) != INSTRUCTIONS.encode() or archive.read(FORM) != form):
            raise ValueError("Manifest, rubric, hướng dẫn hoặc mẫu phiếu không khớp bản đã khóa.")
        sources = {name: verify_source(name, archive.read(name), locked) for name in locked["sources"]}
    return run, manifest, sources


def check_citations(citations, sources):
    for item in citations.split(";"):
        name, _, path = item.strip().partition(":$")
        if name not in sources or not FIELD_PATH.fullmatch(path):
            raise ValueError("Viện dẫn cần đúng tên tệp và đường dẫn trường trong gói.")
        data = sources[name]
        try:
            for field, index in re.findall(r"\.([A-Za-z_][A-Za-z_0-9]*)|\[(\d+)\]", path):
                data = data[field] if field else data[int(index)]
        except (KeyError, IndexError, TypeError) as exc:
            raise ValueError("Trường viện dẫn không tồn tại trong tệp nguồn.") from exc


def validate_return(path, manifest, sources):
    if path.stat().st_size > MAX_MEMBER_BYTES:
        raise ValueError("Phiếu chấm vượt giới hạn kích thước.")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != list(FIELDS):
            raise ValueError("Cột phiếu chấm không khớp mẫu.")
        rows = list(reader)
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        raise ValueError("Một dòng CSV có số trường khác mẫu.")
    if not 1 <= len(rows) <= len(CRITERIA) or len({row["criterion"] for row in rows}) != len(rows):
        raise ValueError("Phiếu có mã tiêu chí trùng hoặc số dòng không hợp lệ.")
    if len({row["reviewer"].strip() for row in rows if row["reviewer"].strip()}) > 1:
        raise ValueError("Mỗi phiếu chỉ ghi một người chấm.")
    accepted, issues = {}, {}
    for row in rows:
        criterion = row["criterion"]
        try:
            if criterion not in CRITERIA or any(row[key] != value
                    for key, value in locked_fields(manifest, criterion).items()):
                raise ValueError("Sai mã lượt, mã tiêu chí, hash gói hoặc phiên bản/hash rubric.")
            if not any(row[field].strip() for field in ANSWER_FIELDS):
                continue
            if row["seen_agent_result"].strip().lower() != "no":
                raise ValueError("Cần xác nhận chưa xem kết quả Agent của lượt này.")
            if (row["conclusion"] not in (PASS, FAIL, MISSING) or not row["reviewer"].strip()
                    or len(row["rationale"].strip()) < 10):
                raise ValueError("Thiếu người chấm, kết luận hoặc lý do theo rubric.")
            if instant(row["started_at"]) > instant(row["submitted_at"]):
                raise ValueError("Thời điểm nộp trước thời điểm mở gói.")
            check_citations(row["citations"], sources)
        except ValueError as exc:
            issues[criterion] = str(exc)
        else:
            accepted[criterion] = row
    return accepted, issues


def comparison(run, labels):
    rows = []
    for agent in run["criterion_report"]["criteria"]:
        criterion = agent["criterion_id"]
        human = labels.get(criterion)
        rows.append({
            "criterion": criterion, "agent_conclusion": agent["conclusion"],
            "agent_sources": agent["evidence_ids"], "agent_rationale": agent["rationale"],
            "rubric_requirement": REQUIRED[criterion],
            "reviewer_conclusion": human["conclusion"] if human else None,
            "reviewer_citations": human["citations"] if human else None,
            "reviewer_rationale": human["rationale"] if human else None,
            "reviewer_elapsed_seconds": (
                (instant(human["submitted_at"]) - instant(human["started_at"])).total_seconds()
                if human else None
            ),
            "match": agent["conclusion"] == human["conclusion"] if human else None,
        })
    paired = [row for row in rows if row["reviewer_conclusion"] is not None]
    valid = len(paired)
    matched = sum(row["match"] for row in paired) if valid else None
    missing = [row for row in paired if row["reviewer_conclusion"] == MISSING]
    sufficient = [row for row in paired if row["reviewer_conclusion"] != MISSING]
    correct_missing = sum(row["agent_conclusion"] == MISSING for row in missing) if valid else None
    false_missing = sum(row["agent_conclusion"] == MISSING for row in sufficient) if valid else None
    reviewed = [labels[row["criterion"]] for row in paired]
    return {
        "run_id": run["job_id"], "total_criteria": len(CRITERIA), "valid_labels": valid,
        "matched": matched, "match_rate": matched / valid if valid else None,
        "missing_evidence": {
            "correct_missing": correct_missing, "reference_missing": len(missing),
            "correct_missing_rate": correct_missing / len(missing) if missing else None,
            "false_missing": false_missing, "reference_sufficient": len(sufficient),
            "false_missing_rate": false_missing / len(sufficient) if sufficient else None,
        },
        "control_comparison": None,
        "timing": {
            "agent_job_seconds": (
                instant(run["finished_at"]) - instant(run["started_at"])
            ).total_seconds(),
            "reviewer_elapsed_seconds": (
                max(instant(row["submitted_at"]) for row in reviewed)
                - min(instant(row["started_at"]) for row in reviewed)
            ).total_seconds() if reviewed else None,
            "comparable": False,
        },
        "rows": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=Path("docs/a8-results/a88-criterion-edge-1201.json"))
    commands = parser.add_subparsers(dest="command", required=True)
    export = commands.add_parser("export")
    check = commands.add_parser("check")
    for command in (export, check):
        command.add_argument("packet", type=Path)
    export.add_argument("baseline", type=Path)
    export.add_argument("rubric_zip", type=Path)
    check.add_argument("--returned", type=Path)
    check.add_argument("--reviewer-confirmed", action="store_true",
                       help="Điều phối viên đã xác minh danh tính, chuyên môn và điều kiện chấm của phiếu thật.")
    args = parser.parse_args()
    if args.command == "export":
        write_packet(args.report, args.baseline, args.rubric_zip, args.packet)
    run, manifest, sources = open_packet(args.packet, args.report)
    output = {"packet_sha256": manifest["packet_sha256"], "zip_sha256": sha256(args.packet.read_bytes())}
    if getattr(args, "returned", None):
        labels, issues = validate_return(args.returned, manifest, sources)
        output.update(structurally_valid=len(labels), issues=issues, reviewer_confirmed=args.reviewer_confirmed,
                      returned_sha256=sha256(args.returned.read_bytes()),
                      comparison=comparison(run, labels if args.reviewer_confirmed else {}))
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 1 if output.get("issues") else 0


if __name__ == "__main__":
    raise SystemExit(main())
