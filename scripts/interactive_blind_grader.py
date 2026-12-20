"""Interactive CLI assistant for error-free blind grading of AC06 and A.8.8 packets.

Reads ONLY the locked blind ZIP packet provided via `--packet`. Never reads or displays
any AI Agent result, Qwen output, second-model label, or designer answer key.
Auto-saves a local draft after each graded item and writes UTF-8 CSV matching the exact
columns, citation syntax, and ISO 8601 +07:00 timestamps required by `receive_ac06.py`
and `prepare_a88_criterion_handoff.py`.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import tempfile
from collections.abc import Callable
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, BinaryIO
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import prepare_a88_criterion_handoff as a88  # noqa: E402
import receive_ac06  # noqa: E402

A88_ZIP_SHA = "9869df1d71b6b63a961f412a1371b9fca67eb0d7a129ac4f14386e7c31edf7ae"
A88_PACKET_ID = "9cac169ffc5b7ff8679b61238979ef422b7b5ba6146026400669b351b4919376"

VN_TZ = timezone(timedelta(hours=7))

AC06_FIELDS = (
    "packet_id",
    "case_id",
    "criterion",
    "reviewer",
    "label",
    "citation",
    "rationale",
    "started_at",
    "submitted_at",
    "seen_system_result",
)
AC06_LABEL_SHORTCUTS = {
    "1": "present",
    "2": "absent",
    "3": "unclear",
    "present": "present",
    "absent": "absent",
    "unclear": "unclear",
}

A88_FIELDS = (
    "run_id",
    "packet_sha256",
    "rubric_version",
    "rubric_sha256",
    "criterion",
    "reviewer",
    "conclusion",
    "citations",
    "rationale",
    "started_at",
    "submitted_at",
    "seen_agent_result",
)
A88_CONCLUSION_SHORTCUTS = {
    "1": "Compliant",
    "2": "Non-Compliant",
    "3": "Insufficient Evidence",
    "compliant": "Compliant",
    "non-compliant": "Non-Compliant",
    "insufficient evidence": "Insufficient Evidence",
}

FIELD_PATH_RE = re.compile(r"(?:\.[A-Za-z_][A-Za-z_0-9]*|\[\d+\])+")


def _now_vn_iso(clock_fn: Callable[[], datetime]) -> str:
    return clock_fn().astimezone(VN_TZ).isoformat(timespec="seconds")


def _draft_path(output: Path) -> Path:
    return output.with_name(output.name + ".draft.json")


def _save_draft(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(tmp, path)


def _load_draft(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Bản nháp phải là đối tượng JSON.")
        return data
    except (OSError, ValueError) as exc:
        raise ValueError("Bản nháp hỏng; giữ nguyên tệp và chọn đầu ra mới.") from exc


def _prompt_non_empty(
    prompt: str,
    *,
    min_len: int = 1,
    input_fn: Callable[[str], str],
    print_fn: Callable[[str], None],
) -> str:
    while True:
        val = input_fn(prompt).strip()
        if len(val) >= min_len:
            return val
        print_fn(f"  [!] Cần nhập tối thiểu {min_len} ký tự.")


def _prompt_yes_no(
    prompt: str,
    *,
    input_fn: Callable[[str], str],
    print_fn: Callable[[str], None],
) -> str:
    while True:
        raw = input_fn(prompt).strip().lower()
        if raw in ("no", "n", "khong", "không"):
            return "no"
        if raw in ("yes", "y", "co", "có"):
            return "yes"
        print_fn("  [!] Chỉ nhập 'no' (chưa xem) hoặc 'yes' (đã xem).")


def format_ac06_citation(case_id: str, raw_quote: str, answer: str) -> str:
    """Validate verbatim excerpt in `answer` and return `<case_id>.answer: <quote>`."""
    prefix = f"{case_id}.answer:"
    text = raw_quote.strip()
    quote = text[len(prefix) :].strip() if text.startswith(prefix) else text
    if not quote or quote not in answer:
        raise ValueError(f"Trích dẫn phải là đoạn nguyên văn có thật trong câu trả lời {case_id}.")
    return f"{prefix} {quote}"


def enumerate_json_paths(data: Any, prefix: str = "") -> list[tuple[str, str]]:
    """List concrete JSONPath leaf/object paths (`$.field.sub`) for reviewer selection."""
    results: list[tuple[str, str]] = []
    if isinstance(data, dict):
        for key, value in data.items():
            if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", str(key)):
                continue
            path = f"{prefix}.{key}"
            if isinstance(value, (dict, list)) and value:
                results.append((path, f"<{type(value).__name__}>"))
                results.extend(enumerate_json_paths(value, path))
            else:
                preview = str(value).replace("\n", " ")[:70]
                results.append((path, preview))
    elif isinstance(data, list):
        for idx, item in enumerate(data):
            path = f"{prefix}[{idx}]"
            if isinstance(item, (dict, list)) and item:
                results.extend(enumerate_json_paths(item, path))
            else:
                preview = str(item).replace("\n", " ")[:70]
                results.append((path, preview))
    return results


def verify_a88_citations(citations: str, sources: dict[str, Any]) -> str:
    """Validate `<filename>.json:$.<path>` entries against the 3 locked source JSONs."""
    items = [item.strip() for item in citations.split(";") if item.strip()]
    if not items:
        raise ValueError("Cần ít nhất một viện dẫn hợp lệ.")
    for item in items:
        name, sep, path = item.partition(":$")
        if not sep or name not in sources or not FIELD_PATH_RE.fullmatch(path):
            raise ValueError(f"Viện dẫn '{item}' sai cú pháp hoặc tệp không nằm trong gói.")
        cursor: Any = sources[name]
        try:
            for field, index in re.findall(r"\.([A-Za-z_][A-Za-z_0-9]*)|\[(\d+)\]", path):
                cursor = cursor[field] if field else cursor[int(index)]
        except (KeyError, IndexError, TypeError) as exc:
            raise ValueError(f"Trường '{path}' không tồn tại trong '{name}'.") from exc
    return ";".join(items)


def load_locked_packet(kind: str, packet: Path) -> dict[str, Any]:
    """Reuse the locked intake validators; never expose comparison results."""
    if kind not in ("ac06", "a88"):
        raise ValueError("Bộ chấm không được hỗ trợ.")
    expected_sha = receive_ac06.LOCKED_SHA if kind == "ac06" else A88_ZIP_SHA
    if hashlib.sha256(packet.read_bytes()).hexdigest() != expected_sha:
        raise ValueError("SHA-256 ZIP không khớp gói nghiên cứu đã khóa.")
    if kind == "ac06":
        manifest, cases, rubric, _ = receive_ac06.load_packet(packet, expected_sha)
        with ZipFile(packet) as archive:
            names = archive.namelist()
            expected = set(manifest["sha256"]) | {"manifest.json"}
            if len(names) != len(expected) or set(names) != expected:
                raise ValueError("Danh sách thành phần không khớp manifest.")
            templates = list(
                csv.DictReader(io.StringIO(archive.read("phieu-ac06.csv").decode("utf-8-sig")))
            )
        if len(cases) != 9 or rubric["version"] != "project-phishing-awareness-v1":
            raise ValueError("Sai bộ câu hỏi hoặc phiên bản rubric AC06.")
        return {
            "kind": kind,
            "sha": expected_sha,
            "version": rubric["version"],
            "id": manifest["packet_id"],
            "templates": templates,
            "cases": {c["case_id"]: c for c in cases},
            "rubric": rubric,
            "fields": AC06_FIELDS,
            "sources": {},
        }
    with ZipFile(packet) as archive:
        manifest = json.loads(archive.read(a88.MANIFEST))
        expected = set(manifest["sources"]) | {a88.MANIFEST, a88.RUBRIC, a88.GUIDE, a88.FORM}
        if (
            len(archive.namelist()) != len(expected)
            or set(archive.namelist()) != expected
            or any(e.file_size > a88.MAX_MEMBER_BYTES for e in archive.infolist())
        ):
            raise ValueError("Danh sách thành phần A.8.8 không khớp gói đã khóa.")
        if (
            manifest["packet_sha256"] != A88_PACKET_ID
            or manifest["run_id"] != a88.RUN_ID
            or manifest["rubric_version"] != a88.VERSION
            or manifest["rubric_sha256"] != a88.RUBRIC_SHA256
            or a88.sha256(archive.read(a88.RUBRIC)) != a88.RUBRIC_SHA256
            or archive.read(a88.GUIDE) != a88.INSTRUCTIONS.encode()
            or archive.read(a88.FORM) != a88.blank_form(manifest)
            or a88.sha256(archive.read(a88.FORM)) != manifest["form_sha256"]
        ):
            raise ValueError("Sai định danh, rubric, hướng dẫn hoặc mẫu A.8.8 đã khóa.")
        sources = {
            name: a88.verify_source(name, archive.read(name), manifest)
            for name in manifest["sources"]
        }
        templates = list(csv.DictReader(io.StringIO(archive.read(a88.FORM).decode("utf-8-sig"))))
        rubric_text = archive.read(a88.RUBRIC).decode("utf-8")
    return {
        "kind": kind,
        "sha": expected_sha,
        "version": manifest["rubric_version"],
        "id": manifest["packet_sha256"],
        "templates": templates,
        "rubric": rubric_text,
        "sources": sources,
        "fields": A88_FIELDS,
    }


def _row_key(template: dict[str, str], kind: str) -> str:
    return (template["case_id"] + "|" if kind == "ac06" else "") + template["criterion"]


def _validate_row(
    row: Any, tpl: dict[str, str], data: dict[str, Any], reviewer: str, seen: str
) -> None:
    if not isinstance(row, dict) or set(row) != set(data["fields"]):
        raise ValueError("Bản nháp có dòng thiếu hoặc thừa cột.")
    if any(not isinstance(v, str) for v in row.values()):
        raise ValueError("Giá trị trong phiếu phải là chuỗi.")
    kind = data["kind"]
    identity = ("packet_id", "case_id", "criterion") if kind == "ac06" else a88.LOCK_FIELDS
    if any(row[k] != tpl[k] for k in identity) or row["reviewer"] != reviewer:
        raise ValueError("Bản nháp sai mã dòng, bộ chấm hoặc người chấm.")
    seen_key = "seen_system_result" if kind == "ac06" else "seen_agent_result"
    if row[seen_key] != seen or seen not in ("yes", "no"):
        raise ValueError("Khai báo đã xem kết quả không khớp bản nháp.")
    label = row["label" if kind == "ac06" else "conclusion"]
    labels = (
        ("present", "absent", "unclear")
        if kind == "ac06"
        else tuple(A88_CONCLUSION_SHORTCUTS.values())
    )
    if label not in labels or len(row["rationale"].strip()) < (3 if kind == "ac06" else 10):
        raise ValueError("Nhãn hoặc lý do trong bản nháp không hợp lệ.")
    if kind == "ac06":
        cid = tpl["case_id"]
        if (
            format_ac06_citation(cid, row["citation"], data["cases"][cid]["answer"])
            != row["citation"]
        ):
            raise ValueError("Viện dẫn trong bản nháp chưa đúng định dạng.")
    else:
        verify_a88_citations(row["citations"], data["sources"])
    try:
        start = datetime.fromisoformat(row["started_at"])
        end = datetime.fromisoformat(row["submitted_at"])
        if (
            start.utcoffset() != timedelta(hours=7)
            or end.utcoffset() != timedelta(hours=7)
            or end < start
            or end > datetime.now(VN_TZ)
        ):
            raise ValueError()
    except (ValueError, TypeError) as exc:
        raise ValueError("Giờ chấm phải thực tế, có +07:00 và đúng thứ tự.") from exc


def _publish_csv(output: Path, fields: tuple[str, ...], rows: list[dict[str, str]]) -> None:
    """Publish a complete fsynced file atomically, without replacing an existing form."""
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="", dir=output.parent, delete=False
        ) as stream:
            temporary = Path(stream.name)
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, output)  # Atomic no-clobber on NTFS and POSIX filesystems.
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _acquire_session(path: Path) -> BinaryIO:
    """OS lock is automatically released even when the terminal/process dies."""
    stream = path.open("a+b")
    if path.stat().st_size == 0:
        stream.write(b"0")
        stream.flush()
    stream.seek(0)
    try:
        if sys.platform == "win32":
            import msvcrt

            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as exc:
        stream.close()
        raise ValueError(
            "Phiếu đang được mở ở phiên khác; đóng phiên đó trước khi tiếp tục."
        ) from exc
    return stream


def grade(
    kind: str,
    packet: Path,
    output: Path,
    *,
    reviewer: str | None = None,
    input_fn: Callable[[str], str] = input,
    print_fn: Callable[[str], None] = print,
    clock_fn: Callable[[], datetime] = lambda: datetime.now(VN_TZ),
) -> Path:
    """Human-only interactive grading; no model calls and no expert ledger writes."""
    if output.exists():
        raise ValueError("CSV đã tồn tại; giữ nguyên phiếu gốc và chọn tên đầu ra mới.")
    data = load_locked_packet(kind, packet)
    reviewer = (
        reviewer
        or _prompt_non_empty(
            "Họ tên hoặc mã người chấm (nhập lại đúng mã khi tiếp tục): ",
            min_len=2,
            input_fn=input_fn,
            print_fn=print_fn,
        )
    ).strip()
    if len(reviewer) < 2:
        raise ValueError("Cần tên hoặc mã người chấm ít nhất 2 ký tự.")
    output.parent.mkdir(parents=True, exist_ok=True)
    lock = output.with_name(output.name + ".lock")
    guard = _acquire_session(lock)
    try:
        if output.exists():
            raise ValueError("CSV đã được chốt ở phiên khác; không ghi đè.")
        draft_path = _draft_path(output)
        binding = {
            "kind": kind,
            "zip_sha256": data["sha"],
            "packet_id": data["id"],
            "rubric_version": data["version"],
            "reviewer": reviewer,
        }
        draft = _load_draft(draft_path)
        rows: dict[str, dict[str, str]] = {}
        templates = data["templates"]
        by_key = {_row_key(t, kind): t for t in templates}
        if draft is not None:
            if (
                draft.get("binding") != binding
                or not isinstance(draft.get("rows"), dict)
                or draft.get("seen") not in ("yes", "no")
            ):
                raise ValueError("Bản nháp sai người chấm, gói, phiên bản hoặc cấu trúc.")
            seen = draft["seen"]
            rows = draft["rows"]
            for key, row in rows.items():
                if key not in by_key:
                    raise ValueError("Bản nháp có mã dòng ngoài bộ chấm.")
                _validate_row(row, by_key[key], data, reviewer, seen)
            print_fn(f"Đã khôi phục {len(rows)}/{len(templates)} ý của {reviewer}.")
        else:
            seen = _prompt_yes_no(
                "Đã xem kết quả hệ thống/đáp án trước khi chấm? (no/yes): ",
                input_fn=input_fn,
                print_fn=print_fn,
            )
        print_fn("Chỉ dùng đề, rubric và nguồn trong gói. Không có đáp án AI trong màn hình này.")
        print_fn(
            json.dumps(data["rubric"], ensure_ascii=False, indent=2)
            if kind == "ac06"
            else data["rubric"]
        )
        if kind == "a88":
            for name, content in data["sources"].items():
                print_fn(f"\nNguồn: {name}\n" + json.dumps(content, ensure_ascii=False, indent=2))
        while True:
            missing = [key for key in by_key if key not in rows]
            print_fn(
                f"\nTiến độ: {len(rows)}/{len(templates)}; còn thiếu: "
                + (", ".join(missing) or "không")
            )
            command = input_fn(
                "Enter=ý tiếp; sửa <mã dòng>; xem <mã dòng>; lưu=thoát; chốt=xuất CSV: "
            ).strip()
            if command == "lưu":
                _save_draft(draft_path, {"binding": binding, "seen": seen, "rows": rows})
                return draft_path
            if command == "chốt":
                if missing:
                    print_fn("Chưa đủ dòng; tiếp tục chấm các ý còn thiếu.")
                    continue
                for key, row in rows.items():
                    _validate_row(row, by_key[key], data, reviewer, seen)
                _publish_csv(output, data["fields"], [rows[key] for key in by_key])
                print_fn(
                    f"Đã chốt {len(rows)} dòng: {output}. Bản nháp được giữ riêng để truy vết."
                )
                return output
            key = (
                command.partition(" ")[2]
                if command.startswith(("sửa ", "xem "))
                else (missing[0] if not command and missing else "")
            )
            if key not in by_key:
                print_fn("Nhập đúng mã dòng trong tiến độ; gõ chốt khi đã kiểm xong.")
                continue
            if command.startswith("xem "):
                print_fn(
                    json.dumps(
                        rows.get(key, {"trạng thái": "chưa chấm"}), ensure_ascii=False, indent=2
                    )
                )
                continue
            tpl = by_key[key]
            print_fn(f"\nĐang chấm {key}")
            if kind == "ac06":
                case = data["cases"][tpl["case_id"]]
                print_fn(f"Câu hỏi: {case['question']}\nCâu trả lời: {case['answer']}")
                print_fn(data["rubric"]["criteria"][tpl["criterion"]])
            start = _now_vn_iso(clock_fn)
            shortcuts = AC06_LABEL_SHORTCUTS if kind == "ac06" else A88_CONCLUSION_SHORTCUTS
            while True:
                raw = (
                    input_fn(
                        "Nhãn 1/2/3 "
                        + (
                            "(có ý/thiếu ý/chưa rõ): "
                            if kind == "ac06"
                            else "(Đạt/Không đạt/Chưa đủ bằng chứng): "
                        )
                    )
                    .strip()
                    .lower()
                )
                if raw in shortcuts:
                    label = shortcuts[raw]
                    break
                print_fn("Nhãn không hợp lệ; nhập 1/2/3 hoặc tên nhãn trong rubric.")
            while True:
                raw = input_fn(
                    "Viện dẫn nguyên văn (*=cả câu AC06), hoặc file.json:$.field;...: "
                ).strip()
                try:
                    if kind == "ac06":
                        answer = data["cases"][tpl["case_id"]]["answer"]
                        citation = format_ac06_citation(
                            tpl["case_id"], answer if raw == "*" else raw, answer
                        )
                    else:
                        citation = verify_a88_citations(raw, data["sources"])
                    break
                except ValueError as exc:
                    print_fn(str(exc))
            rationale = _prompt_non_empty(
                "Lý do theo rubric: ",
                min_len=3 if kind == "ac06" else 10,
                input_fn=input_fn,
                print_fn=print_fn,
            )
            row = {field: tpl.get(field, "") for field in data["fields"]}
            row.update(
                reviewer=reviewer,
                rationale=rationale,
                started_at=start,
                submitted_at=_now_vn_iso(clock_fn),
            )
            row.update(
                {
                    "label" if kind == "ac06" else "conclusion": label,
                    "citation" if kind == "ac06" else "citations": citation,
                    "seen_system_result" if kind == "ac06" else "seen_agent_result": seen,
                }
            )
            _validate_row(row, tpl, data, reviewer, seen)
            rows[key] = row
            _save_draft(draft_path, {"binding": binding, "seen": seen, "rows": rows})
    finally:
        guard.close()  # Keep the tiny lock inode to avoid concurrent unlink/recreate races.


def grade_ac06(packet: Path, output: Path, **kwargs: Any) -> Path:
    return grade("ac06", packet, output, **kwargs)


def grade_a88(packet: Path, output: Path, **kwargs: Any) -> Path:
    return grade("a88", packet, output, **kwargs)


def main() -> int:
    parser = argparse.ArgumentParser(description="Chấm mù bằng người thật; không tự chấm bằng AI.")
    parser.add_argument("command", choices=("ac06", "a88"))
    parser.add_argument("--packet", type=Path, required=True, help="ZIP nghiên cứu đã khóa")
    parser.add_argument("--output", type=Path, required=True, help="CSV mới, nằm ngoài Git")
    parser.add_argument("--reviewer", help="Tên/mã người chấm, phải khớp khi tiếp tục bản nháp")
    args = parser.parse_args()
    try:
        grade(args.command, args.packet, args.output, reviewer=args.reviewer)
    except (ValueError, OSError, KeyError) as exc:
        print(f"Không thể tiếp tục: {exc}", file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\nĐã dừng. Các ý đã lưu vẫn còn trong bản nháp; chạy lại cùng lệnh để tiếp tục.")
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
