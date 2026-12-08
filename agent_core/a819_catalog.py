"""Deterministic A.8.19 comparison at the time of the scoped inventory."""

import json
from datetime import datetime


CRITERION = "installed_software_approved"
TRACE = "A819 CATALOG VERIFY "
INSUFFICIENT = "Insufficient Evidence"
VERDICTS = {True: "Compliant", False: "Non-Compliant", None: INSUFFICIENT}


def timestamp(value):
    moment = datetime.fromisoformat(value) if isinstance(value, str) else None
    if moment is None or moment.utcoffset() is None:
        raise ValueError("Timestamp must include an offset")
    return moment


def package_check(catalog, measurement):
    asset, package = measurement.get("asset_id"), measurement.get("package")
    if not asset or not package or (catalog.get("asset_id"), catalog.get("package")) != (asset, package):
        return None, "Danh mục sai tài sản hoặc sai phạm vi gói."
    try:
        observed = timestamp(measurement.get("finished_at"))
        effective = timestamp(catalog.get("effective_at"))
        expires = timestamp(catalog.get("expires_at"))
    except ValueError:
        return None, "Thiếu thời điểm đo hoặc thời hạn danh mục có múi giờ hợp lệ."
    if not effective <= observed < expires:
        return None, "Danh mục hết hiệu lực hoặc chưa có hiệu lực tại lúc đo."
    version = catalog.get("approved_version")
    raw = measurement.get("raw")
    fields = raw.strip().split("\t") if isinstance(raw, str) else []
    if len(fields) != 3 or fields[:2] != [package, "installed"] or not fields[2] or not version:
        return None, "Thiếu phiên bản trong danh mục hoặc kết quả kiểm kê gói hợp lệ."
    if fields[2] == version:
        return True, "Tên và phiên bản gói đã cài khớp danh mục còn hiệu lực tại lúc đo."
    return False, "Phiên bản gói đã cài nằm ngoài danh mục còn hiệu lực tại lúc đo."


def structured_sources(sources):
    inventories, catalogs = [], []
    for source in sources:
        try:
            payload = json.loads(source["content"])
            if isinstance(payload, dict) and payload.get("source_kind") == "USER_PROVIDED_WEB_SOURCE":
                payload = json.loads(payload["content"])
        except (KeyError, TypeError, ValueError):
            continue
        if not isinstance(payload, dict):
            continue
        evidence_id = source["evidence_id"]
        inventory = payload.get("inventory")
        catalog = payload.get("catalog")
        if isinstance(inventory, dict):
            inventories.append((evidence_id, inventory))
        elif {"asset_id", "package", "raw", "finished_at"} <= payload.keys():
            inventories.append((evidence_id, payload))
        if isinstance(catalog, dict):
            catalogs.append((evidence_id, catalog))
        elif {"asset_id", "package", "approved_version", "effective_at", "expires_at"} <= payload.keys():
            catalogs.append((evidence_id, payload))
    return inventories, catalogs


def verify_package(sources, proposal_status, *, invalid_citations):
    inventories, catalogs = structured_sources(sources)
    if not inventories and not catalogs:
        return None
    row = {"criterion_id": CRITERION, "proposal_status": proposal_status, "conclusion": INSUFFICIENT,
           "evidence_ids": [], "catalogs": []}
    if invalid_citations:
        return {**row, "rationale": "Đề xuất chứa mã nguồn ngoài lượt. Cần rà lại viện dẫn."}
    if len(inventories) != 1:
        return {**row, "rationale": "Cần đúng một bản kiểm kê có tài sản, gói và thời điểm đo.",
                "evidence_ids": [evidence_id for evidence_id, _ in inventories]}
    inventory_id, inventory = inventories[0]
    row.update({key: inventory.get(key) for key in ("asset_id", "package", "finished_at", "raw")})
    row["evidence_ids"].append(inventory_id)
    valid = []
    for catalog_id, entry in catalogs:
        approved, reason = package_check(entry, inventory)
        row["catalogs"].append({"evidence_id": catalog_id, "asset_id": entry.get("asset_id"),
                                "package": entry.get("package"), "effective_at": entry.get("effective_at"),
                                "expires_at": entry.get("expires_at"), "approved_version": entry.get("approved_version"),
                                "eligible": approved is not None, "reason": reason})
        if approved is not None:
            valid.append((approved, reason, catalog_id))
    outcomes = {approved for approved, _, _ in valid}
    if not outcomes:
        row["rationale"] = "Chưa có danh mục áp dụng đúng tài sản và gói tại lúc đo."
        if len(catalogs) == 1:
            row["rationale"] = row["catalogs"][0]["reason"]
        row["evidence_ids"].extend(catalog_id for catalog_id, _ in catalogs)
    elif len(outcomes) > 1:
        row["rationale"] = "Các danh mục áp dụng tại lúc đo cho kết quả mâu thuẫn."
        row["evidence_ids"].extend(catalog_id for _, _, catalog_id in valid)
    else:
        row.update(conclusion=VERDICTS[valid[0][0]], rationale=valid[0][1])
        row["evidence_ids"].extend(catalog_id for _, _, catalog_id in valid)
    return row


def saved_report(audit_trail):
    for event in reversed(audit_trail or ()):
        if isinstance(event, str) and event.startswith(TRACE):
            return json.loads(event[len(TRACE):])
    return None
