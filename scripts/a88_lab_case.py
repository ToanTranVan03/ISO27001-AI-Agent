"""One fresh default Enterprise Lab campaign per disposable database. No client dataset."""
import argparse
import os
from pathlib import Path
from uuid import uuid4

from scripts import a88_action_benchmark as trial


def run(output: Path) -> int:
    trial.check(os.environ.get("ISO_ISOLATED_TEST") == "1", "Disposable runner required")
    method, scenario = os.environ["ISO_ISOLATED_A88_CASE"].split(":")
    trial.check(method in trial.METHODS and scenario in trial.SCENARIOS, "Unknown case")
    app = trial.isolated_app()
    from backend.teamwork import DEMO_ASSESSMENT_ID as aid
    from backend.database import get_connection
    model = os.environ["ISO_A88_BENCHMARK_MODEL"]
    image = trial.docker("image", "inspect", "--format", "{{.Id}}", trial.IMAGE)
    output.mkdir(parents=True, exist_ok=False)
    result = dict(method=method, scenario=scenario, run_id=str(uuid4()), model=model,
                  model_digest=trial.get_model_digest(model), image=image,
                  database=os.environ["ISO_ISOLATED_DBNAME"], mode="DISPOSABLE_ENTERPRISE_LAB",
                  professional_approval=False, professional_verification=False)
    try:
        with trial.TestClient(app) as client, trial.fresh_target(image, result["run_id"]) as target:
            admin = trial.login(client, os.environ["INITIAL_ADMIN_USERNAME"], os.environ["INITIAL_ADMIN_PASSWORD"])
            campaigns = trial.api(client, "GET", "/api/assessments", admin).json()
            trial.check(any(x["assessment_id"] == aid for x in campaigns), "Lab missing")
            result["asset_id"] = target
            path = f"/api/assessments/{aid}/remediation"
            trial.api(client, "PUT", path + "/context", admin, {
                "expected_version": 0, "name": "ABC Lab mô phỏng", "sector": "Phần mềm",
                "isms_scope": "Một ứng dụng mẫu trong Docker cô lập, phiên bản yêu cầu 1.1.0",
                "locations": "Linux lab", "departments": "Vận hành lab", "assets_systems": trial.lab.TARGET + " " + target,
                "obligations": "Chỉ kiểm thử", "risks": "Sai phiên bản", "contact": "Vai trò thử",
            })
            control, _ = trial.get_control(client, aid, admin)
            trial.api(client, "POST", path + "/findings", admin, {
                "control_id": "A.8.8", "agent_sample_draft": True,
                "expected_review_token": control["review_token"], "description": "Missing source trial",
                "location": "Linux lab", "root_cause": "Missing baseline",
            }, 422)
            result["missing_baseline_http"] = 422
            trial.run_prepared_case(client, admin, method, scenario, target, model, output, result, aid, None)
            with get_connection() as con, con.cursor() as cur:
                cur.execute("SELECT evidence_origin FROM evidence WHERE assessment_id=%s AND evidence_id=%s "
                            "AND control_id='A.8.8'", (aid, result["baseline_evidence_id"]))
                result["origin"] = cur.fetchone()[0]
            trial.check(result["model_digest"] and result["model_digest"] == trial.get_model_digest(model),
                        "Local model missing or changed")
            trial.check(result["origin"] == "SERVER_SOFTWARE_LAB", "Unexpected origin")
    except Exception as exc:
        result.update(error=str(exc), matches_expected=False)
    trial.save(output / "report.json", result)
    return 0 if result["matches_expected"] else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    raise SystemExit(run(parser.parse_args().output))
