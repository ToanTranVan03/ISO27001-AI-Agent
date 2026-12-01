"""Assess one Debian package and two lab accounts on a disposable Docker asset."""

import argparse
import subprocess
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

from agent_core import a8_assessment as a8
from evidence_collectors.a819_live_reads import APPROVED, PACKAGE
from scripts.compare_debian_inventory import archive, docker, measure, reference_status


INSTALL_CHECK = "installation_restricted"
PACKAGE_CHECK = "installed_software_approved"
ACCOUNTS = {"labadmin": "authorized_installer", "labworker": "regular_user"}
CASES = (
    ("approved", "approved-v1", "755", (True, True), "Compliant"),
    ("outside-list", "restricted-v1", "755", (True, False), "Partially Compliant"),
    ("expired-catalog", "expired-v1", "755", (True, None), "Insufficient Evidence"),
    ("out-of-scope-write", "approved-v1", "777", (False, True), "Partially Compliant"),
)


def package_check(catalog, measurement):
    if catalog["asset_id"] != measurement["asset_id"] or catalog["package"] != measurement["package"]:
        return None, "Danh mục sai tài sản hoặc sai phạm vi gói."
    observed = datetime.fromisoformat(measurement["finished_at"])
    if not datetime.fromisoformat(catalog["effective_at"]) <= observed < datetime.fromisoformat(catalog["expires_at"]):
        return None, "Danh mục hết hiệu lực hoặc chưa có hiệu lực tại lúc đo."
    status = reference_status(measurement["raw"], catalog["approved_version"])
    if status == "Insufficient Evidence":
        return None, "Thiếu phiên bản trong danh mục hoặc kết quả kiểm kê gói hợp lệ."
    if status == "Compliant":
        return True, "Tên và phiên bản gói đã cài khớp danh mục lab còn hiệu lực."
    return False, "Phiên bản gói đã cài nằm ngoài danh mục lab còn hiệu lực."


def permission_check(probes):
    by_account = {row["account"]: row for row in probes}
    if len(probes) != 2 or set(by_account) != set(ACCOUNTS):
        return None, "Thiếu phép đo cho hai vai trò lab."
    if any(row["test_w_rc"] not in (0, 1) or row["stderr"] for row in probes):
        return None, "Phép thử quyền không trả về kết quả kiểm tra hợp lệ."
    if len({row["uid"] for row in probes}) != 2 or any(not row["uid"].isdigit() or int(row["uid"]) == 0 for row in probes):
        return None, "Chưa xác nhận được hai tài khoản lab riêng biệt."
    if by_account["labworker"]["test_w_rc"] == 0:
        return False, "labworker ngoài phạm vi được phép nhưng có quyền ghi thư mục mẫu."
    if by_account["labadmin"]["test_w_rc"] != 0:
        return None, "Phép thử đối chứng của tài khoản được cấp quyền không xác nhận được quyền ghi."
    return True, "labadmin có quyền ghi và labworker bị từ chối tại cùng thư mục mẫu."


def evaluate(control, artifact, policy, inventory, rights, facts_expected, status_expected):
    if rights["asset_id"] != artifact["asset_id"] or rights["directory"] != artifact["directory"]:
        raise ValueError("Permission proof is from a different asset or directory")
    if inventory["asset_id"] != artifact["asset_id"]:
        raise ValueError("Package inventory is from a different asset")
    permission, permission_reason = permission_check(rights["accounts"])
    package, package_reason = package_check(policy, inventory)
    facts = dict(zip((INSTALL_CHECK, PACKAGE_CHECK), (permission, package)))
    result = a8.assess(control, {"facts": facts, "evidence_id": artifact["evidence_id"]}, "rules")
    criteria = {
        INSTALL_CHECK: dict(fact=permission, rationale=permission_reason, citations=["write-probes.json"]),
        PACKAGE_CHECK: dict(fact=package, rationale=package_reason, citations=["lab-catalog.json", "package-inventory.json"]),
    }
    for row in criteria.values():
        row["status"] = {True: "Compliant", False: "Non-Compliant", None: "Insufficient Evidence"}[row["fact"]]
        row["missing_evidence"] = row["rationale"] if row["fact"] is None else None
    return dict(**artifact, criteria=criteria, result=result, expected=status_expected,
                passed=(permission, package) == facts_expected and result["status"] == status_expected)


