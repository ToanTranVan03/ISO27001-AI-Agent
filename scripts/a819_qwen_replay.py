"""Replay the four sealed A.8.19 Docker cases through the main LangGraph with local Qwen."""

import argparse
import hashlib
import html
import json
import os
from pathlib import Path
from uuid import uuid4

import httpx
import ollama

from agent_core.a8_assessment import catalog
from agent_core import a819_catalog
from agent_core.graph_builder import build_iso_agent_graph, node_verify
from lab_a8.verify_a819 import CASES, INSTALL_CHECK, PACKAGE_CHECK
from scripts.compare_debian_inventory import archive, measure


MODEL = "qwen2.5:7b"
HOST = "http://127.0.0.1:11434"
STATUS = {True: "Compliant", False: "Non-Compliant", None: "Insufficient Evidence"}
LABELS = {
    "Compliant": "Đạt", "Non-Compliant": "Không đạt",
    "Insufficient Evidence": "Chưa đủ bằng chứng", None: "Không có kết luận",
}
SITUATIONS = {
    "approved": "Danh mục còn hiệu lực và quyền đúng",
    "outside-list": "Phiên bản ngoài danh mục còn hiệu lực",
    "expired-catalog": "Danh mục hết hiệu lực",
    "out-of-scope-write": "Tài khoản thường có quyền ghi ngoài phạm vi",
}
RUBRICS = {
    PACKAGE_CHECK: {
        "Compliant": "Chỉ chấm installed_software_approved. Gói đã cài khớp tên và phiên bản được cho phép "
                     "trong danh mục cùng tài sản, tại thời điểm inventory.finished_at. "
                     "Khoảng hiệu lực là effective_at <= finished_at < expires_at. "
                     "Danh mục hết hạn, chưa có hiệu lực, sai phạm vi hoặc thiếu dữ kiện là Insufficient Evidence. "
                     "Viện dẫn inventory và catalog cho mọi kết luận của tiêu chí này.",
        "Non-Compliant": "Danh mục đúng tài sản và gói đang có hiệu lực, nhưng loại phiên bản đang cài.",
        "Partially Compliant": "Không dùng cho một tiêu chí.",
    },
    INSTALL_CHECK: {
        "Compliant": "Chỉ chấm installation_restricted trên thư mục đã thử. Với hai tài khoản phân biệt trên "
                     "cùng tài sản, test_w_rc=0 là ghi được, 1 là từ chối. Tài khoản authorized_installer có "
                     "quyền ghi và regular_user bị từ chối. Thiếu phép thử hợp lệ hoặc đối chứng không xác "
                     "nhận quyền của authorized_installer là Insufficient Evidence. "
                     "Viện dẫn probe cho mọi kết luận của tiêu chí này.",
        "Non-Compliant": "Phép thử hợp lệ cho thấy regular_user có quyền ghi ngoài phạm vi.",
        "Partially Compliant": "Không dùng cho một tiêu chí.",
    },
}
ARTIFACTS = {
    "inventory": ("package-inventory.json", ("$.asset_id", "$.package", "$.raw", "$.finished_at")),
    "catalog": ("lab-catalog.json", ("$.catalogs[{index}].asset_id", "$.catalogs[{index}].package",
                                    "$.catalogs[{index}].approved_version", "$.catalogs[{index}].effective_at",
                                    "$.catalogs[{index}].expires_at")),
    "probe": ("write-probes.json", ("$['{case}'].asset_id", "$['{case}'].directory",
                                     "$['{case}'].accounts[*].role", "$['{case}'].accounts[*].uid",
                                     "$['{case}'].accounts[*].test_w_rc", "$['{case}'].accounts[*].stderr",
                                     "$['{case}'].accounts[*].observed_at")),
}


