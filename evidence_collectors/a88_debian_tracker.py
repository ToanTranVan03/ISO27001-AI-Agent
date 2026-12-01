"""Compare one saved A.8.8 inventory with a local Debian Security Tracker snapshot."""

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

from evidence_collectors import a88_daily_inventory as daily
from evidence_collectors import a88_repeat_inventory as inventory

TRACKER_URL = "https://security-tracker.debian.org/tracker/data/json"
PACKAGE = re.compile(r"[a-z0-9][a-z0-9+.-]+")
ISSUE = re.compile(r"CVE-[0-9]{4}-[0-9]{4,}")
APPLIES = "advisory_applies"
NO_MATCH = "no_applicable_advisory_found"
UNKNOWN = "insufficient_information"


def version_parts(version: str) -> tuple[int, str, str]:
    epoch, separator, body = version.partition(":")
    if not separator:
        epoch, body = "0", epoch
    upstream, dash, revision = body.rpartition("-")
    if not dash:
        upstream, revision = revision, "0"
    if not (
        re.fullmatch(r"[0-9]+", epoch)
        and re.fullmatch(r"[0-9][0-9A-Za-z.+~:-]*", upstream)
        and re.fullmatch(r"[0-9A-Za-z.+~]+", revision)
    ):
        raise ValueError(f"Invalid Debian version: {version!r}")
    return int(epoch), upstream, revision


def _version_order(char: str) -> int:
    if char == "~":
        return -1
    if not char or char.isdigit():
        return 0
    return ord(char) if char.isalpha() else ord(char) + 256


def _compare_component(left: str, right: str) -> int:
    while left or right:
        while (left and not left[0].isdigit()) or (right and not right[0].isdigit()):
            first, second = _version_order(left[:1]), _version_order(right[:1])
            if first != second:
                return first - second
            left, right = left[1:], right[1:]
        left_number = re.match(r"[0-9]*", left).group().lstrip("0")
        right_number = re.match(r"[0-9]*", right).group().lstrip("0")
        if len(left_number) != len(right_number):
            return len(left_number) - len(right_number)
        if left_number != right_number:
            return 1 if left_number > right_number else -1
        left, right = left.lstrip("0123456789"), right.lstrip("0123456789")
    return 0


def compare_versions(left: str, right: str) -> int:
    left_epoch, left_upstream, left_revision = version_parts(left)
    right_epoch, right_upstream, right_revision = version_parts(right)
    return (
        left_epoch - right_epoch
        or _compare_component(left_upstream, right_upstream)
        or _compare_component(left_revision, right_revision)
    )


def read_source_map(content: bytes) -> dict:
    mapping = defaultdict(set)
    for row in content.decode("utf-8-sig").splitlines():
        binary, version, architecture, source, source_version, status = row.split("\t")
        if status == "installed" and architecture and PACKAGE.fullmatch(source):
            if source_version:
                mapping[binary, version].add((source, source_version, architecture))
    return mapping


def issue_result(version: str, record: dict) -> tuple[str, str]:
    state = record.get("status")
    fixed = record.get("fixed_version")
    if state == "resolved" and fixed == "0":
        return NO_MATCH, "Debian ghi phiên bản trong kho không bị ảnh hưởng (fixed_version=0)."
    if state == "resolved" and isinstance(fixed, str) and fixed:
        try:
            older = compare_versions(version, fixed) < 0
        except ValueError:
            return UNKNOWN, "Phiên bản nguồn hoặc mốc sửa không hợp lệ."
        if older:
            return APPLIES, "Phiên bản nguồn thấp hơn mốc sửa của bản phát hành."
        return NO_MATCH, "Phiên bản nguồn bằng hoặc cao hơn mốc sửa của bản phát hành."
    if state == "open":
        repositories = record.get("repositories", {})
        if isinstance(repositories, dict) and version in repositories.values():
            return APPLIES, "Debian ghi open và phiên bản nguồn khớp phiên bản kho được nêu."
    return UNKNOWN, "Tracker chưa xác định được ảnh hưởng trên chính phiên bản nguồn đã lưu."


