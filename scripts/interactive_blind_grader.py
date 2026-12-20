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
import io
import json
import os
import re
from collections.abc import Callable
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from zipfile import ZipFile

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
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def _load_draft(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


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
        raise ValueError(
            f"Trích dẫn phải là đoạn nguyên văn có thật trong câu trả lời {case_id}."
        )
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
        for idx, item in enumerate(data[:5]):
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
            raise ValueError(
                f"Viện dẫn '{item}' sai cú pháp hoặc tệp không nằm trong gói."
            )
        cursor: Any = sources[name]
        try:
            for field, index in re.findall(r"\.([A-Za-z_][A-Za-z_0-9]*)|\[(\d+)\]", path):
                cursor = cursor[field] if field else cursor[int(index)]
        except (KeyError, IndexError, TypeError) as exc:
            raise ValueError(f"Trường '{path}' không tồn tại trong '{name}'.") from exc
    return ";".join(items)


def grade_ac06(
    packet: Path,
    output: Path,
    *,
    input_fn: Callable[[str], str] = input,
    print_fn: Callable[[str], None] = print,
    clock_fn: Callable[[], datetime] = lambda: datetime.now(VN_TZ),
) -> Path:
    """Interactively grade all 9 AC06 cases (27 rows) from a locked blind ZIP."""
    with ZipFile(packet) as zf:
        cases: list[dict[str, str]] = json.loads(zf.read("cases.json").decode("utf-8"))
        rubric: dict[str, Any] = json.loads(zf.read("rubric.json").decode("utf-8"))
        template_rows = list(
            csv.DictReader(io.StringIO(zf.read("phieu-ac06.csv").decode("utf-8-sig")))
        )

    packet_id = template_rows[0]["packet_id"]
    criteria: dict[str, str] = rubric["criteria"]
    draft_file = _draft_path(output)
    draft = _load_draft(draft_file)

    if draft and draft.get("packet_id") == packet_id and isinstance(draft.get("rows"), dict):
        reviewer = str(draft["reviewer"])
        seen_system = str(draft["seen_system_result"])
        graded_rows: dict[str, dict[str, str]] = dict(draft["rows"])
        print_fn(
            f"[Khôi phục bản nháp] Đã có {len(graded_rows)}/27 dòng của '{reviewer}'."
        )
    else:
        print_fn("=== HỖ TRỢ CHẤM MÙ AC06 (9 CÂU × 3 TIÊU CHÍ = 27 Ý) ===")
        print_fn(f"Rubric: {rubric['version']} — {rubric.get('rule', '')}")
        reviewer = _prompt_non_empty(
            "Họ tên / mã định danh người chấm thật: ",
            min_len=2,
            input_fn=input_fn,
            print_fn=print_fn,
        )
        seen_system = _prompt_yes_no(
            "Bạn ĐÃ xem kết quả hệ thống/đáp án của bộ này trước khi chấm chưa? (no/yes): ",
            input_fn=input_fn,
            print_fn=print_fn,
        )
        graded_rows = {}

    for case in cases:
        cid = case["case_id"]
        if all(f"{cid}|{crit}" in graded_rows for crit in criteria):
            continue
        print_fn(f"\n--- {cid} ---")
        print_fn(f"Câu hỏi : {case['question']}")
        print_fn(f"Trả lời : {case['answer']}")
        started_at = _now_vn_iso(clock_fn)

        for crit, desc in criteria.items():
            key = f"{cid}|{crit}"
            if key in graded_rows:
                continue
            print_fn(f"\n  [{cid} · {crit}] {desc}")
            while True:
                raw_label = input_fn("  Nhãn (1=present, 2=absent, 3=unclear): ").strip().lower()
                if raw_label in AC06_LABEL_SHORTCUTS:
                    label = AC06_LABEL_SHORTCUTS[raw_label]
                    break
                print_fn("  [!] Chỉ chọn 1/2/3 hoặc present/absent/unclear.")

            while True:
                raw_cite = input_fn(
                    "  Trích nguyên văn từ câu trả lời (gõ * để trích cả câu): "
                ).strip()
                if raw_cite == "*":
                    raw_cite = case["answer"]
                try:
                    citation = format_ac06_citation(cid, raw_cite, case["answer"])
                    break
                except ValueError as exc:
                    print_fn(f"  [!] {exc}")

            rationale = _prompt_non_empty(
                "  Lý do ngắn gọn theo rubric: ",
                min_len=3,
                input_fn=input_fn,
                print_fn=print_fn,
            )
            submitted_at = _now_vn_iso(clock_fn)
            if datetime.fromisoformat(submitted_at) < datetime.fromisoformat(started_at):
                submitted_at = started_at

            graded_rows[key] = {
                "packet_id": packet_id,
                "case_id": cid,
                "criterion": crit,
                "reviewer": reviewer,
                "label": label,
                "citation": citation,
                "rationale": rationale,
                "started_at": started_at,
                "submitted_at": submitted_at,
                "seen_system_result": seen_system,
            }

        _save_draft(
            draft_file,
            {
                "packet_id": packet_id,
                "reviewer": reviewer,
                "seen_system_result": seen_system,
                "rows": graded_rows,
            },
        )
        print_fn(f"  [Đã lưu nháp sau {cid}: {len(graded_rows)}/27 dòng]")

    ordered = [graded_rows[f"{r['case_id']}|{r['criterion']}"] for r in template_rows]
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(AC06_FIELDS))
        writer.writeheader()
        writer.writerows(ordered)
    draft_file.unlink(missing_ok=True)
    print_fn(f"\n[HOÀN TẤT] Đã xuất phiếu AC06 chuẩn UTF-8 ({len(ordered)} dòng): {output}")
    return output


