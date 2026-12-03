"""Collect and track the 02–05 December A.8.8 lab inventory series."""

import argparse
import hashlib
import json
import subprocess
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

from evidence_collectors import a88_repeat_inventory as inventory

LOCAL_ZONE = timezone(timedelta(hours=7))
PERIODS = tuple(datetime(2026, 12, day, 13, tzinfo=LOCAL_ZONE) for day in range(2, 6))
WINDOW = timedelta(minutes=15)
WORK = Path(__file__).resolve().parents[1] / "work"
BASELINE = WORK / "a88-container-inventory-initial-2911.json"
OUTPUT = WORK / "a88-daily-1201"

UPCOMING = "Chưa đến kỳ"
WAITING = "Chờ thu"
ON_TIME = "Đúng kỳ"
OUTSIDE = "Ngoài lịch"
REJECTED = "Bị loại"


@dataclass(frozen=True)
class InventoryRow:
    period: datetime | None
    observed_at: datetime | None
    asset_id: str
    report: str
    status: str
    note: str


def observation_time(value: str) -> datetime:
    observed = datetime.fromisoformat(value)
    if observed.utcoffset() is None:
        raise ValueError("Giờ quan sát thiếu múi giờ.")
    return observed.astimezone(LOCAL_ZONE)


def period_for(when: datetime) -> datetime | None:
    return next((period for period in PERIODS if abs(when - period) <= WINDOW), None)


def check_report(report: dict, baseline: dict, now: datetime) -> None:
    if report["raw_probe"]["asset_id"] != baseline["raw_probe"]["asset_id"]:
        raise ValueError("Mã tài sản khác baseline Debian lab.")
    for field in inventory.BASELINE_FIELDS:
        if report[field] != baseline[field]:
            raise ValueError(f"Trường {field} khác baseline.")
    if (
        report["kind"] != inventory.REPORT_KIND
        or report["baseline_sha256"] != inventory.BASELINE_SHA
        or report["profile"] != "mixed"
        or report["periodicity_verified"] is not False
        or report["purpose"] not in {"smoke", "collection"}
    ):
        raise ValueError("Sai loại nguồn hoặc phạm vi kiểm kê lab.")
    probe = report["raw_probe"]
    observed = observation_time(probe["observed_at"])
    if not observation_time(baseline["raw_probe"]["observed_at"]) < observed <= now:
        raise ValueError("Giờ quan sát nằm ngoài khoảng từ baseline đến hiện tại.")
    observations = probe["observations"]
    advisory = json.dumps(observations["advisory_catalog"], sort_keys=True).encode()
    if (
        probe["control_id"] != report["control_id"] or probe["collection_errors"]
        or observations["inventory_rc"] != 0 or not observations["inventory"].strip()
        or hashlib.sha256(advisory).hexdigest() != baseline["advisory_sha256"]
    ):
        raise ValueError("Kết quả kiểm kê thiếu dữ kiện hoặc danh mục cảnh báo không khớp.")


def read_row(path: Path, baseline: dict, now: datetime) -> InventoryRow:
    row = InventoryRow(None, None, "", path.name, REJECTED, "")
    try:
        sidecar = path.with_suffix(".sha256")
        if path.is_symlink() or sidecar.is_symlink():
            raise ValueError("Nguồn và tệp SHA-256 phải là tệp gốc trong thư mục thu.")
        content = path.read_bytes()
        report = json.loads(content)
        observed = observation_time(report["raw_probe"]["observed_at"])
        row = replace(row, observed_at=observed, period=period_for(observed),
                      asset_id=report["raw_probe"]["asset_id"])
        if sidecar.read_text(encoding="ascii").split() != [
            hashlib.sha256(content).hexdigest(), path.name,
        ]:
            raise ValueError("SHA-256 hoặc tên tệp trong sidecar không khớp.")
        check_report(report, baseline, now)
    except FileNotFoundError:
        return replace(row, note="Thiếu báo cáo hoặc tệp SHA-256.")
    except (OSError, KeyError, ValueError, TypeError, AttributeError) as exc:
        return replace(row, note=f"Hồ sơ không hợp lệ ({exc}).")
    if report["purpose"] == "smoke":
        return replace(row, period=None, status=OUTSIDE, note="Lượt thử dùng cảnh báo mô phỏng.")
    if row.period is None:
        return replace(row, status=OUTSIDE, note="Giờ quan sát ngoài cửa sổ của chuỗi thử.")
    return replace(row, status=ON_TIME, note="Kiểm kê gói lab với cảnh báo mô phỏng.")