def release_records(issues: dict, release: str):
    for key, item in issues.items():
        if ISSUE.fullmatch(key) and isinstance(item, dict):
            releases = item.get("releases", {})
            record = releases.get(release) if isinstance(releases, dict) else None
            if isinstance(record, dict):
                yield key, record


def compare_inventory(rows: list[str], mapping: dict, tracker: dict, release: str) -> list[dict]:
    if not any(
        next(release_records(issues, release), None) for issues in tracker.values()
        if isinstance(issues, dict)
    ):
        raise ValueError(f"Bản dữ liệu Tracker không có dòng CVE cho Debian {release}.")
    result = []
    observed_pairs = Counter(tuple(row.split("\t")) for row in rows)
    for number, row in enumerate(rows, start=1):
        fields = row.split("\t")
        binary, version = (fields + ["", ""])[:2]
        item = {"inventory_line": number, "binary_package": binary, "binary_version": version,
                "status": UNKNOWN, "applicable": [], "unresolved": [], "excluded_records": 0}
        result.append(item)
        if len(fields) != 2 or not PACKAGE.fullmatch(binary) or not version:
            item["reason"] = "Dòng kiểm kê thiếu tên hoặc phiên bản gói nhị phân."
            continue
        try:
            version_parts(version)
        except ValueError:
            item["reason"] = "Phiên bản gói nhị phân không hợp lệ."
            continue
        sources = mapping.get((binary, version), set())
        if observed_pairs[tuple(fields)] != 1 or len(sources) != 1:
            item["reason"] = "Thiếu ánh xạ duy nhất theo tên và phiên bản nhị phân đã lưu."
            continue
        source, source_version, arch = next(iter(sources))
        item.update(source_package=source, source_version=source_version, architecture=arch)
        try:
            version_parts(source_version)
        except ValueError:
            item["reason"] = "Thiếu phiên bản gói nguồn hợp lệ."
            continue
        issues = tracker.get(source)
        if issues is None:
            item.update(status=NO_MATCH, reason="Không thấy gói nguồn trong bản Tracker đã lưu.")
            continue
        if not isinstance(issues, dict):
            item["reason"] = "Dữ liệu Tracker của gói nguồn không hợp lệ."
            continue
        selected = list(release_records(issues, release))
        item["release_records"] = len(selected)
        item["excluded_records"] = sum(bool(ISSUE.fullmatch(key)) for key in issues) - len(selected)
        if not selected:
            item["reason"] = "Gói nguồn xuất hiện nhưng thiếu dòng CVE cho đúng bản phát hành."
            continue
        for issue, record in selected:
            verdict, reason = issue_result(source_version, record)
            if verdict == NO_MATCH:
                continue
            key = "applicable" if verdict == APPLIES else "unresolved"
            item[key].append({
                "cve": issue, "url": f"https://security-tracker.debian.org/tracker/{issue}",
                "debian_status": record.get("status"), "fixed_version": record.get("fixed_version"),
                "archive_versions": record.get("repositories", {}), "reason": reason,
            })
        if item["applicable"]:
            item.update(status=APPLIES, reason="Có dòng CVE khớp quy tắc đối chiếu cấp gói nguồn.")
        elif item["unresolved"]:
            item["reason"] = "Còn dòng CVE chưa đủ căn cứ xác định cho phiên bản nguồn đã lưu."
        else:
            item.update(status=NO_MATCH, reason="Các dòng CVE đúng bản phát hành đã kiểm đều loại.")
    return result


def sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def read_time(path: Path) -> str:
    return daily.observation_time(path.read_text(encoding="ascii").strip()).isoformat()