def read_bundle(directory, receipt):
    proof = json.loads(receipt.read_bytes())
    if proof["scope"] != "SYNTHETIC_ISOLATED_TEST_ONLY":
        raise ValueError("Expected an isolated lab receipt")
    names = ["report.json", *(filename for filename, _ in ARTIFACTS.values())]
    expected_hashes = {row["name"]: row["sha256"] for row in proof["sources"]}
    data, hashes = {}, {}
    for name in names:
        raw = (directory / name).read_bytes()
        hashes[name] = hashlib.sha256(raw).hexdigest()
        if hashes[name] != expected_hashes.get(name):
            raise ValueError(f"SHA-256 mismatch: {name}")
        data[name] = json.loads(raw)
    report = data["report.json"]
    live = next(control for control in catalog("live") if control["control_id"] == "A.8.19")
    inventory = data["package-inventory.json"]
    asset = inventory["asset_id"]
    if asset != report["asset_id"] or asset != proof["package"]["asset_id"]:
        raise ValueError("Different asset across the receipt, report or inventory")
    if report["control_id"] != "A.8.19" or report["rubric_version"] != live["rubric_version"]:
        raise ValueError("Unexpected control or rubric version")
    if report["snapshot_before"] != report["snapshot_after"] or not report["passed"]:
        raise ValueError("Docker report lacks a passing, unchanged asset snapshot")
    return data, hashes


def project_case(data, case, policy_version, blind_id):
    inventory = data["package-inventory.json"]
    index, policy = next((i, row) for i, row in enumerate(data["lab-catalog.json"]["catalogs"])
                         if row["version"] == policy_version)
    rights = data["write-probes.json"][case]
    if policy["asset_id"] != inventory["asset_id"] or rights["asset_id"] != inventory["asset_id"]:
        raise ValueError("Case sources must refer to one asset")
    # Catalog versions and directory names in the archive include scenario labels.
    # Keep their original JSON locators in provenance outside the model input.
    observed = {
        "inventory": {key: inventory[key] for key in ("asset_id", "package", "raw", "finished_at")},
        "catalog": {key: policy[key] for key in ("asset_id", "package", "approved_version",
                                                "effective_at", "expires_at")},
        "probe": {"asset_id": rights["asset_id"], "directory": f"dir-{blind_id}",
                  "accounts": [{key: row[key] for key in ("role", "uid", "test_w_rc", "stderr", "observed_at")}
                               for row in rights["accounts"]]},
    }
    sources, provenance = [], {}
    for kind, (name, fields) in ARTIFACTS.items():
        source_id = f"{blind_id}-{kind}"
        sources.append({"evidence_id": source_id, "content": json.dumps({kind: observed[kind]}, ensure_ascii=False)})
        provenance[source_id] = {"file": name, "fields": [field.format(case=case, index=index) for field in fields]}
    return sources, provenance


def lock_cases(data, hashes, output):
    report = data["report.json"]
    archived = {row["case"]: row for row in report["cases"]}
    if set(archived) != set(SITUATIONS):
        raise ValueError("The receipt must contain the original four cases")
    locked = []
    for i, (case, policy_version, _, (rights, package), overall) in enumerate(CASES, 1):
        record = archived[case]
        expected = {PACKAGE_CHECK: STATUS[package], INSTALL_CHECK: STATUS[rights]}
        if (record["policy_version"] != policy_version or record["result"]["status"] != overall
                or any(record["criteria"][criterion]["status"] != status for criterion, status in expected.items())
                or record["asset_id"] != report["asset_id"]
                or record["inventory_sha256"] != hashes["package-inventory.json"]
                or record["catalog_sha256"] != hashes["lab-catalog.json"]
                or record["rights_sha256"] != hashes["write-probes.json"]
                or record["directory"] != data["write-probes.json"][case]["directory"]):
            raise ValueError(f"Case no longer matches the four-case rubric and archive: {case}")
        locked.append({"case": case, "blind_id": f"S{i:02d}", "policy_version": policy_version,
                       "reference": expected, "archive_evidence_id": record["evidence_id"]})
    lock = {"asset_id": report["asset_id"], "rubric_version": report["rubric_version"],
            "rubrics": RUBRICS, "source_sha256": hashes, "cases": locked}
    return locked, archive(output / "reference-lock.json", lock)