def exercise(output):
    name = "iso-a8-lab-a819-" + uuid4().hex[:12]
    asset = docker("compose", "-p", name, "-f", "docker-compose.a8.yml", "run",
                   "--detach", "--rm", "--no-deps", "--pull", "never", "--name", name, "a8-lab")
    try:
        for _ in range(30):
            if docker("inspect", "--format", "{{.State.Health.Status}}", asset) == "healthy":
                break
            time.sleep(0.5)
        else:
            raise RuntimeError("Disposable A.8.19 lab did not become ready")
        if docker("inspect", "--format", "{{.HostConfig.NetworkMode}}", asset) != "none":
            raise RuntimeError("A.8.19 lab requires a disconnected Docker network")
        image = docker("inspect", "--format", "{{.Image}}", asset)
        before = docker("exec", asset, "sha256sum", "/var/lib/dpkg/status", "/etc/os-release")
        locked_at = datetime.now(UTC)
        policy_headers = dict(asset_id=asset, package=PACKAGE, origin="synthetic-lab-policy")
        catalogs = [
            dict(**policy_headers, version=version, approved_version=approved,
                 effective_at=(locked_at-timedelta(days=days)).isoformat(),
                 expires_at=(locked_at+timedelta(days=expiry)).isoformat())
            for version, approved, days, expiry in (
                ("approved-v1", APPROVED, 0, 1), ("restricted-v1", "12.4+deb12u14", 0, 1),
                ("expired-v1", APPROVED, 2, -1))
        ]
        catalog_hash = archive(output / "lab-catalog.json", dict(locked_at=locked_at.isoformat(), catalogs=catalogs))
        catalog_by_version = {c["version"]: c for c in catalogs}
        fmt = "${Package}\t${db:Status-Status}\t${Version}\n"
        raw, timing = measure(lambda: docker("exec", asset, "dpkg-query", "-W", f"-f={fmt}", PACKAGE))
        inventory = dict(asset_id=asset, package=PACKAGE, raw=raw, **timing)
        inventory_hash = archive(output / "package-inventory.json", inventory)
        rights_by_case = {}
        for case, _, mode, _, _ in CASES:
            directory = "/lab/a819-permission-trial/" + case
            docker("exec", asset, "install", "-d", "-o", "labadmin", "-g", "labadmin", "-m", mode, directory)
            stat = docker("exec", asset, "stat", "-c", "%a %U %G", directory)
            rows = []
            for account, role in ACCOUNTS.items():
                uid = docker("exec", "--user", account, asset, "/usr/bin/id", "-u")
                command = ["docker", "exec", "--user", account, asset, "/usr/bin/test", "-w", directory]
                proc = subprocess.run(command, capture_output=True, text=True, timeout=10)
                rows.append(dict(account=account, role=role, uid=uid,
                                 test_w_rc=proc.returncode, stderr=proc.stderr.strip(), command=command,
                                 observed_at=datetime.now(UTC).isoformat()))
            rights_by_case[case] = dict(asset_id=asset, directory=directory, resource_stat=stat, accounts=rows)
        rights_hash = archive(output / "write-probes.json", rights_by_case)
        after = docker("exec", asset, "sha256sum", "/var/lib/dpkg/status", "/etc/os-release")
        control = next(c for c in a8.catalog("live") if c["control_id"] == "A.8.19")
        results = []
        for case, version, _, facts_expected, expected in CASES:
            rights = rights_by_case[case]
            artifact = dict(case=case, policy_version=version, asset_id=asset, directory=rights["directory"],
                            catalog_sha256=catalog_hash, inventory_sha256=inventory_hash, rights_sha256=rights_hash)
            artifact["evidence_id"] = "A819LAB-" + a8.digest(artifact)[:24]
            results.append(evaluate(control, artifact, catalog_by_version[version], inventory, rights, facts_expected, expected))
            print(f"{case}: {artifact['evidence_id']} {results[-1]['result']['status']}")
        report = dict(scope="one installed Debian package and fixed lab directory permissions",
                      control_id=control["control_id"], rubric_version=control["rubric_version"], engine="rules",
                      asset_id=asset, image_id=image, snapshot_before=before, snapshot_after=after,
                      passed=before == after and all(r["passed"] for r in results), cases=results)
        archive(output / "report.json", report)
        return report["passed"]
    finally:
        docker("stop", asset)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir()
    return 0 if exercise(args.output) else 1


if __name__ == "__main__":
    raise SystemExit(main())
