"""One-command ephemeral pgvector/pg16 runner for `tests/test_postgres.py` (8/8).

Starts an isolated local loopback container (`127.0.0.1:<ephemeral_port>`) without
touching `.env` or the primary `iso27001-postgres` database, runs `configure-db-roles`,
`alembic upgrade head`, executes `pytest tests/test_postgres.py`, and always tears
down the disposable container on exit.
"""

from __future__ import annotations

import argparse
import os
import secrets
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_IMAGE = "pgvector/pgvector:pg16"
TEST_DB_NAME = "compliance_ai_test"
MIGRATOR_USER = "compliance_migrator"


def _pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_for_postgres(admin_url: str, *, timeout_seconds: float = 45.0) -> None:
    import psycopg

    dsn = admin_url.replace("postgresql+psycopg://", "postgresql://", 1)
    time.sleep(1.5)
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        try:
            with psycopg.connect(dsn, connect_timeout=2, sslmode="disable") as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
                    cur.fetchone()
            return
        except Exception:
            time.sleep(0.75)
    raise RuntimeError("Disposable PostgreSQL container did not accept TCP connections in time.")


def build_test_env(port: int, *, migrator_pw: str, app_pw: str, eval_pw: str) -> dict[str, str]:
    """Build isolated environment variables targeting the disposable `*_test` database."""
    env = dict(os.environ)
    admin_url = (
        f"postgresql+psycopg://{MIGRATOR_USER}:{migrator_pw}@127.0.0.1:{port}/{TEST_DB_NAME}"
        "?sslmode=disable"
    )
    app_url = (
        f"postgresql+psycopg://compliance_app:{app_pw}@127.0.0.1:{port}/{TEST_DB_NAME}"
        "?sslmode=disable"
    )
    eval_url = (
        f"postgresql+psycopg://compliance_evaluator:{eval_pw}@127.0.0.1:{port}/{TEST_DB_NAME}"
        "?sslmode=disable"
    )
    env.update(
        {
            "MIGRATION_DATABASE_URL": admin_url,
            "DATABASE_URL": app_url,
            "APP_DB_PASSWORD": app_pw,
            "EVALUATOR_DB_PASSWORD": eval_pw,
            "TEST_MIGRATION_DATABASE_URL": admin_url,
            "TEST_DATABASE_URL": app_url,
            "TEST_EVALUATOR_DATABASE_URL": eval_url,
            "EXECUTION_MODE": "SIMULATION",
            "LAB_ENABLED": "false",
        }
    )
    return env


def run_postgres_suite(
    *,
    image: str = DEFAULT_IMAGE,
    pytest_args: list[str] | None = None,
    keep_container: bool = False,
) -> int:
    """Spin up ephemeral pgvector container, migrate, run tests/test_postgres.py, and clean up."""
    port = _pick_free_port()
    token = secrets.token_hex(6)
    container_name = f"iso27001-pgtest-{token}"
    migrator_pw = secrets.token_hex(20)
    app_pw = secrets.token_hex(20)
    eval_pw = secrets.token_hex(20)

    start_cmd = [
        "docker",
        "run",
        "-d",
        "--name",
        container_name,
        "-p",
        f"127.0.0.1:{port}:5432",
        "-e",
        f"POSTGRES_USER={MIGRATOR_USER}",
        "-e",
        f"POSTGRES_PASSWORD={migrator_pw}",
        "-e",
        f"POSTGRES_DB={TEST_DB_NAME}",
        image,
    ]
    created = subprocess.run(start_cmd, capture_output=True, text=True, check=False)
    if created.returncode != 0:
        err_msg = (created.stderr or created.stdout).strip()
        sys.stderr.write(f"Không thể khởi tạo container '{image}': {err_msg}\n")
        return created.returncode or 1

    try:
        env = build_test_env(port, migrator_pw=migrator_pw, app_pw=app_pw, eval_pw=eval_pw)
        env["PYTHONUNBUFFERED"] = "1"
        print(f"[pg-runner] Container {container_name} listening on 127.0.0.1:{port}", flush=True)
        _wait_for_postgres(env["TEST_MIGRATION_DATABASE_URL"])
        print("[pg-runner] PostgreSQL ready; configuring roles & running Alembic...", flush=True)
        python = sys.executable

        for step_name, cmd in (
            ("configure-db-roles", [python, "-m", "compliance_ai.cli", "configure-db-roles"]),
            ("alembic upgrade head", [python, "-m", "alembic", "upgrade", "head"]),
        ):
            proc = subprocess.run(cmd, cwd=ROOT, env=env, timeout=120, check=False)
            if proc.returncode != 0:
                sys.stderr.write(f"Bước '{step_name}' thất bại với mã {proc.returncode}.\n")
                return proc.returncode

        print("[pg-runner] Running pytest tests/test_postgres.py...", flush=True)
        extra = list(pytest_args or ["-v"])
        test_proc = subprocess.run(
            [python, "-m", "pytest", "tests/test_postgres.py", *extra],
            cwd=ROOT,
            env=env,
            check=False,
        )
        return test_proc.returncode
    finally:
        if not keep_container:
            subprocess.run(
                ["docker", "rm", "-f", container_name],
                capture_output=True,
                text=True,
                check=False,
            )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", default=DEFAULT_IMAGE)
    parser.add_argument("--keep-container", action="store_true")
    args, extra_pytest_args = parser.parse_known_args()
    return run_postgres_suite(
        image=args.image,
        pytest_args=extra_pytest_args or ["-v"],
        keep_container=args.keep_container,
    )


if __name__ == "__main__":
    raise SystemExit(main())
