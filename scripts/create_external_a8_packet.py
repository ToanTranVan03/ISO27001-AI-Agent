"""Build a reproducible blind A.8 research packet for an external reviewer."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

LABELS = ("Compliant", "Non-Compliant", "Insufficient Evidence")
CRITERIA = [
    {
        "criterion_id": "A88-C01",
        "control_id": "A.8.8",
        "title": "Tính định kỳ của quét lỗ hổng",
        "question": (
            "Lịch sử quét có truy được về chính sách tần suất, tài sản trong phạm vi "
            "và các kỳ cần thiết không?"
        ),
        "evidence": ["A88-C01-scope.json", "A88-C01-scan-history.json"],
    },
    {
        "criterion_id": "A88-C02",
        "control_id": "A.8.8",
        "title": "Độ phủ và xử lý ngoại lệ quét",
        "question": (
            "Có thể xác định tài sản thuộc phạm vi, tài sản đã được quét và cách xử lý "
            "ngoại lệ không?"
        ),
        "evidence": ["A88-C02-inventory.json", "A88-C02-scan-coverage.json"],
    },
    {
        "criterion_id": "A813-C01",
        "control_id": "A.8.13",
        "title": "Kiểm thử khôi phục",
        "question": (
            "Hồ sơ cho thấy phép khôi phục được thử trên mục tiêu phù hợp và kết quả "
            "được kiểm tra độc lập không?"
        ),
        "evidence": ["A813-C01-backup-policy.json", "A813-C01-restore-test.json"],
    },
    {
        "criterion_id": "A813-C02",
        "control_id": "A.8.13",
        "title": "Tính toàn vẹn bản sao lưu",
        "question": (
            "Có thể truy nguồn bản sao lưu, checksum, thời điểm và kiểm tra tính toàn vẹn "
            "tương ứng không?"
        ),
        "evidence": ["A813-C02-backup-index.json", "A813-C02-integrity-check.json"],
    },
    {
        "criterion_id": "A815-C01",
        "control_id": "A.8.15",
        "title": "Tạo lập và lưu giữ log",
        "question": (
            "Bằng chứng cho thấy sự kiện liên quan được ghi, bảo vệ và giữ theo quy tắc "
            "áp dụng không?"
        ),
        "evidence": ["A815-C01-logging-policy.json", "A815-C01-log-sample.json"],
    },
    {
        "criterion_id": "A819-C01",
        "control_id": "A.8.19",
        "title": "Kiểm soát cài đặt phần mềm",
        "question": (
            "Hồ sơ có liên kết gói phần mềm, nguồn, phê duyệt và kết quả cài đặt trên "
            "tài sản trong phạm vi không?"
        ),
        "evidence": ["A819-C01-install-policy.json", "A819-C01-install-receipt.json"],
    },
]

SOURCES = {
    "A88-C01-scope.json": {
        "assessment_id": "SYN-EXT-A8-01",
        "asset_group": "Debian batch nodes",
        "scope_revision": "scope-r3",
        "scan_cadence": "quarterly",
        "exception_owner_role": "security operations",
    },
    "A88-C01-scan-history.json": {
        "assessment_id": "SYN-EXT-A8-01",
        "asset_group": "Debian batch nodes",
        "runs": [
            {
                "period": "2026-Q1",
                "completed_at": "2026-03-28T10:15:00+07:00",
                "report_id": "SCAN-101",
                "source": "scanner-A",
            },
            {
                "period": "2026-Q2",
                "completed_at": "2026-06-30T16:05:00+07:00",
                "report_id": "SCAN-144",
                "source": "scanner-A",
            },
        ],
        "exceptions": [
            {"asset_id": "BATCH-07", "period": "2026-Q2", "ticket": "EX-44", "state": "reviewed"}
        ],
    },
    "A88-C02-inventory.json": {
        "assessment_id": "SYN-EXT-A8-02",
        "inventory_snapshot": "INV-220",
        "captured_at": "2026-09-30T09:00:00+07:00",
        "assets": [
            {"asset_id": "API-01", "zone": "prod-sim"},
            {"asset_id": "API-02", "zone": "prod-sim"},
            {"asset_id": "API-03", "zone": "prod-sim"},
        ],
    },
    "A88-C02-scan-coverage.json": {
        "assessment_id": "SYN-EXT-A8-02",
        "scan_id": "SCAN-220",
        "completed_at": "2026-09-30T10:15:00+07:00",
        "target_asset_ids": ["API-01", "API-02"],
        "excluded_asset_ids": [
            {"asset_id": "API-03", "ticket": "EX-92", "approval_reference": "APR-17"}
        ],
        "report_reference": "SYN-REPORT-220",
    },
    "A813-C01-backup-policy.json": {
        "assessment_id": "SYN-EXT-A8-03",
        "service_id": "PAY-SIM",
        "restore_test_cadence": "twice yearly",
        "recovery_target_role": "service owner",
        "policy_revision": "backup-r5",
    },
    "A813-C01-restore-test.json": {
        "assessment_id": "SYN-EXT-A8-03",
        "test_id": "RESTORE-35",
        "backup_id": "BKP-351",
        "started_at": "2026-10-05T13:00:00+07:00",
        "target_environment": "isolated-recovery-sim",
        "result": "completed",
        "readback_check": "recorded",
        "reviewer_role": "service owner",
    },
    "A813-C02-backup-index.json": {
        "assessment_id": "SYN-EXT-A8-04",
        "service_id": "HR-SIM",
        "backup_id": "BKP-771",
        "created_at": "2026-11-10T01:00:00+07:00",
        "object_uri": "vault-sim://hr/771",
        "retention_until": "2027-05-10T01:00:00+07:00",
    },
    "A813-C02-integrity-check.json": {
        "assessment_id": "SYN-EXT-A8-04",
        "backup_id": "BKP-771",
        "checked_at": "2026-11-10T01:12:00+07:00",
        "algorithm": "SHA-256",
        "recorded_digest": "d4c3d25aebf4824ac1c105f203783f4257ffb183dc869beb81cb0f1c702acd9c",
        "observed_digest": "d4c3d25aebf4824ac1c105f203783f4257ffb183dc869beb81cb0f1c702acd9c",
        "check_actor_role": "backup operator",
    },
    "A815-C01-logging-policy.json": {
        "assessment_id": "SYN-EXT-A8-05",
        "service_id": "AUTH-SIM",
        "event_classes": ["authentication", "privilege_change"],
        "retention_days": 180,
        "write_access_role": "logging service",
        "policy_revision": "log-r2",
    },
    "A815-C01-log-sample.json": {
        "assessment_id": "SYN-EXT-A8-05",
        "service_id": "AUTH-SIM",
        "event_id": "EVT-551",
        "event_type": "privilege_change",
        "occurred_at": "2026-11-22T14:25:10+07:00",
        "ingested_at": "2026-11-22T14:25:12+07:00",
        "store_id": "LOG-SIM-2",
        "access_review_ticket": "LOG-REV-18",
    },
    "A819-C01-install-policy.json": {
        "assessment_id": "SYN-EXT-A8-06",
        "asset_id": "BUILD-SIM-03",
        "policy_revision": "software-r4",
        "approved_sources": ["internal-repository-sim"],
        "approval_roles": ["service owner", "platform operator"],
    },
    "A819-C01-install-receipt.json": {
        "assessment_id": "SYN-EXT-A8-06",
        "asset_id": "BUILD-SIM-03",
        "package": "libsample",
        "version": "2.4.1",
        "source": "internal-repository-sim",
        "change_ticket": "CHG-615",
        "approval_ids": ["APR-915", "APR-916"],
        "installed_at": "2026-11-24T11:30:00+07:00",
        "post_install_check": "recorded",
    },
}

RUBRIC = {
    "schema": "external-blind-a8-research-rubric-v1",
    "notice": "Rubric nghiên cứu của dự án; không trích dẫn hoặc thay thế văn bản ISO/IEC 27001.",
    "labels": {
        "Compliant": (
            "Các bằng chứng được viện dẫn đủ và phù hợp với câu hỏi nghiên cứu của tiêu chí."
        ),
        "Non-Compliant": (
            "Có bằng chứng trực tiếp, phù hợp cho thấy yêu cầu nghiên cứu không được đáp ứng."
        ),
        "Insufficient Evidence": (
            "Nguồn thiếu, không cùng phạm vi, không xác thực được hoặc chưa đủ "
            "để chọn hai nhãn còn lại."
        ),
    },
    "citation_rule": (
        "Dẫn đúng tên tệp trong gói và đường dẫn JSON bắt đầu bằng $; nhiều viện dẫn "
        "cách nhau bằng dấu chấm phẩy."
    ),
    "criteria": CRITERIA,
}

GUIDE = "\n".join(
    [
        "# Hướng dẫn chấm độc lập A.8 (một trang)",
        "",
        "## Trước khi bắt đầu",
        "Đây là bộ tình huống tổng hợp phục vụ nghiên cứu, không phải cuộc kiểm toán ISO "
        "và không chứa nhãn chuẩn. Hãy làm độc lập, chưa xem kết quả của Agent hoặc người "
        "chấm khác. Ghi họ tên/mã người chấm và thời điểm thực tế có múi giờ `+07:00` "
        "trong phiếu. Nếu đã xem kết quả Agent, khai đúng `seen_agent_result=yes`; nếu "
        "chưa xem, ghi `no`.",
        "",
        "## Cách chấm",
        "1. Đọc `rubric.json`, sau đó mở các tệp JSON được liệt kê cho từng tiêu chí "
        "trong `phieu-cham.csv`.",
        "2. Chấm từng dòng bằng đúng một nhãn: `Compliant`, `Non-Compliant` hoặc "
        "`Insufficient Evidence`. Áp dụng định nghĩa chung trong rubric; không suy diễn "
        "dữ kiện không có trong nguồn.",
        "3. Ghi viện dẫn có thể mở lại, ví dụ `A88-C01-scope.json:$.scan_cadence`. "
        "Nhiều viện dẫn phân cách bằng dấu chấm phẩy. Ghi lý do ngắn, nêu dữ kiện và "
        "giới hạn còn lại.",
        "4. Điền `reviewer`, `conclusion`, `citations`, `rationale`, `started_at`, "
        "`submitted_at` và `seen_agent_result`; giữ nguyên mã tiêu chí và packet ID. "
        "Lưu CSV UTF-8.",
        "5. Gửi phiếu đã điền riêng cho điều phối viên. Không sửa JSON nguồn hoặc rubric. "
        "Điều phối viên chỉ tính mức đồng thuận sau khi có hai phiếu hợp lệ cùng mã tiêu "
        "chí; bất đồng được giữ nguyên. Sau đó điều phối viên có thể chạy "
        "`python tinh_dong_thuan.py phieu-1.csv phieu-2.csv --output dong-thuan.json`.",
        "",
        "## Phạm vi và viện dẫn",
        "Sáu tiêu chí đại diện thuộc A.8.8, A.8.13, A.8.15 và A.8.19. Các mã, tài sản, "
        "thời điểm và dữ kiện đều tổng hợp. Tệp nguồn trong gói là toàn bộ căn cứ được "
        "cung cấp cho bài tập. Citation phải trỏ tới trường tồn tại, theo mẫu "
        "`ten-tep.json:$.field` hoặc `ten-tep.json:$.array[0].field`.",
        "",
    ]
)


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(
        "utf-8"
    )


def build(output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    rubric_bytes = (json.dumps(RUBRIC, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    guide_bytes = GUIDE.encode("utf-8")
    source_bytes = {
        name: (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        for name, data in SOURCES.items()
    }
    lock = {
        "schema": "external-blind-a8-packet-v1",
        "criteria": [row["criterion_id"] for row in CRITERIA],
        "rubric_sha256": sha(rubric_bytes),
        "guide_sha256": sha(guide_bytes),
        "sources": {name: sha(raw) for name, raw in sorted(source_bytes.items())},
    }
    packet_id = sha(canonical(lock))
    fields = [
        "packet_id",
        "criterion_id",
        "control_id",
        "reviewer",
        "conclusion",
        "citations",
        "rationale",
        "started_at",
        "submitted_at",
        "seen_agent_result",
    ]
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for criterion in CRITERIA:
        writer.writerow(
            {
                "packet_id": packet_id,
                "criterion_id": criterion["criterion_id"],
                "control_id": criterion["control_id"],
            }
        )
    form_bytes = stream.getvalue().encode("utf-8-sig")
    manifest = {
        **lock,
        "packet_id": packet_id,
        "form_sha256": sha(form_bytes),
        "labels": list(LABELS),
    }
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    archive_path = output_dir / "goi-cham-chuyen-gia-a8-v2.zip"
    if archive_path.exists():
        raise FileExistsError(f"Giữ nguyên gói hiện có: {archive_path}")
    agreement_path = (
        Path(__file__).resolve().parents[1]
        / "docs/a8-validation-artifacts/goi-cham-chuyen-gia-a8/tinh_dong_thuan.py"
    )
    agreement_script = agreement_path.read_bytes()
    members = {
        **source_bytes,
        "rubric.json": rubric_bytes,
        "HUONG-DAN-CHAM.md": guide_bytes,
        "phieu-cham.csv": form_bytes,
        "manifest.json": manifest_bytes,
        "tinh_dong_thuan.py": agreement_script,
    }
    with ZipFile(archive_path, "x", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name, raw in sorted(members.items()):
            archive.writestr(name, raw)
    (output_dir / "rubric.json").write_bytes(rubric_bytes)
    (output_dir / "HUONG-DAN-CHAM.md").write_bytes(guide_bytes)
    (output_dir / "manifest.json").write_bytes(manifest_bytes)
    return archive_path


if __name__ == "__main__":
    target = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path("docs/a8-validation-artifacts/goi-cham-chuyen-gia-a8")
    )
    print(build(target))