def replay(blind_id, criterion, sources, provenance):
    run_id = str(uuid4())

    def collect(state):
        return {"collected_evidences": sources,
                "audit_trail": [*state["audit_trail"], "COLLECT SEALED LAB EVIDENCE " + blind_id]}

    graph = build_iso_agent_graph(lab_collector=collect, lab_rubric=RUBRICS[criterion])
    proposal, final, error = {}, {}, None
    stages = []

    def execute():
        nonlocal proposal, final, error
        try:
            for update in graph.stream({"control_id": "A.8.19", "control_name": criterion,
                                        "evaluation_criterion": criterion,
                                        "collected_evidences": [], "audit_trail": []}, stream_mode="updates"):
                node, result = next(iter(update.items()))
                stages.append(node)
                if node == "EVALUATE":
                    proposal = {key: result[key] for key in ("compliance_status", "confidence", "rationale",
                                                              "proposed_evidence_ids")}
                if node == "REPORT":
                    final = {key: result[key] for key in ("compliance_status", "confidence", "rationale",
                                                           "validated_evidence_ids", "audit_trail")}
        except (ValueError, ollama.ResponseError, httpx.HTTPError, ConnectionError, TimeoutError) as exc:
            error = f"{type(exc).__name__}: {exc}"

    _, timing = measure(execute)
    valid = final.get("validated_evidence_ids", [])
    required = {f"{blind_id}-{kind}" for kind in (
        ("inventory", "catalog") if criterion == PACKAGE_CHECK else ("probe",)
    )}
    return {"run_id": run_id, "criterion": criterion, "nodes": stages, "proposal": proposal, "final": final,
            "citations": {item: provenance[item] for item in valid},
            "required_citations_present": required.issubset(valid), "error": error, **timing}


def summarize(cases):
    metrics = {}
    states = [("qwen", "proposal"), ("after_verify", "final")]
    if "old_verify" in cases[0]["traces"][0]:
        states.insert(1, ("old_verify", "old_verify"))
    for label, state in states:
        totals = []
        for case in cases:
            totals.append(sum(
                row[state].get("compliance_status") == case["reference"][row["criterion"]]
                for row in case["traces"]
            ))
        metrics[label] = {"correct_criteria": sum(totals), "criteria": 2 * len(cases),
                          "complete_cases": totals.count(2), "cases": len(cases)}
    return metrics


def replay_saved(trace, sources, provenance):
    """Run only the production VERIFY node on the original Qwen proposal."""
    state = {"control_id": "A.8.19", "evaluation_criterion": trace["criterion"],
             "collected_evidences": sources, "audit_trail": [], **trace["proposal"]}
    verified = node_verify(state)
    final = {key: verified[key] for key in ("compliance_status", "confidence", "rationale",
                                            "validated_evidence_ids", "audit_trail")}
    return {**trace, "nodes": ["VERIFY"], "old_verify": trace["final"], "final": final,
            "package_catalog_report": a819_catalog.saved_report(final["audit_trail"]),
            "citations": {source_id: provenance[source_id] for source_id in final["validated_evidence_ids"]}}


def render(output, case, observations):
    escape = html.escape
    snapshot = {item["evidence_id"]: json.loads(item["content"]) for item in observations}
    sections = []
    for trace in case["traces"]:
        criterion = trace["criterion"]
        proposal = LABELS.get(trace["proposal"].get("compliance_status"), "Chưa có nhãn")
        final = LABELS.get(trace["final"].get("compliance_status"), "Chưa có nhãn")
        old = (f"VERIFY cũ <b>{LABELS.get(trace['old_verify'].get('compliance_status'), 'Chưa có nhãn')}</b> · "
               if "old_verify" in trace else "")
        report = trace.get("package_catalog_report") or {}
        checks = "".join(
            f"<p><code>effective_at</code> {escape(str(catalog['effective_at']))}<br>"
            f"<code>finished_at</code> {escape(str(report.get('finished_at')))}<br>"
            f"<code>expires_at</code> {escape(str(catalog['expires_at']))}</p>"
            for catalog in report.get("catalogs", [])
        )
        content = json.dumps(trace, ensure_ascii=False, indent=2)
        sections.append(f"<section><h2>{escape(criterion)}</h2>"
                        f"<p>Đáp án đã khóa <b>{LABELS[case['reference'][criterion]]}</b> · "
                        f"Qwen đề xuất <b>{proposal}</b> · {old}Sau VERIFY <b>{final}</b></p>"
                        f"<p>{escape(trace['final'].get('rationale', trace['error'] or ''))}</p>"
                        f"{checks}"
                        f"<details><summary>Trace và viện dẫn · {trace['run_id']}</summary>"
                        f"<pre>{escape(content)}</pre></details></section>")
    (output / f"{case['blind_id']}.html").write_text(
        '<!doctype html><html lang="vi"><meta charset="utf-8">'
        '<title>A.8.19 · Báo cáo LangGraph</title>'
        '<style>body{font:16px system-ui;max-width:100ch;margin:2rem auto;padding:1rem}'
        'section{background:#eef4fa;padding:1rem;margin:1rem 0}pre{white-space:pre-wrap;overflow-wrap:anywhere}</style>'
        f"<h1>A.8.19 · {escape(case['blind_id'])}</h1><p>{escape(case.get('label') or SITUATIONS[case['case']])}</p>"
        + "".join(sections)
        + "<h2>Quan sát đưa vào LangGraph</h2>"
          f"<pre>{escape(json.dumps(snapshot, ensure_ascii=False, indent=2))}</pre>"
          "<p>Phạm vi: một gói Debian và quyền ghi trên thư mục thử trong lab.</p></html>",
        encoding="utf-8",
    )


