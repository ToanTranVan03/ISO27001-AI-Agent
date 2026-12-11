"""Audit frozen model-only grading sheets; never import expert labels or change ACs."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

LOCKED_PACKETS = {
    "ac06": "b300b5bd9d354807206df1c55349415a2842fecaff68e11783c5c3c3d7e9e707",
    "a88": "9869df1d71b6b63a961f412a1371b9fca67eb0d7a129ac4f14386e7c31edf7ae",
}


def check_packet(folder: Path, name: str, entry: dict) -> dict:
    path = Path(entry["zip"])
    if sha(path) != LOCKED_PACKETS[name] or entry["sha256"] != LOCKED_PACKETS[name]:
        raise ValueError("Wrong locked ZIP: " + name)
    with ZipFile(path) as bundle:
        members = {n: bundle.read(n) for n in bundle.namelist() if not n.endswith("/")}
    if {n: hashlib.sha256(b).hexdigest() for n, b in members.items()} != entry["members"]:
        raise ValueError("Packet member hash changed")
    contents = {n: b.decode("utf-8-sig") for n, b in members.items()}
    if read(folder / f"{name}-packet.json") != contents:
        raise ValueError("Copied packet differs from original ZIP")
    prompt = (folder / f"{name}-prompt.txt").read_text(encoding="utf-8")
    if json.loads(prompt.split("GÓI CHẤM MÙ:\n", 1)[1]) != contents:
        raise ValueError("Judge input differs from blind ZIP")
    return contents


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_freeze(folder: Path, name: str) -> dict:
    freeze = read(folder / f"{name}-freeze.json")
    for file, expected in freeze["sha256"].items():
        if Path(file).name != file or sha(folder / file) != expected:
            raise ValueError("Frozen artifact changed: " + file)
    events = [
        json.loads(line)
        for line in (folder / f"{name}-events.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    items = [e["item"]["type"] for e in events if e["type"] == "item.completed"]
    if any(t not in ("agent_message", "reasoning") for t in items):
        raise ValueError("Judge used tools; blind context not accepted")
    if not any(e["type"] == "turn.completed" for e in events):
        raise ValueError("Judge did not complete")
    if next(e["thread_id"] for e in events if e["type"] == "thread.started") != freeze["thread_id"]:
        raise ValueError("Wrong thread ID")
    messages = [
        e["item"]["text"]
        for e in events
        if e["type"] == "item.completed" and e["item"]["type"] == "agent_message"
    ]
    if not messages or json.loads(messages[-1]) != read(folder / f"{name}-first.json"):
        raise ValueError("Frozen grade differs from the model response")
    command = read(folder / f"{name}-command.json")
    if any(flag not in command for flag in ("--ephemeral", "--ignore-user-config")):
        raise ValueError("Fresh-session configuration missing")
    if "resume" in command or "fork" in command or "project_doc_max_bytes=0" not in command:
        raise ValueError("Judge session not isolated")
    cwd = Path(command[command.index("-C") + 1]).resolve()
    if cwd.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Judge cwd is inside repository")
    if command[command.index("--model") + 1] != "gpt-6.2-astra":
        raise ValueError("Wrong second model")
    for feature in ("shell_tool", "unified_exec", "apps", "memories"):
        if not any(command[i : i + 2] == ["--disable", feature] for i in range(len(command) - 1)):
            raise ValueError("Judge feature enabled: " + feature)
    if freeze["review_type"] != "MODEL_TECHNICAL_ONLY" or freeze["human_expert_labels"] != 0:
        raise ValueError("Model sheet cannot be expert evidence")
    return freeze


def validate_ac06(rows: list[dict], cases: list[dict], criteria: list[str]) -> tuple[list, list]:
    answers = {c["case_id"]: c["answer"] for c in cases}
    expected = {(cid, criterion) for cid in answers for criterion in criteria}
    counts = Counter((r.get("case_id"), r.get("criterion")) for r in rows)
    valid, issues = [], []
    for index, row in enumerate(rows, 1):
        key = (row.get("case_id"), row.get("criterion"))
        problems = []
        if key not in expected:
            problems.append("unknown case_id/criterion")
        if counts[key] != 1:
            problems.append("duplicate case_id/criterion")
        if row.get("label") not in ("present", "absent", "unclear"):
            problems.append("invalid label")
        prefix = str(row.get("case_id")) + ".answer:"
        citation = row.get("citation", "")
        quote = citation[len(prefix) :].strip() if citation.startswith(prefix) else ""
        if not quote or quote not in answers.get(row.get("case_id"), ""):
            problems.append("citation not literal answer text")
        if not row.get("rationale", "").strip():
            problems.append("missing rationale")
        if problems:
            issues.append(dict(row=index, key=key, errors=problems))
        else:
            valid.append(row)
    for key in sorted(expected - set(counts)):
        issues.append(dict(key=key, errors=["missing row"]))
    return valid, issues


def pointer(document, path: str):
    if not path.startswith("/"):
        raise ValueError("Citation must use a JSON pointer")
    for part in path[1:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        document = document[int(part)] if isinstance(document, list) else document[part]
    return document


def validate_a88(rows: list[dict], sources: dict, criteria: list[str]) -> tuple[list, list]:
    counts = Counter(r.get("criterion") for r in rows)
    valid, issues = [], []
    for index, row in enumerate(rows, 1):
        errors = []
        if row.get("criterion") not in criteria or counts[row.get("criterion")] != 1:
            errors.append("unknown or duplicate criterion")
        if row.get("conclusion") not in ("Compliant", "Non-Compliant", "Insufficient Evidence"):
            errors.append("invalid conclusion")
        if not row.get("rationale", "").strip():
            errors.append("missing rationale")
        if not row.get("citations"):
            errors.append("missing citations")
        for cite in row.get("citations", []):
            try:
                actual = pointer(sources[cite["file"]], cite["field"])
                text = actual if isinstance(actual, str) else json.dumps(actual, ensure_ascii=False)
                if text != cite["value"]:
                    raise ValueError("wrong value")
            except (KeyError, IndexError, TypeError, ValueError):
                errors.append("invalid citation: " + str(cite))
        if errors:
            issues.append(dict(row=index, criterion=row.get("criterion"), errors=errors))
        else:
            valid.append(row)
    for key in sorted(set(criteria) - set(counts)):
        issues.append(dict(criterion=key, errors=["missing row"]))
    return valid, issues


def audit(folder: Path, ac06_system: Path, a88_report: Path) -> dict:
    # Refuse comparison until both first responses are frozen and tool-free.
    freezes = {name: check_freeze(folder, name) for name in ("ac06", "a88")}
    if freezes["ac06"]["thread_id"] == freezes["a88"]["thread_id"]:
        raise ValueError("Two packets must have separate fresh sessions")
    preflight = read(folder / "preflight.json")
    packets = {
        name: check_packet(folder, name, preflight["packets"][name]) for name in ("ac06", "a88")
    }
    ac = packets["ac06"]
    cases, rubric = json.loads(ac["cases.json"]), json.loads(ac["rubric.json"])
    grade = read(folder / "ac06-first.json")["rows"]
    valid, issues = validate_ac06(grade, cases, list(rubric["criteria"]))
    system = read(ac06_system)
    compared = []
    for row in valid:
        case = next(c for c in cases if c["case_id"] == row["case_id"])
        machine = system[hashlib.sha256(case["answer"].encode()).hexdigest()]
        if machine["question_sha256"] != hashlib.sha256(case["question"].encode()).hexdigest():
            raise ValueError("Question differs from the system snapshot")
        if machine["rubric"] != rubric["version"]:
            raise ValueError("Rubric differs from the system snapshot")
        raw = machine["model_assessment"]
        quotes = [e["quote"] for e in raw["raw"]["evidence"] if e["criterion"] == row["criterion"]]
        qwen_label = "present" if quotes else None
        keyword_label = "present" if machine["checks"][row["criterion"]] else "absent"
        compared.append(
            dict(
                **row,
                keyword_label=keyword_label,
                qwen_label=qwen_label,
                keyword_match=keyword_label == row["label"],
                qwen_match=qwen_label == row["label"] if qwen_label else None,
                qwen_quotes=quotes,
                qwen_quote_literal=all(q in case["answer"] for q in quotes) if quotes else None,
                qwen_status=raw["status"],
                qwen_run_id=raw["run_id"],
            )
        )
    (folder / "ac06-comparison-private.json").write_text(
        json.dumps(dict(rows=compared, issues=issues), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    cited = [r for r in compared if r["qwen_label"] is not None]
    ac_summary = dict(
        submitted=len(grade),
        valid=len(valid),
        required=27,
        invalid=len(grade) - len(valid),
        issues=issues,
        keyword_agreed=sum(r["keyword_match"] for r in compared),
        keyword_comparable=len(compared),
        qwen_agreed=sum(r["qwen_match"] for r in cited),
        qwen_comparable=len(cited),
        qwen_uncited=len(compared) - len(cited),
        qwen_nonliteral_cited=sum(not r["qwen_quote_literal"] for r in cited),
        qwen_all_human_review=all(r["qwen_status"] == "HUMAN_REVIEW" for r in compared),
        system_snapshot_sha256=sha(ac06_system),
        disagreement_keys=[
            dict(
                case_id=r["case_id"],
                criterion=r["criterion"],
                model_label=r["label"],
                qwen_label=r["qwen_label"],
            )
            for r in cited
            if not r["qwen_match"]
        ],
    )
    packet = packets["a88"]
    manifest = json.loads(packet["manifest.json"])
    sources = {n: json.loads(packet[n]) for n in manifest["sources"]}
    rows = read(folder / "a88-first.json")["rows"]
    valid, a88_issues = validate_a88(rows, sources, manifest["criteria"])
    run = read(a88_report)
    if run["job_id"] != manifest["run_id"]:
        raise ValueError("Wrong A.8.8 run")
    proposals = [
        json.loads(line.removeprefix("A88 CRITERIA MODEL PROPOSAL "))
        for line in run["audit_trail"]
        if line.startswith("A88 CRITERIA MODEL PROPOSAL ")
    ]
    first = {r["criterion_id"]: r for r in json.loads(proposals[0]["payload"])["criteria"]}
    final = {r["criterion_id"]: r for r in run["criterion_report"]["criteria"]}
    for row in final.values():
        for source in row["sources"]:
            name = source["evidence_id"] + ".json"
            if source["sha256"] != manifest["sources"][name]:
                raise ValueError("Agent used a different source snapshot")
    pairs = [
        dict(
            criterion=r["criterion"],
            model_conclusion=r["conclusion"],
            qwen_first=first[r["criterion"]]["conclusion"],
            agent_final=final[r["criterion"]]["conclusion"],
        )
        for r in valid
    ]
    a_summary = dict(
        submitted=len(rows),
        valid=len(valid),
        required=2,
        issues=a88_issues,
        qwen_agreed=sum(r["model_conclusion"] == r["qwen_first"] for r in pairs),
        qwen_comparable=len(pairs),
        final_agreed=sum(r["model_conclusion"] == r["agent_final"] for r in pairs),
        final_comparable=len(pairs),
        citations=sum(len(r["citations"]) for r in valid),
        run_id=run["job_id"],
        report_sha256=sha(a88_report),
        rows=pairs,
    )
    (folder / "a88-comparison-private.json").write_text(
        json.dumps(dict(rows=valid, issues=a88_issues), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return dict(
        protocol="second-model-blind-review-v1",
        author="Codex (orchestrator)",
        model_requested="gpt-6.2-astra",
        backend_weight_revision="NOT_EXPOSED",
        superiority_over_qwen="NOT_ESTABLISHED",
        base_sha=preflight["sha_base"],
        model_sessions={
            name: {
                k: f[k] for k in ("thread_id", "frozen_at", "actual_tool_calls", "usage", "sha256")
            }
            for name, f in freezes.items()
        },
        packet_sha256={k: v["sha256"] for k, v in preflight["packets"].items()},
        prompt_blind=True,
        training_data_independence="NOT_ESTABLISHED",
        human_expert_labels={"ac06": 0, "a88": 0},
        expert_agreement=None,
        checklist_pass=11,
        ac06=ac_summary,
        a88=a_summary,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--ac06-system", type=Path, required=True)
    parser.add_argument("--a88-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.folder, args.ac06_system, args.a88_report)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("ac06", "a88")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