def tracking(directory: Path, baseline: dict, now: datetime) -> list[InventoryRow]:
    def order(row: InventoryRow) -> tuple[datetime, bool, str]:
        observed = row.observed_at or now
        return observed, row.report != inventory.report_filename(row.asset_id, observed), row.report

    checked = [read_row(path, baseline, now) for path in directory.glob("a88-inventory-*.json")]
    checked.sort(key=order)
    filled = {}
    extras = []
    seen = set()
    for row in checked:
        identity = (row.asset_id, row.observed_at)
        if row.status != REJECTED:
            if identity in seen:
                row = replace(row, status=REJECTED, note="Trùng mã tài sản và giờ quan sát.")
            elif row.status == ON_TIME and row.period in filled:
                row = replace(row, status=REJECTED, note="Kỳ này đã có báo cáo được chấp nhận.")
            seen.add(identity)
        if row.status == ON_TIME:
            filled[row.period] = row
        else:
            extras.append(row)

    planned = []
    for period in PERIODS:
        if period in filled:
            planned.append(filled[period])
            continue
        rejected = next((row for row in extras
                         if row.period == period and row.status == REJECTED), None)
        if rejected and now >= period - WINDOW:
            planned.append(rejected)
            extras.remove(rejected)
            continue
        planned.append(InventoryRow(
            period, None, baseline["raw_probe"]["asset_id"], "",
            UPCOMING if now < period - WINDOW else WAITING,
            "Đã qua cửa sổ thu." if now > period + WINDOW else "",
        ))
    return extras + planned


def check_docker(baseline: dict) -> None:
    try:
        inventory.docker("info", "--format", "{{.ServerVersion}}")
    except FileNotFoundError as exc:
        raise ValueError("Không tìm thấy Docker CLI.") from exc
    except subprocess.SubprocessError as exc:
        raise ValueError("Docker chưa sẵn sàng hoặc phiên hiện tại thiếu quyền truy cập.") from exc
    try:
        identity = inventory.docker("inspect", "--type", "container", "--format",
                                    "{{.Id}} {{.Image}} {{.State.Running}}", "iso-a8-lab")
    except subprocess.SubprocessError as exc:
        raise ValueError("Không đọc được container lab iso-a8-lab.") from exc
    expected = [baseline["container_id"].encode(), baseline["image_digest"].encode()]
    if identity.split()[:2] != expected:
        raise ValueError("Sai tài sản Debian lab hoặc image đã đổi so với baseline.")
    if identity.split()[2:] != [b"true"]:
        raise ValueError("Container Debian iso-a8-lab đang tắt.")


def collect_daily(directory: Path, baseline: dict) -> tuple[Path, str]:
    now = datetime.now(LOCAL_ZONE)
    period = period_for(now)
    if period is None:
        raise ValueError("Ngoài lịch thử 02–05/12 lúc 13:00 (UTC+7), cửa sổ 12:45–13:15.")

    directory.mkdir(parents=True, exist_ok=True)
    lock = directory / f".collect-{period.date().isoformat()}.lock"
    try:
        lock.mkdir()
    except FileExistsError as exc:
        raise ValueError("Kỳ này đang được thu. Kiểm tra tiến trình trước khi chạy lại.") from exc
    try:
        if any(row.period == period and row.status == ON_TIME
               for row in tracking(directory, baseline, now)):
            raise ValueError("Kỳ này đã có báo cáo đúng kỳ, bỏ lượt thu trùng.")
        check_docker(baseline)
        report = inventory.collect(baseline, "collection")
        check_report(report, baseline, datetime.now(LOCAL_ZONE))
        return inventory.save_report(report, directory)
    finally:
        lock.rmdir()


def markdown(rows: list[InventoryRow]) -> str:
    def timestamp(value: datetime | None) -> str:
        return value.strftime("%d/%m/%Y %H:%M:%S") if value else "—"

    lines = [
        "Giờ Việt Nam (UTC+7) · A88-DAILY-1201",
        "",
        "| Kỳ dự kiến | Giờ thu thực tế | Mã tài sản | Báo cáo | Trạng thái | Ghi chú |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        cells = (timestamp(row.period), timestamp(row.observed_at), row.asset_id,
                 row.report, row.status, row.note)
        lines.append("| " + " | ".join(str(value or "—").replace("|", r"\|")
                                       .replace("\n", " ") for value in cells) + " |")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Thu và theo dõi kiểm kê A.8.8 hằng ngày.")
    parser.add_argument("command", choices=("collect", "status"))
    args = parser.parse_args()
    try:
        baseline = inventory.load_baseline(BASELINE)
        if args.command == "collect":
            path, digest = collect_daily(OUTPUT, baseline)
            print(f"Đã lưu {path} · SHA-256 {digest}\n")
        print(markdown(tracking(OUTPUT, baseline, datetime.now(LOCAL_ZONE))))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"A.8.8 — {exc}\n")


if __name__ == "__main__":
    main()