def render_comparison(output, cases, scenarios=("expired-catalog", "outside-list")):
    columns = []
    for scenario in scenarios:
        case = next(row for row in cases if row["case"] == scenario)
        name = html.escape(case.get("label") or SITUATIONS[scenario])
        filename = f"{case['blind_id']}.html"
        columns.append(f'<article><h2><a href="{filename}">{name}</a></h2>'
                       f'<iframe title="{name}" src="{filename}"></iframe></article>')
    (output / "compare-catalogs.html").write_text(
        '<!doctype html><html lang="vi"><meta charset="utf-8">'
        '<title>A.8.19 · So sánh danh mục</title>'
        '<style>body{font:16px system-ui;margin:1rem}main{display:flex;gap:1rem;flex-wrap:wrap}'
        'article{flex:1 1 34rem}iframe{width:100%;height:78vh;border:1px solid #9cacbe}</style>'
        '<h1>A.8.19 · Hai ca đối chiếu danh mục</h1><main>'
        + "".join(columns) + "</main></html>", encoding="utf-8",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--saved", type=Path, help="Replay VERIFY only using a previous run and its unchanged inputs")
    args = parser.parse_args()
    if not args.output.resolve().is_relative_to(Path("work").resolve()):
        parser.error("Keep the lab replay outputs under work/")
    data, hashes = read_bundle(args.bundle, args.receipt)
    args.output.mkdir(parents=True, exist_ok=False)
    locked, lock_hash = lock_cases(data, hashes, args.output)
    saved = None
    if args.saved:
        saved = json.loads((args.saved / "summary.json").read_bytes())
        if (saved["reference_lock_sha256"] != lock_hash
                or hashlib.sha256((args.saved / "reference-lock.json").read_bytes()).hexdigest() != lock_hash):
            raise ValueError("Saved run does not match the frozen rubric, cases and source hashes")
        model_name, model_digest = saved["model"], saved["model_digest"]
    else:
        client = ollama.Client(host=HOST, timeout=5)
        model = next(row for row in client.list()["models"] if row["model"] == MODEL)
        model_name, model_digest = MODEL, model["digest"]
        os.environ.update(OLLAMA_HOST=HOST, OLLAMA_MODEL=MODEL)
    results = []
    for case in locked:
        blind_id = case["blind_id"]
        sources, provenance = project_case(data, case["case"], case["policy_version"], blind_id)
        inputs = {"sources": sources, "provenance": provenance}
        if saved and json.loads((args.saved / f"{blind_id}-input.json").read_bytes()) != inputs:
            raise ValueError(f"The saved input projection changed: {blind_id}")
        archive(args.output / f"{blind_id}-input.json", inputs)
        traces = []
        for criterion in RUBRICS:
            if saved:
                previous = json.loads((args.saved / f"{blind_id}-{criterion}-trace.json").read_bytes())
                saved_case = next(row for row in saved["cases"] if row["blind_id"] == blind_id)
                if previous not in saved_case["traces"] or previous["criterion"] != criterion:
                    raise ValueError(f"Saved proposal and trace do not agree for {blind_id}/{criterion}")
                trace = replay_saved(previous, sources, provenance)
            else:
                trace = replay(blind_id, criterion, sources, provenance)
            archive(args.output / f"{blind_id}-{criterion}-trace.json", trace)
            traces.append(trace)
        result = {**case, "traces": traces}
        render(args.output, result, sources)
        results.append(result)
        print(blind_id, [trace["final"].get("compliance_status", trace["error"]) for trace in traces], flush=True)
    metrics = summarize(results)
    archive(args.output / "summary.json", {"model": model_name, "model_digest": model_digest,
                                           "reference_lock_sha256": lock_hash, "metrics": metrics, "cases": results})
    render_comparison(args.output, results)
    print(json.dumps(metrics), flush=True)
    return 0 if all(trace["final"] for case in results for trace in case["traces"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
