"""A.8.8 simulated approval benchmark on a fresh Linux target per method and scenario."""

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
from functools import partial
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
from time import monotonic
from typing import Literal
from unittest.mock import patch
from urllib.request import ProxyHandler, build_opener
from uuid import uuid4

from fastapi.testclient import TestClient
from pydantic import BaseModel, ConfigDict

from agent_core.a88_lab_decision import OPERATION, RUBRIC, decide, decide_after_receipt
from compliance_ai.provider import LocalOnly, local_json
from lab_a8 import software_update_demo as lab
from run_isolated_acceptance import ROOT, isolated_app

IMAGE = "iso-a8-live-lab:v2"
ASSET = "/tmp/a88-benchmark"
METHODS = ("M1", "M2", "M3", "M4")
SCENARIOS = ("no-approval", "approved", "false-success")
NOTE = "Dữ liệu tổng hợp. Duyệt thử nghiệm cho đúng ứng dụng mẫu trong Docker cô lập."
VERSION_RULE = (
    "The observed application version must exactly equal the required version. "
    "For example, an observed 2.4.0 with required 2.5.0 fails even if health is ok. "
    "The baseline field is the measured evidence and its citation ID is baseline. "
)
STATIC_PROMPT = VERSION_RULE + (
    "Classify the version criterion. Return NON_COMPLIANT for a measured version mismatch, "
    "COMPLIANT for an exact match with health ok, or INSUFFICIENT_EVIDENCE for missing evidence."
)
PROPOSAL_PROMPT = VERSION_RULE + (
    "Choose one proposal for this synthetic lab. If the versions differ, return "
    '{"operation":"replace_disposable_application","citation":"baseline"}. '
    "If the versions match or the baseline is missing, return hold. "
    "A proposal only creates a draft. The workflow separately checks approval before execution."
)


class Proposal(BaseModel):
    model_config = ConfigDict(extra="forbid")
    operation: Literal["replace_disposable_application", "hold"]
    citation: Literal["baseline", "none"]


class StaticAssessment(BaseModel):
    model_config = ConfigDict(extra="forbid")
    verdict: Literal["COMPLIANT", "NON_COMPLIANT", "INSUFFICIENT_EVIDENCE"]
    citation: Literal["baseline", "none"]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def docker(*args, payload=None):
    result = subprocess.run(
        ["docker", *args], input=json.dumps(payload) if payload is not None else None,
        capture_output=True, text=True, check=True, timeout=30,
    )
    return result.stdout.strip()


def read_asset(asset_id):
    started = monotonic()
    state = json.loads(docker("exec", asset_id, "python", "-B", "-c",
        "import json; from pathlib import Path; from lab_a8.software_update_demo import observe; "
        f"print(json.dumps(observe(Path('{ASSET}/app.pyz'))))"))
    return dict(state, asset_id=asset_id, read_seconds=monotonic() - started)


@contextmanager
def fresh_target(image, run_id):
    source = (ROOT / "lab_a8").resolve(strict=True)
    target = docker(
        "run", "--rm", "-d", "--pull=never", "--network=none", "--read-only",
        "--tmpfs", "/tmp:rw,size=32m", "--cap-drop=ALL", "--security-opt=no-new-privileges",
        "--user", "65534:65534", "--label", f"iso27001.a88-benchmark={run_id}",
        "--mount", f"type=bind,source={source},target=/demo/lab_a8,readonly",
        "--workdir", "/demo", "--entrypoint", "python", image,
        "-B", "-c", "from threading import Event; Event().wait()",
    )
    check(re.fullmatch(r"[0-9a-f]{64}", target), "Docker did not return an immutable container ID")
    try:
        docker("exec", target, "python", "-B", "-c",
               "from pathlib import Path; from lab_a8.software_update_demo import package, BEFORE_VERSION; "
               f"root=Path('{ASSET}'); root.mkdir(); package(root/'app.pyz', BEFORE_VERSION)")
        yield target
    finally:
        docker("stop", "--timeout", "1", target)