def make_report(args: argparse.Namespace) -> dict:
    now = datetime.now(UTC)
    baseline = inventory.load_baseline(daily.BASELINE)
    row = daily.read_row(args.inventory, baseline, now)
    if row.status == daily.REJECTED:
        raise ValueError(row.note)
    inventory_bytes = args.inventory.read_bytes()
    if args.inventory.with_suffix(".sha256").read_text(encoding="ascii").split() != [
        sha256(inventory_bytes), args.inventory.name,
    ]:
        raise ValueError("SHA-256 bản kiểm kê không khớp.")
    saved = json.loads(inventory_bytes)
    fields = dict(line.split("=", 1) for line in saved["os_release"].splitlines() if "=" in line)
    release = fields.get("VERSION_CODENAME", "").strip('"')
    if fields.get("ID", "").strip('"') != "debian" or not release:
        raise ValueError("Thiếu mã bản phát hành Debian trong bản kiểm kê.")
    folder = args.tracker.parent
    raw = args.tracker.read_bytes()
    tracker_digest = sha256(raw)
    if tracker_digest != args.tracker_sha256.lower():
        raise ValueError("SHA-256 bản Tracker không khớp.")
    map_identity = (folder / "debian-source-map-identity.txt").read_text(encoding="ascii").split()
    if map_identity != [saved["container_id"], saved["image_digest"], "true"]:
        raise ValueError("Tài sản hoặc image của ánh xạ gói nguồn không khớp bản kiểm kê.")
    map_bytes = (folder / "debian-source-map.tsv").read_bytes()
    rows = saved["raw_probe"]["observations"]["inventory"].splitlines()
    tracker = json.loads(raw)
    if not isinstance(tracker, dict):
        raise ValueError("Bản Tracker không có cấu trúc theo gói nguồn.")
    packages = compare_inventory(rows, read_source_map(map_bytes), tracker, release)
    counts = Counter(row["status"] for row in packages)
    headers = (folder / "tracker-http1.headers").read_text(encoding="latin1").splitlines()
    last_modified = next((line.partition(":")[2].strip() for line in headers
                          if line.lower().startswith("last-modified:")), None)
    return {
        "kind": "A88_DEBIAN_TRACKER_SINGLE_SNAPSHOT",
        "control_id": saved["control_id"], "assessment_id": saved["assessment_id"],
        "finding_id": saved["finding_id"], "asset_id": row.asset_id,
        "container_id": saved["container_id"], "image_digest": saved["image_digest"],
        "release": release, "compared_at": now.astimezone(daily.LOCAL_ZONE).isoformat(),
        "inventory": {"filename": args.inventory.name, "sha256": sha256(inventory_bytes),
                      "observed_at": saved["raw_probe"]["observed_at"],
                      "purpose": saved["purpose"]},
        "tracker": {"url": TRACKER_URL, "sha256": tracker_digest,
                    "retrieved_at": read_time(folder / "tracker-http1-retrieved-at.txt"),
                    "last_modified_http": last_modified, "filename": args.tracker.name},
        "source_map": {"filename": "debian-source-map.tsv", "sha256": sha256(map_bytes),
                       "retrieved_at": read_time(folder / "debian-source-map-retrieved-at.txt"),
                       "join": "exact archived binary package/version, unique on both sides"},
        "summary": {
            "total_package_rows": len(rows),
            "compared_package_rows": counts[APPLIES] + counts[NO_MATCH],
            "package_rows_with_source_mapping": sum("source_package" in p for p in packages),
            "package_rows_with_unresolved_cves": sum(bool(p["unresolved"]) for p in packages),
            **{key: counts[key] for key in (APPLIES, NO_MATCH, UNKNOWN)},
        },
        "scope": [
            "Đối chiếu một bản kiểm kê container với snapshot Tracker tải sau đó.",
            "Ứng viên cấp gói nguồn cần rà thành phần nhị phân áp dụng, nguồn gốc và cấu hình.",
            "Kỳ kiểm kê, kết quả quét thực tế và hồ sơ vá OS trên VM được theo dõi riêng.",
        ],
        "packages": packages,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--tracker", required=True, type=Path)
    parser.add_argument("--tracker-sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        result = make_report(args)
        with args.output.open("x", encoding="utf-8") as target:
            json.dump(result, target, ensure_ascii=False, indent=2)
            target.write("\n")
        print(json.dumps(result["summary"], ensure_ascii=False))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"A.8.8 — {exc}\n")


if __name__ == "__main__":
    main()
