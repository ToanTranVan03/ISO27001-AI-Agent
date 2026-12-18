"""Prepare and verify the source-only handoff for the saved A.8.8 criterion run."""

import argparse
import csv
import hashlib
import html
import io
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from agent_core.a8_assessment import digest
from agent_core.a88_criteria import CRITERIA, FAIL, MISSING, PASS, REQUIRED, VERSION
from datetime import datetime, timezone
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


def metadata(run, anchors, rubric_sha256=RUBRIC_SHA256):
    return {
        "schema": "a88-criterion-blind-v1", "run_id": run["job_id"],
        "assessment_id": run["assessment_id"], "asset_id": run["criterion_report"]["asset_id"],
        "rubric_version": VERSION, "rubric_sha256": rubric_sha256,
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


def open_packet(path, report_path, rubric_sha256=RUBRIC_SHA256):
    run, anchors = read_run(report_path)
    locked = metadata(run, anchors, rubric_sha256=rubric_sha256)
    expected = set(locked["sources"]) | {RUBRIC, GUIDE, FORM, MANIFEST}
    manifest = {**locked, "packet_sha256": digest(locked)}
    form = blank_form(manifest)
    manifest["form_sha256"] = sha256(form)
    with ZipFile(path) as archive:
        entries = archive.infolist()
        if (len(entries) != len(expected) or set(archive.namelist()) != expected
                or any(entry.file_size > MAX_MEMBER_BYTES for entry in entries)):
            raise ValueError("Danh sách tệp bàn giao không khớp gói đã khóa.")
        if (json.loads(archive.read(MANIFEST)) != manifest or sha256(archive.read(RUBRIC)) != rubric_sha256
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
            if instant(row["submitted_at"]) > datetime.now(timezone.utc):
                raise ValueError("submitted_at: giờ nộp ở tương lai.")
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


def checked_return(run, manifest, sources, returned, *, test_data=False, confirmed=False):
    """Keep fixture labels and unconfirmed labels out of expert statistics."""
    labels, issues = validate_return(returned, manifest, sources)
    trial = any(any(marker in row['reviewer'].casefold() for marker in ('codex', 'dữ liệu thử', 'fixture test'))
                for row in labels.values())
    if confirmed and (test_data or trial):
        raise ValueError('Không xác nhận phiếu thử/AI thành chuyên gia; dùng --test-data cho kiểm thử.')
    paired = labels if test_data or confirmed else {}
    paired_result = comparison(run,paired)
    return {
        'structurally_valid': len(labels), 'issues': issues, 'reviewer_confirmed': confirmed,
        'test_data': test_data, 'expert_labels': len(labels) if confirmed else 0,
        'test_labels': len(labels) if test_data else 0, 'returned_sha256': sha256(returned.read_bytes()),
        'expert_match_rate': paired_result['match_rate'] if confirmed else None,
        'comparison': paired_result,
    }


def write_comparison_output(path, packet, report_path, manifest, sources, result):
    """Export a coordinator-only report and exact original source bytes outside the ZIP."""
    path = path.resolve()
    folder = path.with_name(path.stem+'-sources')
    with ZipFile(packet) as archive:
        originals = {name: archive.read(name) for name in manifest['sources']}
        originals[RUBRIC] = archive.read(RUBRIC)
    for name in manifest['sources']:
        if sha256(originals[name]) != manifest['sources'][name]:
            raise ValueError('Nguồn xuất không khớp hash đã khóa.')
    originals['agent-report.json'] = report_path.read_bytes()
    if path.exists():
        previous = json.loads(path.read_text(encoding='utf-8'))
        if any(previous.get(key) != result.get(key) for key in ('packet_sha256','returned_sha256','test_data')):
            raise ValueError('Báo cáo khác phiếu/gói/chế độ; chọn tên đầu ra mới, giữ bản trước.')
    for name, raw in originals.items():
        target = folder/name
        if target.exists() and target.read_bytes() != raw:
            raise ValueError('Bản nguồn đã xuất khác hash; giữ nguyên để điều phối viên kiểm tra.')
    folder.mkdir(parents=True,exist_ok=True)
    for name, raw in originals.items():
        (folder/name).write_bytes(raw)
    result['source_files'] = {name: folder.name+'/'+name for name in originals}
    result['agent_report_sha256'] = sha256(originals['agent-report.json'])
    esc = lambda value: html.escape(str(value if value is not None else 'Chưa có'))
    names = {'periodic_vulnerability_scan':'Quét lỗ hổng định kỳ','os_patch_verification':'Xác minh bản vá hệ điều hành'}
    verdict = {PASS:'Đạt',FAIL:'Không đạt',MISSING:'Chưa đủ bằng chứng'}
    blocks = []
    for row in result['comparison']['rows']:
        fields = []
        for citation in (row['reviewer_citations'] or '').split(';'):
            if not citation.strip(): continue
            name, _, field = citation.strip().partition(':$')
            value = sources[name]
            for key, index in re.findall(r'\.([A-Za-z_][A-Za-z_0-9]*)|\[(\d+)\]',field):
                value = value[key] if key else value[int(index)]
            fields.append({'file':name,'field':'$'+field,'value':value})
        links = ''.join('<li><a target="_blank" rel="noopener" href="'+esc(result['source_files'][key+'.json'])+'">'+esc(key+'.json')+'</a><br>SHA-256: <code>'+esc(manifest['sources'][key+'.json'])+'</code></li>' for key in row['agent_sources'])
        relation = 'Đồng ý' if row['match'] is True else 'Bất đồng — giữ nguyên hai nhãn' if row['match'] is False else 'Chưa có nhãn đã xác nhận'
        blocks.append('<section id="'+esc(row['criterion'])+'"><h2>'+esc(names[row['criterion']])+' · '+relation+'</h2><p><code>'+esc(row['criterion'])+'</code></p>'
            '<p>Agent: <strong>'+esc(verdict.get(row['agent_conclusion'],row['agent_conclusion']))+'</strong> · Phiếu: <strong>'+esc(verdict.get(row['reviewer_conclusion'],row['reviewer_conclusion']))+'</strong></p>'
            '<p>Căn cứ Agent: '+esc(row['agent_rationale'])+'</p><p>Quy tắc rubric: '+esc(row['rubric_requirement'])+'</p>'
            '<p>Viện dẫn trên phiếu: '+esc(row['reviewer_citations'])+'</p><p>Lý do trên phiếu: '+esc(row['reviewer_rationale'])+'</p>'
            '<details><summary>Mở các trường được viện dẫn</summary><pre>'+esc(json.dumps(fields,ensure_ascii=False,indent=2))+'</pre></details><ul>'+links+'</ul></section>')
    mode='DỮ LIỆU THỬ — không tính nhãn chuyên gia' if result['test_data'] else 'Đối chiếu phiếu đã tiếp nhận'
    c=result['comparison']
    page=('<!doctype html><html lang="vi"><meta charset="utf-8"><title>A.8.8 · Đối chiếu phiếu</title>'
        '<style>body{font:18px/1.5 Arial;max-width:1100px;margin:24px auto;padding:16px}section{border:1px solid #cbd5e1;padding:16px;margin:16px 0}pre,code{white-space:pre-wrap;overflow-wrap:anywhere}a,summary{color:#075da8}summary{cursor:pointer}</style>'
        '<h1>A.8.8 · '+mode+'</h1><p>Lượt <code>'+esc(c['run_id'])+'</code></p>'
        '<p>Nhãn dùng để so: '+str(c['valid_labels'])+'/2 · Đồng ý: '+esc(c['matched'])+'/'+str(c['valid_labels'])+' · Nhãn chuyên gia thật: '+str(result['expert_labels'])+'/2.</p>'
        '<p>Bất đồng không làm mất một nhãn hợp lệ và không tự đổi kết luận của người chấm. Chỉ mở sau khi khóa phiếu; không gửi bảng này trong gói chấm mù.</p>'
        '<p><a href="'+esc(result['source_files'][RUBRIC])+'">Mở rubric gốc</a> · <a href="'+esc(result['source_files']['agent-report.json'])+'">Mở báo cáo Agent gốc</a> · <a href="'+esc(path.name)+'">Mở JSON đối chiếu</a></p>'+''.join(blocks)+'</html>')
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    path.with_suffix('.html').write_text(page,encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=Path("docs/a8-results/a88-criterion-edge-1201.json"))
    parser.add_argument("--rubric-sha256", default=RUBRIC_SHA256)
    commands = parser.add_subparsers(dest="command", required=True)
    export = commands.add_parser("export")
    check = commands.add_parser("check")
    for command in (export, check):
        command.add_argument("packet", type=Path)
    export.add_argument("baseline", type=Path)
    export.add_argument("rubric_zip", type=Path)
    check.add_argument("--returned", type=Path)
    mode = check.add_mutually_exclusive_group()
    mode.add_argument("--reviewer-confirmed", action="store_true",
                       help="Điều phối viên đã xác minh danh tính, chuyên môn và điều kiện chấm của phiếu thật.")
    mode.add_argument('--test-data',action='store_true',help='Đối chiếu dữ liệu thử riêng, không tính nhãn chuyên gia.')
    check.add_argument('--output',type=Path,help='Xuất JSON/HTML điều phối và bản sao nguồn gốc; lưu ngoài gói gửi người chấm.')
    args = parser.parse_args()
    if args.command == "export":
        write_packet(args.report, args.baseline, args.rubric_zip, args.packet)
    run, manifest, sources = open_packet(args.packet, args.report, rubric_sha256=args.rubric_sha256)
    output = {"packet_sha256": manifest["packet_sha256"], "zip_sha256": sha256(args.packet.read_bytes())}
    if getattr(args, "returned", None):
        output.update(checked_return(run,manifest,sources,args.returned,test_data=args.test_data,confirmed=args.reviewer_confirmed))
        if args.output:
            write_comparison_output(args.output,args.packet,args.report,manifest,sources,output)
    elif getattr(args,'output',None):
        parser.error('--output cần --returned để xuất bảng đối chiếu.')
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 1 if output.get("issues") else 0


if __name__ == "__main__":
    raise SystemExit(main())