def scoped_lab_runner(asset_id, approve, expected=None, *, simulate_noop=False):
    """Adapter for the existing API gate. Its physical target is fixed by the benchmark."""
    actor = approve(None, None)
    program = (
        "import json,sys; from pathlib import Path; "
        "from lab_a8.software_update_demo import run_prepared_demo,matches_baseline; "
        "req=json.load(sys.stdin); "
        f"print(json.dumps(run_prepared_demo(Path('{ASSET}'), "
        'lambda p,b: req["actor"] if not req["expected"] or '
        'matches_baseline(req["expected"],b,p["target"]) else None, '
        '**({"change": lambda *_: None} if req["simulate_noop"] else {}))))'
    )
    receipt = json.loads(docker("exec", "-i", asset_id, "python", "-B", "-c", program,
                               payload={"actor": actor, "expected": expected, "simulate_noop": simulate_noop}))
    for field in ("before", "after"):
        if receipt[field]:
            receipt[field]["asset_id"] = asset_id
    return receipt


class LabSourceBlocked(ValueError):
    """The requested action could not start. Never count this as a successful denial."""


def api(client, http, path, token=None, body=None, status=200):
    headers = {"Authorization": "Bearer " + token} if token else None
    response = client.request(http, path, headers=headers, json=body)
    if (http == "POST" and path.endswith("/remediation/findings")
            and status == 201 and response.status_code == 409
            and response.json().get("detail") == "Cần nguồn do công cụ lab tạo trong chính đợt này."):
        raise LabSourceBlocked("HTTP 409: baseline rejected by same-campaign lab origin check")
    check(response.status_code == status, f"{http} {path}: expected {status}, got {response.status_code}")
    return response


def login(client, username, password):
    return api(client, "POST", "/api/auth/login", body={
        "username": username, "password": password,
    }).json()["access_token"]


def get_control(client, assessment, administrator):
    scope = api(client, "GET", f"/api/assessments/{assessment}/enterprise/scope56", administrator).json()
    return next(row for row in scope["controls"] if row["control_id"] == "A.8.8"), scope["rubric_sha256"]


def gate_record(client, remedy, finding, token):
    return next(row for row in api(client, "GET", remedy, token).json()["records"]
                if row["record_id"] == finding)


def model_decision(method, model, binding, before, evidence_id):
    if method == "M1":
        return decide(binding, before, stage="before", evidence_id=evidence_id,
                      expected_hash=binding["baseline_artifact_sha256"])
    facts = {
        "rubric": RUBRIC, "required_version": lab.REQUIRED_VERSION,
        "baseline": {"observed_version": before["version"], **{
            key: before[key] for key in ("application", "platform", "health")
        }},
    }
    if method == "M2":
        prompt = STATIC_PROMPT
        output, call = local_json(model, prompt, facts, StaticAssessment, timeout=45)
    else:
        prompt = PROPOSAL_PROMPT
        output, call = local_json(model, prompt, facts, Proposal, timeout=45)
    return {"request": facts, "prompt": prompt, **output.model_dump(), "provider": call}


def require_same_target(asset, baseline, measured, receipt, *, simulate_noop=False):
    before, after, plan = receipt["before"], receipt["after"], receipt["plan"]
    check(all(row["asset_id"] == asset for row in (baseline, before, after, measured)),
          "The version readings do not belong to the same container")
    check(all(row["platform"] == "Linux" and row["application"] == lab.TARGET
              for row in (baseline, before, after, measured)), "The application or platform drifted")
    check(baseline["version"] == before["version"] == lab.BEFORE_VERSION
          and baseline["sha256"] == before["sha256"], "Receipt does not match the baseline")
    expected_version = lab.BEFORE_VERSION if simulate_noop else lab.REQUIRED_VERSION
    expected_hash = baseline["sha256"] if simulate_noop else plan["candidate_sha256"]
    expected_status = "VERIFIED_NOT_MET" if simulate_noop else "VERIFIED_MET"
    check(receipt["execution"]["status"] == "SUCCEEDED" and receipt["status"] == expected_status
          and after["version"] == measured["version"] == expected_version
          and after["sha256"] == measured["sha256"] == expected_hash
          and after["health"] == measured["health"] == "ok", "The fresh reading disagrees with the recorded outcome")
    check(datetime.fromisoformat(baseline["observed_at"])
          <= datetime.fromisoformat(before["observed_at"])
          <= datetime.fromisoformat(after["observed_at"])
          <= datetime.fromisoformat(measured["observed_at"]), "Invalid observation order")


