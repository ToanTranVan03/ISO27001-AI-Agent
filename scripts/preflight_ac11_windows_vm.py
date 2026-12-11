"""One-command read-only AC11 Windows VM preflight checker (VMware Workstation + WinRM).

Usage:
  python scripts/preflight_ac11_windows_vm.py --config configs/lab.vmware-winrm.example.yaml
"""

from __future__ import annotations

import argparse
import json
import sys
from io import TextIOWrapper
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
for entry in (str(ROOT), str(SRC)):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from compliance_ai.lab import locate_vmrun, preview  # noqa: E402


def main() -> int:
    if isinstance(sys.stdout, TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    load_dotenv(ROOT / ".env")

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config",
        type=Path,
        default=ROOT / "configs" / "lab.vmware-winrm.example.yaml",
        help="Tệp cấu hình allowlist cho Windows VM cô lập.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Kiểm tra thêm điều kiện approval_ticket cho bước lập kế hoạch dry-run.",
    )
    args = parser.parse_args()

    vmrun = locate_vmrun()
    report = preview(args.config, dry_run=args.dry_run, probe=True, vmrun_path=vmrun)
    output = {
        "protocol": "ac11-windows-vm-preflight-v1",
        "config": str(args.config),
        "vmrun_detected": str(vmrun) if vmrun else None,
        "result": report,
        "next_steps_when_vm_started": [
            "1. Bật VM Windows cô lập trong VMware Workstation và tạo snapshot sạch trùng tên.",
            (
                "2. Trên VM Windows (mạng Host-Only/NAT cô lập), bật WinRM cổng 5985 "
                "và tạo tài khoản thử."
            ),
            (
                "3. Khai báo LAB_WINRM_USER, LAB_WINRM_PASSWORD trong .env và sao chép "
                "configs/lab.vmware-winrm.example.yaml thành cấu hình cục bộ với enabled=true."
            ),
            (
                "4. Chạy lại lệnh preflight này hoặc "
                "`python -m compliance_ai.cli lab-check --config <file> --read-only --probe`."
            ),
        ],
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0 if report["status"] in {"READY_READ_ONLY", "READY_DRY_RUN"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