def grade_a88(
    packet: Path,
    output: Path,
    *,
    input_fn: Callable[[str], str] = input,
    print_fn: Callable[[str], None] = print,
    clock_fn: Callable[[], datetime] = lambda: datetime.now(VN_TZ),
) -> Path:
    """Interactively grade the 2 A.8.8 criteria from a locked blind ZIP."""
    with ZipFile(packet) as zf:
        manifest: dict[str, Any] = json.loads(zf.read("manifest.json").decode("utf-8"))
        rubric_text = zf.read("README-rubric.md").decode("utf-8")
        template_rows = list(
            csv.DictReader(io.StringIO(zf.read("phieu-cham.csv").decode("utf-8-sig")))
        )
        sources: dict[str, Any] = {
            name: json.loads(zf.read(name).decode("utf-8"))
            for name in sorted(manifest["sources"])
        }

    catalog: list[tuple[str, str]] = []
    for name, content in sources.items():
        for path, preview in enumerate_json_paths(content):
            catalog.append((f"{name}:${path}", preview))

    draft_file = _draft_path(output)
    draft = _load_draft(draft_file)
    packet_sha = manifest["packet_sha256"]

    if draft and draft.get("packet_sha256") == packet_sha and isinstance(draft.get("rows"), dict):
        reviewer = str(draft["reviewer"])
        seen_agent = str(draft["seen_agent_result"])
        graded_rows: dict[str, dict[str, str]] = dict(draft["rows"])
        print_fn(
            f"[Khôi phục bản nháp] Đã có {len(graded_rows)}/2 tiêu chí của '{reviewer}'."
        )
    else:
        print_fn("=== HỖ TRỢ CHẤM MÙ AC13 — A.8.8 (2 TIÊU CHÍ) ===")
        print_fn(rubric_text.strip())
        reviewer = _prompt_non_empty(
            "\nHọ tên / mã định danh người chấm thật: ",
            min_len=2,
            input_fn=input_fn,
            print_fn=print_fn,
        )
        seen_agent = _prompt_yes_no(
            "Bạn ĐÃ xem kết quả AI Agent của lượt này trước khi chấm chưa? (no/yes): ",
            input_fn=input_fn,
            print_fn=print_fn,
        )
        graded_rows = {}

    print_fn("\nDanh sách các trường JSON có thật trong 3 tệp nguồn:")
    for idx, (full_path, preview) in enumerate(catalog, 1):
        print_fn(f"  [{idx:02d}] {full_path} = {preview}")

    for tpl in template_rows:
        crit = tpl["criterion"]
        if crit in graded_rows:
            continue
        print_fn(f"\n--- Tiêu chí: {crit} ---")
        started_at = _now_vn_iso(clock_fn)

        while True:
            raw_conc = (
                input_fn(
                    "  Kết luận (1=Compliant, 2=Non-Compliant, 3=Insufficient Evidence): "
                )
                .strip()
                .lower()
            )
            if raw_conc in A88_CONCLUSION_SHORTCUTS:
                conclusion = A88_CONCLUSION_SHORTCUTS[raw_conc]
                break
            print_fn("  [!] Chỉ chọn 1/2/3 hoặc Compliant/Non-Compliant/Insufficient Evidence.")

        while True:
            raw_cite = input_fn(
                "  Chọn số thứ tự trường (vd: 1,5) hoặc nhập trực tiếp <file>.json:$.<field>;...: "
            ).strip()
            if re.fullmatch(r"\d+(?:\s*,\s*\d+)*", raw_cite):
                indices = [int(x.strip()) for x in raw_cite.split(",")]
                if any(not 1 <= i <= len(catalog) for i in indices):
                    print_fn(f"  [!] Số thứ tự phải trong khoảng 1..{len(catalog)}.")
                    continue
                candidate = ";".join(catalog[i - 1][0] for i in indices)
            else:
                candidate = raw_cite
            try:
                citations = verify_a88_citations(candidate, sources)
                break
            except ValueError as exc:
                print_fn(f"  [!] {exc}")

        rationale = _prompt_non_empty(
            "  Lý do theo rubric (tối thiểu 10 ký tự): ",
            min_len=10,
            input_fn=input_fn,
            print_fn=print_fn,
        )
        submitted_at = _now_vn_iso(clock_fn)
        if datetime.fromisoformat(submitted_at) < datetime.fromisoformat(started_at):
            submitted_at = started_at

        graded_rows[crit] = {
            "run_id": tpl["run_id"],
            "packet_sha256": tpl["packet_sha256"],
            "rubric_version": tpl["rubric_version"],
            "rubric_sha256": tpl["rubric_sha256"],
            "criterion": crit,
            "reviewer": reviewer,
            "conclusion": conclusion,
            "citations": citations,
            "rationale": rationale,
            "started_at": started_at,
            "submitted_at": submitted_at,
            "seen_agent_result": seen_agent,
        }
        _save_draft(
            draft_file,
            {
                "packet_sha256": packet_sha,
                "reviewer": reviewer,
                "seen_agent_result": seen_agent,
                "rows": graded_rows,
            },
        )
        print_fn(f"  [Đã lưu nháp sau {crit}: {len(graded_rows)}/2 tiêu chí]")

    ordered = [graded_rows[r["criterion"]] for r in template_rows]
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(A88_FIELDS))
        writer.writeheader()
        writer.writerows(ordered)
    draft_file.unlink(missing_ok=True)
    print_fn(f"\n[HOÀN TẤT] Đã xuất phiếu A.8.8 chuẩn UTF-8 ({len(ordered)} dòng): {output}")
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("ac06", "a88"):
        cmd = sub.add_parser(name)
        cmd.add_argument(
            "--packet", type=Path, required=True, help="Đường dẫn tệp ZIP gói chấm mù."
        )
        cmd.add_argument("--output", type=Path, required=True, help="Đường dẫn xuất tệp CSV UTF-8.")
    args = parser.parse_args()
    if args.command == "ac06":
        grade_ac06(args.packet, args.output)
    else:
        grade_a88(args.packet, args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