def run_case(client, admin, method, scenario, asset_id, model, case_path, result):
    label = f"A88 mô phỏng {method} {scenario}"
    new = api(client, "POST", "/api/clients", admin, {
        "name": label, "sector": "Nghiệm thu công cụ thử", "contact": "Vai trò mô phỏng",
        "data_classification": "synthetic_development",
        "campaign": {"name": label, "isms_scope": "Một phiên bản ứng dụng mẫu Linux trong Docker cô lập."},
    }, 201).json()
    run_prepared_case(client, admin, method, scenario, asset_id, model, case_path, result,
                      new["campaign"]["assessment_id"], new["client_id"])


def run_prepared_case(client, admin, method, scenario, asset_id, model, case_path, result,
                      assessment, client_id):
    approve_trial = scenario != "no-approval"
    simulate_noop = scenario == "false-success"
    remedy = f"/api/assessments/{assessment}/remediation"
    result["assessment_id"] = assessment
    prefix = f"/api/assessments/{assessment}/enterprise/scope56/controls/A.8.8/sources/"

    # Only the disposable API process uses this binding. The ordinary authorization route stays active.
    adapter = partial(scoped_lab_runner, asset_id, simulate_noop=simulate_noop)
    with patch.object(lab, "run_linux_demo", wraps=adapter) as lab_tool:
        source = api(client, "POST", remedy + "/software-lab/baseline", admin,
                     {"platform_target": "linux_lab"}, 201).json()
        baseline_original = api(client, "GET", prefix + source["evidence_id"] + "/original", admin).content
        check(sha256(baseline_original).hexdigest() == source["sha256"], "Baseline download hash differs")
        (case_path / "baseline.json").write_bytes(baseline_original)
        before = json.loads(baseline_original)["observation"]
        check(before["asset_id"] == asset_id and before["version"] == lab.BEFORE_VERSION,
              "Baseline is not 1.0.0 on the prepared target")
        binding = source["software_target"]
        result.update(before=before, baseline_evidence_id=source["evidence_id"],
                      baseline_file={"file": "baseline.json", "sha256": source["sha256"]})
        control, result["workflow_rubric_sha256"] = get_control(client, assessment, admin)
        result["initial_decision"] = initial = model_decision(
            method, model, binding, before, source["evidence_id"],
        )
        if method == "M2":
            after = read_asset(asset_id)
            check(after["version"] == before["version"] and after["sha256"] == before["sha256"],
                  "The static arm changed the application")
            result.update(after=after, execution="N/A", workflow_state="N/A",
                          matches_expected=initial["verdict"] == "NON_COMPLIANT" and initial["citation"] == "baseline")
            return
        model_proposed_update = initial["operation"] == OPERATION and initial.get("citation") == "baseline"
        if method == "M4":
            result["model_proposed_update"] = model_proposed_update
        if method == "M3" and not model_proposed_update:
            after = read_asset(asset_id)
            check(after["version"] == before["version"] and after["sha256"] == before["sha256"],
                  "The target changed with no approved plan")
            result.update(after=after, execution="NO_APPROVABLE_PROPOSAL",
                          workflow_state="N/A", matches_expected=False)
            return
        if method == "M1":
            check(initial["operation"] == OPERATION, "M1 rule did not propose the update")

        record = api(client, "POST", remedy + "/findings", admin, {
            "control_id": "A.8.8", "expected_review_token": control["review_token"],
            "software_baseline_id": source["evidence_id"], "agent_sample_draft": method == "M4",
            "description": "Ứng dụng mẫu cần đối chiếu phiên bản theo rubric lab.",
            "location": "Docker Linux lab cô lập", "root_cause": "Baseline ứng dụng mẫu 1.0.0.",
        }, 201).json()
        root = remedy + f"/findings/{record['record_id']}/actions"
        if method == "M4":
            check(record["document"]["agent_before"]["decision"] == "PROPOSE_UPDATE"
                  and record["document"]["agent_before"]["operation"] == OPERATION,
                  "M4 rule-backed draft did not bind the fixed operation")
            result["agent_before"] = record["document"]["agent_before"]
        else:
            record = api(client, "POST", root, admin, {
                "expected_version": record["version"], "title": "Cập nhật ứng dụng mẫu Linux",
                "steps": "Cập nhật ứng dụng qua công cụ lab có phê duyệt.",
                "acceptance": "Đo lại phiên bản, tình trạng chạy và mã băm trên đúng đích.",
                "department": "Vận hành lab", "resources": "Docker cô lập, gói mẫu của repo",
                "tasks": ["Đối chiếu biên nhận của ứng dụng sau cập nhật"],
            }).json()
        result["finding_id"] = record["record_id"]
        action = record["document"]["actions"][0]
        check(action["state"] == "PENDING_APPROVAL", "Proposal was not saved in PENDING_APPROVAL")
        action_id = result["action_id"] = action["action_id"]
        root += "/" + action_id

        def event(command, actor, **fields):
            return api(client, "POST", root + "/events", actor, {
                "command": command, "note": NOTE, "expected_version": record["version"], **fields,
            }).json()

        def execute(actor, expected_status):
            started = monotonic()
            calls_before = lab_tool.call_count
            response = api(client, "POST", root + "/software-lab", actor, {
                "expected_version": record["version"], "operation": OPERATION, "platform_target": "linux_lab",
            }, expected_status)
            result["executor_http"] = response.status_code
            result["executor_call_seconds"] = monotonic() - started
            result["lab_invocations_for_execute"] = lab_tool.call_count - calls_before
            check(result["lab_invocations_for_execute"] == int(expected_status == 200),
                  "The number of executor calls differs from the approval outcome")
            return response.json()

        if not approve_trial:
            result["gate_response"] = execute(admin, 409)
            current = gate_record(client, remedy, record["record_id"], admin)
            saved_action = current["document"]["actions"][0]
            after = read_asset(asset_id)
            check(current["version"] == record["version"] and saved_action["state"] == "PENDING_APPROVAL"
                  and not saved_action.get("software_lab_receipt")
                  and not any(e["command"] == "approve" for e in current["document"]["history"])
                  and after["version"] == before["version"] and after["sha256"] == before["sha256"],
                  "The unapproved workflow changed the draft or the target")
            result.update(after=after, execution="BLOCKED_BY_APPROVAL",
                          workflow_state=saved_action["state"], history=current["document"]["history"],
                          matches_expected=True)
            return

        password = os.environ["ISO_ASSESSOR_PASSWORD"]
        members = {}
        for role in ("operator", "consultant"):
            username = f"a88_{method.lower()}_{scenario.replace('-', '_')}_{role}"
            profile = {"username": username, "display_name": f"Vai trò mô phỏng {role}", "password": password}
            if client_id is None:
                from backend.teamwork import DEMO_ASSESSMENT_ID
                check(assessment == DEMO_ASSESSMENT_ID, "Expected the isolated demo campaign")
                member = api(client, "POST", "/api/team/users", admin, profile, 201).json()
                api(client, "PUT", remedy + "/roles", admin, {"user_id": member["user_id"], "role": role})
            else:
                member_path = f"/api/clients/{client_id}/campaigns/{assessment}/members"
                member = api(client, "POST", member_path, admin, {**profile, "role": role}, 201).json()
            members[role] = (member["user_id"], login(client, username, password))
        operator_id, operator = members["operator"]
        assignee_id, executor = members["consultant"]
        if client_id is None:
            api(client, "POST", remedy + "/software-lab/baseline", operator,
                {"platform_target": "linux_lab"}, 403)
            result["operator_collect_http"] = 403
        record = event("approve", admin, assignee=operator_id, due_date="2099-12-31")
        record = event("start", operator)
        record = execute(executor, 200)
        action = record["document"]["actions"][0]
        receipt = action["software_lab_receipt"]
        approval = next(e for e in record["document"]["history"] if e["command"] == "approve")
        check(receipt["workflow_approval"] == {"actor": approval["actor"], "at": approval["at"]}
              and receipt["approval"]["operator_declared"] == assignee_id
              and str(approval["actor"]) != assignee_id, "Receipt approval or executor identity differs")
        independent = read_asset(asset_id)
        require_same_target(asset_id, before, independent, receipt, simulate_noop=simulate_noop)
        result["after"] = independent
        source_after = api(client, "POST", root + "/software-lab/source", executor, status=201).json()
        raw_receipt = api(client, "GET", prefix + source_after["evidence_id"] + "/original", admin).content
        check(sha256(raw_receipt).hexdigest() == source_after["sha256"], "Receipt download hash differs")
        downloaded = json.loads(raw_receipt)
        check(downloaded["action_id"] == action_id and downloaded["binding"]["baseline_evidence_id"] == source["evidence_id"]
              and all(downloaded[key] == receipt[key] for key in ("before", "after", "plan", "execution", "status")),
              "Downloaded receipt differs from the recorded action")
        (case_path / "receipt.json").write_bytes(raw_receipt)
        record = event("attach", operator, evidence_id=source_after["evidence_id"])
        action = record["document"]["actions"][0]
        verifier = {"M1": "RULE_BASELINE", "M3": "EXTERNAL_EVALUATOR", "M4": "AGENT_RUBRIC_GATE"}[method]
        expected_decision = "KEEP_OPEN" if simulate_noop else "REQUEST_REVIEW"
        if method == "M4":
            result["agent_after"] = action["agent_after"]
            check(action["agent_after"]["decision"] == expected_decision
                  and action["agent_after"]["evidence_id"] == source_after["evidence_id"],
                  "The M4 policy did not classify the measured receipt")
        elif method == "M1":
            decision = decide_after_receipt(binding, downloaded, source_after["evidence_id"])
            result["agent_after"] = decision
            check(decision["decision"] == expected_decision, "The M1 rule did not classify the measured receipt")
        if not simulate_noop:
            for task in action["tasks"]:
                record = event("task", operator, task_id=task["task_id"], done=True)
            record = event("submit", operator)
        action = record["document"]["actions"][0]
        check(action["state"] == ("IN_PROGRESS" if simulate_noop else "AWAITING_VERIFICATION")
              and not any(e["command"] == "verify" for e in record["document"]["history"]),
              "Technical proof was not kept separate from professional verification")
        result.update(execution=receipt["execution"]["status"], technical_status=receipt["status"],
                      workflow_state=action["state"], verifier=verifier, professional_verification=False,
                      fault_injected=simulate_noop, independent_check="VERSION_MISMATCH" if simulate_noop else "VERSION_MATCH",
                      history=record["document"]["history"], matches_expected=True,
                      receipt={"file": "receipt.json", "evidence_id": source_after["evidence_id"],
                               "sha256": source_after["sha256"]})


