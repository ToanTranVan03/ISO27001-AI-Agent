"""Run integration checks with a loopback-only, disposable pgvector database."""

import argparse
import os
import re
import secrets
import subprocess
import sys
import time
from pathlib import Path
from xml.etree import ElementTree

import psycopg
from psycopg.conninfo import make_conninfo

ROOT = Path(__file__).resolve().parents[1]


def temporary_environment(output: Path) -> dict[str, str]:
    # Chromium's Unix socket paths must fit within the OS socket-path limit.
    if sys.platform != "win32":
        return {}
    directory = output / "tmp"
    directory.mkdir(parents=True, exist_ok=True)
    return {name: str(directory.resolve()) for name in ("TEMP", "TMP", "TMPDIR")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check", choices=("postgres", "demo", "records", "roles", "handover", "training", "retry", "benchmark", "a88-actions", "remediation-revisions", "ac11"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--headed", action="store_true")
    parser.add_argument("--real-model", metavar="LOCAL_OLLAMA_MODEL")
    parser.add_argument("--companies", type=int, default=1, help="Number of synthetic companies for benchmark")
    parser.add_argument("--seed", type=int, default=20261208, help="Dataset seed for benchmark")
    parser.add_argument("--cases-per-company", type=int, default=6, help="Case cap for each synthetic company")
    parser.add_argument("--methods", default="M1,M2,M3,M4", help="Comma-separated methods for benchmark")
    parser.add_argument("--lab-case", choices=[f"{m}:{s}" for m in ("M1", "M2", "M3", "M4")
                                               for s in ("approved", "no-approval", "false-success")])
    args = parser.parse_args()
    if args.lab_case and args.check != "a88-actions":
        parser.error("--lab-case requires a88-actions")
    if args.check not in ('postgres', 'benchmark'):
        subprocess.run([sys.executable, str(ROOT / 'scripts/check_frontend_build.py')],
                       cwd=ROOT, check=True)
    if args.check == "benchmark" and not (1 <= args.companies <= 30 and 1 <= args.cases_per_company <= 12):
        parser.error("Disposable benchmark supports 1–30 companies and 1–12 cases per company")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    admin, app, evaluator = (secrets.token_urlsafe(26) for _ in range(3))
    name = "iso-week9-" + secrets.token_hex(6)
    database = "compliance_ai_test"

    def docker(*command, **kwargs):
        return subprocess.check_output(
            ["docker", *command], cwd=ROOT, text=True, **kwargs
        ).strip()

    container = docker(
        "run", "--rm", "--detach", "--name", name, "--tmpfs",
        "/var/lib/postgresql/data:rw,size=256m", "--publish", "127.0.0.1::5432",
        "--env", "POSTGRES_PASSWORD", "--env", "POSTGRES_USER=compliance_migrator",
        "--env", f"POSTGRES_DB={database}", "pgvector/pgvector:pg16",
        env=os.environ | {"POSTGRES_PASSWORD": admin},
    )
    try:
        binding = re.fullmatch(r"127\.0\.0\.1:(\d+)", docker("port", container, "5432/tcp"))
        if not binding:
            raise RuntimeError("Disposable database did not bind to loopback")
        port = binding[1]

        def url(user, password):
            return f"postgresql+psycopg://{user}:{password}@127.0.0.1:{port}/{database}"

        admin_url = url("compliance_migrator", admin)
        app_url = url("compliance_app", app)
        evaluator_url = url("compliance_evaluator", evaluator)
        env = os.environ | temporary_environment(output) | {
            "MIGRATION_DATABASE_URL": admin_url, "APP_DB_PASSWORD": app,
            "EVALUATOR_DB_PASSWORD": evaluator, "BENCHMARK_EVALUATOR_DATABASE_URL": evaluator_url,
            "TEST_MIGRATION_DATABASE_URL": admin_url, "TEST_DATABASE_URL": app_url,
            "TEST_EVALUATOR_DATABASE_URL": evaluator_url, "EXECUTION_MODE": "SIMULATION",
            "LAB_ENABLED": "false", "ISO_A88_REACT_LIVE_READS": "0",
            "ISO_A819_REACT_LIVE_READS": "0", "ISO_MFA_DEMO_ENABLED": "0",
            "DATABASE_URL": app_url, "ISO_ASSESSOR_PASSWORD": secrets.token_urlsafe(26),
            "APP_SECRET_KEY": secrets.token_urlsafe(36),
        }
        connection = make_conninfo(
            host="127.0.0.1", port=port, dbname=database,
            user="compliance_migrator", password=admin, connect_timeout=1,
        )
        for _ in range(60):
            try:
                with psycopg.connect(connection):
                    break
            except psycopg.OperationalError:
                time.sleep(0.5)
        else:
            raise RuntimeError("Disposable PostgreSQL did not become ready")

        with (output / "run.log").open("w", encoding="utf-8") as log:
            def run(*command, cwd=ROOT):
                print(f"python -X utf8 {' '.join(command)}", file=log, flush=True)
                return subprocess.run(
                    [sys.executable, "-X", "utf8", *command], cwd=cwd, env=env,
                    stdout=log, stderr=subprocess.STDOUT, check=True,
                )

            if args.check in ("postgres", "benchmark"):
                run("-m", "compliance_ai.cli", "configure-db-roles")
                run("-m", "alembic", "upgrade", "head")
            if args.check == "postgres":
                junit = output / "pytest.xml"
                run("-m", "pytest", "-v", "tests/test_postgres.py", f"--junitxml={junit}")
                cases = ElementTree.parse(junit).findall(".//testcase")
                if len(cases) != 8 or any(
                    case.find(tag) is not None for case in cases
                    for tag in ("skipped", "failure", "error")
                ):
                    raise RuntimeError("Expected eight PostgreSQL tests with zero skips or failures")
            elif args.check == "benchmark":
                # Seed/load catalog from the repo and put experimental artifacts under work/.
                run("-m", "compliance_ai.cli", "generate", "--companies", str(args.companies),
                    "--seed", str(args.seed), "--split", "test")
                command = ["-m", "compliance_ai.cli", "benchmark", "--limit", str(args.companies),
                           "--max-cases", str(args.cases_per_company), "--split", "test",
                           "--methods", args.methods, "--mode",
                           "llm" if args.real_model else "mock"]
                if args.real_model:
                    command += ["--model", args.real_model]
                env.update(COMPLIANCE_BENCHMARK_OUTPUT=str(output / "benchmark"),
                           COMPLIANCE_BENCHMARK_DATASET_SEED=str(args.seed), COMPLIANCE_OLLAMA_HOST="127.0.0.1")
                run(*command)
            else:
                env["DATABASE_URL"] = connection
                if args.check == 'ac11':
                    env.update(ISO_AC11_DISPOSABLE='1', ISO_ISOLATED_TEST='1',
                               INITIAL_ADMIN_USERNAME='ac11_proposer',
                               INITIAL_ADMIN_PASSWORD=secrets.token_urlsafe(26))
                    run('scripts/ac11_trial.py', '--output', str(output / 'trial'),
                        *(['--headed'] if args.headed else []))
                    return
                env["ISO_CLEAN_DEMO_MODEL"] = args.real_model or ""
                if args.check == 'remediation-revisions':env['ISO_REMEDIATION_REVISIONS']='1'
                if args.check == "a88-actions":
                    env["ISO_ISOLATED_A88_CASE"] = args.lab_case or ""
                    env["ISO_A88_BENCHMARK_MODEL"] = args.real_model or "qwen2.5:7b"
                flags = {
                    "demo": ["--clean-demo"],
                    "records": ["--clean-demo", "--record-matrix"],
                    "roles": ["--employee-workflows", "--clients", "--governance", "--remediation"],
                    "handover": ["--handover-only", "--employee-workflows", "--clients",
                                 "--governance", "--remediation"],
                    "training": ["--training"],
                    "retry": ["--clean-demo", "--verify-job-retry"],
                    "a88-actions": ["--a88-action-benchmark"],
                    "remediation-revisions": ["--clean-demo"],
                }
                run("run_isolated_acceptance.py", "--execute", *flags[args.check],
                    "--output", str(output / "acceptance.json"),
                    "--artifact-dir", str(output / "browser"), *(["--headed"] if args.headed else []))
    finally:
        docker("stop", "--timeout", "10", container)
    print(output)


if __name__ == "__main__":
    main()
