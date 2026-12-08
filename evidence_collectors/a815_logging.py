"""Validate the source seal and receiver receipt of one lab application event."""

import hashlib
import json
import re
from datetime import datetime
from uuid import UUID


def read_event(log: str, asset_id: str, observed: datetime) -> tuple[bytes, dict]:
    line = log.partition("\n")[0] + "\n"
    event = json.loads(line)
    if (not log.startswith(line) or not isinstance(event, dict) or
            event.get("schema") != "a815-application-event-v1" or event.get("event") != "application_start" or
            event.get("source_asset_id") != asset_id or not isinstance(event.get("message"), str) or
            not event["message"].strip()):
        raise ValueError("Invalid source event")
    if str(UUID(str(event.get("event_id")))) != event.get("event_id"):
        raise ValueError("Invalid event ID")
    emitted = datetime.fromisoformat(event["emitted_at"])
    if emitted.tzinfo is None or emitted > observed:
        raise ValueError("Event time is outside the source observation")
    return line.encode("utf-8"), event


def integrity_matches(log: str, checksum: str, seal_json: str, asset_id: str, observed: datetime,
                      permissions: int) -> bool:
    _, event = read_event(log, asset_id, observed)
    seal = json.loads(seal_json)
    expected = checksum.strip()
    if (not isinstance(seal, dict) or seal.get("schema") != "a815-log-seal-v1" or
            seal.get("artifact") != "application.log" or seal.get("encoding") != "UTF-8/LF" or
            seal.get("source_asset_id") != asset_id or seal.get("event_id") != event["event_id"] or
            type(seal.get("byte_length")) is not int or seal["byte_length"] <= 0 or
            not re.fullmatch(r"[a-f0-9]{64}", expected) or expected != seal.get("sha256")):
        raise ValueError("Invalid application log seal")
    sealed_at = datetime.fromisoformat(seal["sealed_at"])
    if sealed_at.tzinfo is None or not datetime.fromisoformat(event["emitted_at"]) <= sealed_at <= observed:
        raise ValueError("Seal time is outside the source observation")
    current = log.encode("utf-8")
    return len(current) == seal["byte_length"] and hashlib.sha256(current).hexdigest() == expected and permissions & 0o022 == 0


def match_delivery(log: str, source_asset: str, capture_at: datetime,
                   receipt: dict | None, receiver_asset: str) -> dict:
    line, event = read_event(log, source_asset, capture_at)
    result = {"event_id": event["event_id"], "source_asset_id": source_asset, "receiver_asset_id": receiver_asset}
    if receipt is None:
        return {**result, "status": "insufficient_evidence", "reason": "receiver_receipt_missing"}
    if (not isinstance(receipt, dict) or receipt.get("schema") != "a815-receiver-receipt-v1" or
            receipt.get("receiver_asset_id") != receiver_asset or receiver_asset == source_asset or
            receipt.get("peer_address") != "127.0.0.1"):
        return {**result, "status": "insufficient_evidence", "reason": "invalid_receiver_identity_or_schema"}
    try:
        received_at = datetime.fromisoformat(receipt["received_at"])
        if received_at.tzinfo is None or not datetime.fromisoformat(event["emitted_at"]) <= received_at <= capture_at:
            raise ValueError("Invalid receiver time")
    except (ValueError, TypeError, KeyError):
        return {**result, "status": "insufficient_evidence", "reason": "invalid_receiver_time"}
    if receipt.get("event") != event or receipt.get("payload_sha256") != hashlib.sha256(line).hexdigest():
        return {**result, "status": "mismatch", "reason": "event_content_or_hash_mismatch"}
    return {**result, "status": "matched", "received_at": receipt["received_at"]}


def delivery_fact(delivery: dict) -> bool | None:
    """Convert the verified destination observation to a separate rubric fact."""
    return {"matched": True, "mismatch": False, "insufficient_evidence": None}[delivery["status"]]
