"""Produce an isolated, synthetic A.8.13 backup and restore exercise."""

import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4


def write_exercise(source: Path, output: Path, asset_id: str, profile: str) -> None:
    if profile not in ("conforming", "mixed", "nonconforming", "incomplete"):
        raise ValueError("Unknown lab profile")
    output.mkdir()
    backup = output / "backup.dat"
    shutil.copyfile(source, backup)
    sealed_hash = hashlib.sha256(backup.read_bytes()).hexdigest()
    (output / "backup.sha256").write_text(sealed_hash + "\n", encoding="ascii")
    identity = {
        "backup_id": str(uuid4()),
        "asset_id": asset_id,
        "object_id": "lab-business-records",
    }
    backup_receipt = {
        **identity,
        "schema": "a813-backup-receipt-v1",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "backup_sha256": sealed_hash,
    }
    (output / "backup-receipt.json").write_text(json.dumps(backup_receipt), encoding="utf-8")

    if profile == "nonconforming":
        with backup.open("ab") as stream:
            stream.write(b"backup-corrupted-after-seal\n")
    with TemporaryDirectory(prefix="a813-restore-", dir=output) as temporary:
        restored = Path(temporary) / "restored.dat"
        shutil.copyfile(backup, restored)
        input_hash = hashlib.sha256(restored.read_bytes()).hexdigest()
        if profile in ("mixed", "nonconforming"):
            restored.write_bytes(b"restore-does-not-match\n")
        result_hash = hashlib.sha256(restored.read_bytes()).hexdigest()
        shutil.copyfile(restored, output / "restored.dat")

    if profile != "incomplete":
        restore_receipt = {
            **identity,
            "schema": "a813-restore-receipt-v1",
            "restore_id": str(uuid4()),
            "restored_at": datetime.now(timezone.utc).isoformat(),
            "input_sha256": input_hash,
            "restored_sha256": result_hash,
        }
        (output / "restore-receipt.json").write_text(json.dumps(restore_receipt), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("asset_id")
    parser.add_argument("profile", choices=("conforming", "mixed", "nonconforming", "incomplete"))
    args = parser.parse_args()
    write_exercise(args.source, args.output, args.asset_id, args.profile)


if __name__ == "__main__":
    main()
