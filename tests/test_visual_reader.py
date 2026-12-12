import json
from io import BytesIO

import pytest
from PIL import Image

from evidence_collectors import source_intake, visual_reader
from evidence_collectors.source_quality import evidence_quality


def png():
    stream = BytesIO()
    Image.new("RGB", (800, 400), "white").save(stream, format="PNG")
    return stream.getvalue()


def words(confidence=92):
    return [
        {"value": value, "confidence": confidence, "box": [10, 10, 20, 12], "line": [1, 1, 1]}
        for value in "Synthetic training record HR017 collected for authorized lab review".split()
    ]


def intake(monkeypatch, confirmed=None, confidence=92):
    monkeypatch.setattr(visual_reader, "recognize", lambda image: words(confidence))
    control = source_intake.controls()[0]
    return source_intake.prepare(
        "7f7c009b-bdcd-5b33-934e-15251ad2c976",
        control["control_id"],
        "scan.png",
        png(),
        control["expected_evidence_types"][0],
        "Synthetic OCR test source",
        reading_confirmation=confirmed,
    )


def test_pending_ocr_is_stored_with_locations_but_not_usable(monkeypatch):
    item = intake(monkeypatch)
    payload = json.loads(item["extracted_text"])
    assert payload["source_locations"]["entries"][0]["location"]["page"] == 1
    assert payload["extraction"]["pages"][0]["confidence"] == 92
    assert not evidence_quality(item["extracted_text"])["usable"]


def test_confirmation_preserves_actor_hash_and_does_not_authenticate(monkeypatch):
    item = intake(monkeypatch, "lab-reader")
    payload = json.loads(item["extracted_text"])
    assert payload["extraction"]["confirmed_by"] == "lab-reader"
    assert payload["extraction"]["confirmed_original_sha256"] == item["sha256_hash"]
    assert evidence_quality(item["extracted_text"])["usable"]
    assert payload["provenance_verified"] is False


def test_unclear_page_cannot_be_cleared_by_confirmation(monkeypatch):
    item = intake(monkeypatch, "lab-reader", confidence=35)
    payload = json.loads(item["extracted_text"])
    assert payload["extraction"]["unclear_pages"] == [1]
    assert not payload["extraction"]["reading_confirmed"]
    assert not evidence_quality(item["extracted_text"])["usable"]


def test_blank_image_is_never_invented_as_readable(monkeypatch):
    monkeypatch.setattr(visual_reader, "recognize", lambda image: [])
    result = visual_reader.read_visual("blank.png", png())
    assert result["text"] == ""
    assert result["extraction"]["unclear_pages"] == [1]


def test_rotation_keeps_coordinates_in_rotated_space(monkeypatch):
    monkeypatch.setattr(
        visual_reader, "recognize", lambda image: words() if image.height > image.width else []
    )
    result = visual_reader.read_visual("rotated.png", png())
    assert result["extraction"]["pages"][0]["rotation_ccw"] == 90
    assert result["entries"][0]["location"]["rotation_ccw"] == 90


def test_text_pdf_avoids_ocr_and_does_not_claim_completeness(monkeypatch):
    from reportlab.pdfgen.canvas import Canvas

    stream = BytesIO()
    canvas = Canvas(stream)
    canvas.drawString(20, 700, "Synthetic readable text page for a source intake test")
    canvas.save()
    monkeypatch.setattr(visual_reader, "recognize", lambda image: pytest.fail("No OCR needed"))
    result = visual_reader.read_visual("source.pdf", stream.getvalue())
    assert result["extraction"]["ocr_pages"] == 0
    assert result["extraction"]["completeness_verified"] is False


def test_corrupt_pdf_is_not_silently_skipped():
    with pytest.raises(ValueError, match="hỏng"):
        visual_reader.read_visual("broken.pdf", b"%PDF-broken")


def test_docker_unavailable_has_explicit_local_setup_error(monkeypatch):
    monkeypatch.setattr(
        visual_reader.subprocess, "run", lambda *a, **kw: (_ for _ in ()).throw(OSError())
    )
    with pytest.raises(ValueError, match="Docker"):
        visual_reader.recognize(Image.new("RGB", (100, 100)))


def test_verify_does_not_accept_an_unconfirmed_ocr_pass(monkeypatch):
    from agent_core.graph_builder import node_verify

    item = intake(monkeypatch)
    state = {
        "control_id": "A.6.1",
        "collected_evidences": [
            {"evidence_id": item["evidence_id"], "content": item["extracted_text"]}
        ],
        "compliance_status": "Compliant",
        "proposed_evidence_ids": [item["evidence_id"]],
        "audit_trail": [],
        "source_mode": "user_evidence_only",
    }
    result = node_verify(state)
    assert result["compliance_status"] == "Insufficient Evidence"
    assert any(t.startswith("VERIFY OCR READING REVIEW REQUIRED") for t in result["audit_trail"])