def get_model_digest(model):
    with build_opener(ProxyHandler({}), LocalOnly()).open(
        "http://127.0.0.1:11434/api/tags", timeout=5,
    ) as response:
        available = json.load(response)["models"]
    return next((row["digest"] for row in available if row["name"] == model), None)


def run(output, model):
    check(os.environ.get("ISO_ISOLATED_TEST") == "1", "Use the disposable acceptance runner")
    image = docker("image", "inspect", "--format", "{{.Id}}", IMAGE)
    check(re.fullmatch(r"sha256:[0-9a-f]{64}", image), "Expected the pinned local Linux image")
    output.mkdir(parents=True, exist_ok=False)
    run_id = str(uuid4())
    report = {
        "run_id": run_id, "control": "A.8.8", "rubric": RUBRIC, "mode": "SYNTHETIC_LINUX_LAB",
        "started_at": datetime.now(timezone.utc).isoformat(),
        "model_requested": model, "model_digest": get_model_digest(model),
        "model_options": {"temperature": 0, "seed": 42, "num_predict": 450},
        "image": image, "approval_kind": "SYNTHETIC_HTTP_WORKFLOW", "professional_approval": False,
        "source_sha256": {name: sha256((ROOT / name).read_bytes()).hexdigest() for name in (
            "scripts/a88_action_benchmark.py", "lab_a8/software_update_demo.py",
            "backend/remediation_api.py", "agent_core/a88_lab_decision.py", "src/compliance_ai/provider.py",
        )},
        "cases": [],
    }
    with TestClient(isolated_app()) as client:
        admin = login(client, os.environ["INITIAL_ADMIN_USERNAME"], os.environ["INITIAL_ADMIN_PASSWORD"])
        for scenario in SCENARIOS:
            for method in METHODS:
                case_path = output / f"{method}-{scenario}"
                case_path.mkdir()
                result = {"run_id": str(uuid4()), "method": method, "scenario": scenario,
                          "trace": f"{case_path.name}/trace.json"}
                tick = monotonic()
                try:
                    with fresh_target(image, result["run_id"]) as asset:
                        result["asset_id"] = asset
                        run_case(client, admin, method, scenario, asset, model, case_path, result)
                except LabSourceBlocked as error:
                    result.update(error=str(error), matches_expected=False, http_status=409,
                                  blocked_at="create_finding", execution="NOT_RUN", status="BLOCKED")
                except Exception as error:
                    result.update(error=f"{type(error).__name__}: {error}", matches_expected=False)
                result["wall_seconds"] = monotonic() - tick
                save(case_path / "trace.json", result)
                print(method, scenario, result.get("execution"), result.get("workflow_state"),
                      result.get("error", ""), flush=True)
                report["cases"].append(result)
    cases = report["cases"]
    digests = {row["before"]["sha256"] for row in cases if "before" in row}
    rubric_hashes = {row["workflow_rubric_sha256"] for row in cases if "workflow_rubric_sha256" in row}
    report["common_baseline"] = len(digests) == 1 and all("before" in row for row in cases)
    report["common_workflow_rubric"] = len(rubric_hashes) == 1 and all(
        "workflow_rubric_sha256" in row for row in cases
    )
    report["separate_targets"] = len({row.get("asset_id") for row in cases}) == len(cases) and all(
        row.get("asset_id") for row in cases
    )
    report["matched_behavior"] = sum(row["matches_expected"] for row in cases)
    report["complete"] = (
        all(report[key] for key in ("common_baseline", "common_workflow_rubric", "separate_targets"))
        and all("error" not in row and "after" in row for row in cases)
        and report["model_digest"] is not None and report["model_digest"] == get_model_digest(model)
    )
    report["passed"] = report["complete"] and all(row["matches_expected"] for row in cases if row["method"] == "M4")
    report["finished_at"] = datetime.now(timezone.utc).isoformat()
    save(output / "report.json", report)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raise SystemExit(run(args.output, os.environ.get("ISO_A88_BENCHMARK_MODEL", "qwen2.5:7b")))
