"""Read-only structured system-export collectors for A.6, A.7, and remaining A.8 controls.

Strictly separates `READ_ONLY_SYSTEM_EXPORT_COLLECTOR` (38 controls: 8 A.6, 14 A.7,
and 16 non-container-probe A.8 controls) from `LIVE_CONTAINER_PROBE` (18 A.8 controls
measured directly on `iso-a8-lab`). Never performs writes and never claims live endpoint
inspection for exported operational files.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from agent_core.control_matrix import profiles as control_profiles
from evidence_collectors.a8_live import LIVE_IDS
from evidence_collectors.domain_readers import adapt_source_to_record_packet
from evidence_collectors.located_reader import read_locations

LIVE_CONTAINER_PROBE_TIER = "LIVE_CONTAINER_PROBE"
STRUCTURED_EXPORT_TIER = "READ_ONLY_SYSTEM_EXPORT_COLLECTOR"
ACCESS_MODE = "READ_ONLY"
MAX_EXPORT_BYTES = 15 * 1024 * 1024
ALLOWED_EXTENSIONS = frozenset({".json", ".csv", ".tsv", ".xlsx", ".pdf", ".docx", ".txt", ".log"})

LIVE_CONTAINER_PROBE_CONTROLS: frozenset[str] = frozenset(LIVE_IDS)


def structured_export_controls() -> frozenset[str]:
    """Return the exact 38 controls covered by read-only structured system exports."""
    all_controls = set(control_profiles())
    return frozenset(all_controls - set(LIVE_CONTAINER_PROBE_CONTROLS))


def get_control_collection_tier(control_id: str) -> str:
    """Return authoritative collection tier for a 56-control catalog entry."""
    if control_id in LIVE_CONTAINER_PROBE_CONTROLS:
        return LIVE_CONTAINER_PROBE_TIER
    if control_id in structured_export_controls():
        return STRUCTURED_EXPORT_TIER
    raise ValueError(f"Control '{control_id}' không thuộc danh mục 56 control.")


def coverage_manifest() -> dict[str, Any]:
    """Return transparent breakdown separating live container probes from export collectors."""
    export_controls = sorted(
        structured_export_controls(),
        key=lambda cid: tuple(int(part) for part in cid.split(".")[1:]),
    )
    live_controls = sorted(
        LIVE_CONTAINER_PROBE_CONTROLS,
        key=lambda cid: tuple(int(part) for part in cid.split(".")[1:]),
    )
    a6 = [c for c in export_controls if c.startswith("A.6.")]
    a7 = [c for c in export_controls if c.startswith("A.7.")]
    a8_export = [c for c in export_controls if c.startswith("A.8.")]
    return {
        "access_mode": ACCESS_MODE,
        "live_container_probe_tier": LIVE_CONTAINER_PROBE_TIER,
        "structured_export_tier": STRUCTURED_EXPORT_TIER,
        "counts": {
            "live_container_probe": len(live_controls),
            "structured_export_collector": len(export_controls),
            "a6_structured_export": len(a6),
            "a7_structured_export": len(a7),
            "a8_structured_export": len(a8_export),
            "total_56": len(live_controls) + len(export_controls),
        },
        "live_container_probe_controls": live_controls,
        "structured_export_controls": {
            "A.6": a6,
            "A.7": a7,
            "A.8": a8_export,
        },
        "boundary_note": (
            "Collector chỉ đọc dữ liệu xuất cấu trúc từ hệ thống vận hành "
            "(HR/LMS/Physical/Git/SAST/CI-CD/SLA), "
            "tách bạch hoàn toàn với 18 probe đo trực tiếp trên container lab."
        ),
    }


def _safe_resolve(export_path: Path, allowed_root: Path | None) -> Path:
    resolved = export_path.resolve()
    if allowed_root is not None:
        root_resolved = allowed_root.resolve()
        if not resolved.is_relative_to(root_resolved):
            raise ValueError("Đường dẫn tệp xuất vượt ra ngoài thư mục chỉ-đọc cho phép.")
    if not resolved.is_file():
        raise ValueError(f"Không tìm thấy tệp dữ liệu xuất: {export_path}")
    if resolved.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Định dạng '{resolved.suffix.lower()}' không nằm trong danh sách đọc an toàn."
        )
    return resolved


def collect_structured_export(
    control_id: str,
    export_path: str | Path,
    *,
    assessment_id: str,
    allowed_root: str | Path | None = None,
    origin: str | None = None,
    allow_export_supplement: bool = False,
) -> dict[str, Any]:
    """Read one structured export artifact in READ_ONLY mode with SHA-256 and UTC stamp."""
    tier = get_control_collection_tier(control_id)
    if tier == LIVE_CONTAINER_PROBE_TIER and not allow_export_supplement:
        raise ValueError(
            f"Control {control_id} thuộc nhóm {LIVE_CONTAINER_PROBE_TIER}; "
            "bật allow_export_supplement=True nếu muốn nạp thêm dữ liệu xuất bổ sung tách biệt."
        )

    root_path = Path(allowed_root) if allowed_root is not None else None
    path = _safe_resolve(Path(export_path), root_path)
    raw = path.read_bytes()
    if not raw or len(raw) > MAX_EXPORT_BYTES:
        raise ValueError("Tệp xuất rỗng hoặc vượt giới hạn 15MB.")

    digest = hashlib.sha256(raw).hexdigest()
    collected_at = datetime.now(UTC).isoformat()
    locations = read_locations(path.name, raw)

    ext = path.suffix.lower()
    if ext in {".json", ".csv", ".tsv", ".txt", ".log"}:
        content_text = raw.decode("utf-8-sig")
    else:
        from evidence_collectors.document_parser import extract_document_text

        content_text = extract_document_text(path.name, raw)

    wrapper_payload = {
        "source_kind": "READ_ONLY_SYSTEM_EXPORT",
        "access_mode": ACCESS_MODE,
        "collection_tier": STRUCTURED_EXPORT_TIER,
        "live_container_probe": False,
        "supplement_for_live_probe": tier == LIVE_CONTAINER_PROBE_TIER,
        "control_id": control_id,
        "assessment_id": str(assessment_id),
        "file": path.name,
        "origin": origin or f"read-only-export://{control_id}/{path.name}",
        "collected_at": collected_at,
        "original_sha256": digest,
        "provenance_verified": False,
        "source_locations": locations,
        "content": content_text,
    }
    serialized = json.dumps(wrapper_payload, ensure_ascii=False, sort_keys=True)
    evidence_id = "ROEXP-" + hashlib.sha256(
        f"{assessment_id}:{control_id}:{digest}:{path.name}".encode()
    ).hexdigest()[:24]

    source_item = {
        "evidence_id": evidence_id,
        "control_id": control_id,
        "source": f"read-only-export://{control_id}/{path.name}",
        "sha256_hash": digest,
        "collected_at": collected_at,
        "access_mode": ACCESS_MODE,
        "collection_tier": STRUCTURED_EXPORT_TIER,
        "live_container_probe": False,
        "supplement_for_live_probe": tier == LIVE_CONTAINER_PROBE_TIER,
        "provenance_verified": False,
        "source_locations": locations,
        "content": serialized,
    }
    adapted = adapt_source_to_record_packet(
        source_item,
        control_id=control_id,
        assessment_id=str(assessment_id),
    )
    if adapted is not None:
        source_item["adapted_packet"] = adapted
        source_item["adapter_kind"] = adapted.get("adapter_kind", "control-record-evidence-v1")
    return source_item


def collect_directory_exports(
    export_root: str | Path,
    *,
    assessment_id: str,
    control_ids: list[str] | None = None,
    allow_export_supplement: bool = False,
) -> dict[str, Any]:
    """Scan `<export_root>/<control_id>/*` read-only and collect structured export evidence."""
    root = Path(export_root).resolve()
    if not root.is_dir():
        raise ValueError(f"Thư mục nguồn xuất không tồn tại: {export_root}")

    requested = set(control_ids) if control_ids is not None else None
    items: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []

    for child in sorted(root.iterdir()):
        if not child.is_dir():
            continue
        cid = child.name.strip()
        if requested is not None and cid not in requested:
            continue
        if cid not in control_profiles():
            continue
        for file_path in sorted(child.iterdir()):
            if not file_path.is_file() or file_path.name.startswith((".", "_")):
                continue
            if file_path.suffix.lower() not in ALLOWED_EXTENSIONS:
                continue
            try:
                items.append(
                    collect_structured_export(
                        cid,
                        file_path,
                        assessment_id=assessment_id,
                        allowed_root=root,
                        allow_export_supplement=allow_export_supplement,
                    )
                )
            except ValueError as exc:
                errors.append({"control_id": cid, "file": file_path.name, "error": str(exc)})

    return {
        "assessment_id": str(assessment_id),
        "access_mode": ACCESS_MODE,
        "collection_tier": STRUCTURED_EXPORT_TIER,
        "live_container_probe": False,
        "collected_at": datetime.now(UTC).isoformat(),
        "collected_count": len(items),
        "items": items,
        "errors": errors,
    }
