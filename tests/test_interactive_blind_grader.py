"""Adapted from Khoa 3b40564; all labels and packets here are isolated test data."""

import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

import prepare_a88_criterion_handoff as a88
import receive_ac06
from prepare_ac06_handoff import export_packet
from scripts import interactive_blind_grader as grader


@pytest.fixture
def ac06(tmp_path, monkeypatch):
    packet = tmp_path / "test-ac06.zip"
    sha = export_packet(Path("frontend-react/tests/ac06-answers.json"), packet)
    monkeypatch.setattr(receive_ac06, "LOCKED_SHA", sha)
    return packet, tmp_path / "test.csv", sha


@pytest.fixture
def a88_packet(tmp_path, monkeypatch):
    run, anchors = a88.read_run(Path("docs/a8-results/a88-criterion-edge-1201.json"))
    manifest = a88.metadata(run, anchors)
    manifest["packet_sha256"] = a88.digest(manifest)
    sources = {
        name: {"scope": "isolated test data", "items": list(range(8))}
        for name in manifest["sources"]
    }
    packet = tmp_path / "test-a88.zip"
    rubric = "Rubric dữ liệu thử, không là phiếu chuyên gia".encode()
    monkeypatch.setattr(a88, "RUBRIC_SHA256", a88.sha256(rubric))
    manifest["rubric_sha256"] = a88.RUBRIC_SHA256
    manifest["form_sha256"] = a88.sha256(a88.blank_form(manifest))
    monkeypatch.setattr(grader, "A88_PACKET_ID", manifest["packet_sha256"])
    with ZipFile(packet, "x", ZIP_DEFLATED) as archive:
        archive.writestr(a88.FORM, a88.blank_form(manifest))
        archive.writestr(a88.RUBRIC, rubric)
        archive.writestr(a88.GUIDE, a88.INSTRUCTIONS)
        archive.writestr(a88.MANIFEST, json.dumps(manifest))
        for name, content in sources.items():
            archive.writestr(name, json.dumps(content))
    monkeypatch.setattr(
        grader, "A88_ZIP_SHA", grader.hashlib.sha256(packet.read_bytes()).hexdigest()
    )
    # Source identity/schema is covered by existing verify_source tests and local locked ZIP.
    monkeypatch.setattr(a88, "verify_source", lambda name, raw, locked: json.loads(raw))
    return packet, tmp_path / "a88.csv", run, manifest, sources


def invoke(kind, packet, output, values, **kwargs):
    inputs = iter(values)
    return grader.grade(
        kind,
        packet,
        output,
        reviewer="Người chấm dữ liệu thử",
        input_fn=lambda _: next(inputs),
        print_fn=lambda _: None,
        clock_fn=lambda: datetime(2026, 12, 18, 9, tzinfo=grader.VN_TZ),
        **kwargs,
    )


def entries(n):
    return [value for _ in range(n) for value in ("", "1", "*", "Lý do dữ liệu thử")]


def test_ac06_interactive_grader_outputs_valid_csv_and_resumes_draft(ac06, tmp_path):
    packet, output, sha = ac06
    # Invalid label and invented quote are rejected before saving.
    invoke(
        "ac06",
        packet,
        output,
        ["no", "", "bad", "1", "", "invented", "*", "Lý do dữ liệu thử", *entries(26), "chốt"],
    )
    result = receive_ac06.validate(packet, output, expected_sha=sha, test_data=True)
    assert result["structurally_valid"] == 27 and not result["issues"]
    store = tmp_path / "test-ledger"
    first = receive_ac06.receive(packet, output, store, expected_sha=sha, test_data=True)
    second = receive_ac06.receive(packet, output, store, expected_sha=sha, test_data=True)
    assert first["inserted"] == 27 and second["inserted"] == 0
    assert all(r["started_at"].endswith("+07:00") for r in result["rows"])
    system = tmp_path / "test-system.json"
    _, cases, rubric, _ = receive_ac06.load_packet(packet, sha)
    system.write_text(
        json.dumps(
            {
                receive_ac06.digest(c["answer"].encode()): {
                    "question_sha256": receive_ac06.digest(c["question"].encode()),
                    "checks": {criterion: True for criterion in rubric["criteria"]},
                }
                for c in cases
            }
        ),
        encoding="utf-8",
    )
    compared = receive_ac06.comparison(
        packet,
        system,
        store / "labels.json",
        tmp_path / "comparison.json",
        expected_sha=sha,
        test_data=True,
    )
    assert compared["valid_expert_labels"] == 0 and compared["comparable"] == 27
    assert (tmp_path / "comparison.html").exists()


def test_a88_interactive_grader_validates_citations_and_outputs_valid_csv(a88_packet):
    packet, output, run, manifest, sources = a88_packet
    source = next(iter(sources))
    values = ["no"]
    for label in ("3", "2"):
        values += ["", label, "wrong.json:$.missing", f"{source}:$.scope", "Lý do dữ liệu thử"]
    invoke("a88", packet, output, [*values, "chốt"])
    accepted, issues = a88.validate_return(output, manifest, sources)
    comparison = a88.comparison(run, accepted)
    assert not issues and len(accepted) == 2
    assert comparison["matched"] == 1 and comparison["match_rate"] == 0.5
    assert {"reviewer_citations", "agent_sources"} <= set(comparison["rows"][0])
    received = a88.checked_return(run, manifest, sources, output, test_data=True)
    assert received["expert_labels"] == 0 and received["test_labels"] == 2
    assert received["comparison"]["match_rate"] == 0.5


def test_draft_resume_skips_already_graded_a88_criterion(a88_packet):
    packet, output, _, manifest, sources = a88_packet
    source = next(iter(sources))
    invoke("a88", packet, output, ["no", "", "3", f"{source}:$.scope", "Lý do dữ liệu thử", "lưu"])
    draft = json.loads(grader._draft_path(output).read_text(encoding="utf-8"))
    assert len(draft["rows"]) == 1
    invoke("a88", packet, output, ["", "3", f"{source}:$.scope", "Lý do dữ liệu thử", "chốt"])
    assert len(a88.validate_return(output, manifest, sources)[0]) == 2


def test_interrupt_mid_question_then_resume_and_edit(ac06):
    packet, output, sha = ac06
    with pytest.raises(StopIteration):
        invoke("ac06", packet, output, ["no", *entries(1), ""])
    draft = json.loads(grader._draft_path(output).read_text(encoding="utf-8"))
    key = next(iter(draft["rows"]))
    assert len(draft["rows"]) == 1
    invoke(
        "ac06",
        packet,
        output,
        [f"xem {key}", f"sửa {key}", "2", "*", "Đổi nhãn trong dữ liệu thử", *entries(26), "chốt"],
    )
    result = receive_ac06.validate(packet, output, expected_sha=sha, test_data=True)
    assert result["structurally_valid"] == 27 and result["rows"][0]["label"] == "absent"


@pytest.mark.parametrize("mutation", ["reviewer", "binding", "row", "time", "citation", "extra"])
def test_rejects_tampered_draft(ac06, mutation):
    packet, output, _ = ac06
    invoke("ac06", packet, output, ["no", *entries(1), "lưu"])
    path = grader._draft_path(output)
    draft = json.loads(path.read_text(encoding="utf-8"))
    row = next(iter(draft["rows"].values()))
    if mutation == "reviewer":
        draft["binding"]["reviewer"] = "Other person"
    elif mutation == "binding":
        draft["binding"]["rubric_version"] = "wrong"
    elif mutation == "row":
        row["label"] = "wrong"
    elif mutation == "time":
        row["submitted_at"] = "2099-01-01T00:00:00+07:00"
    elif mutation == "citation":
        row["citation"] = "C01.answer: fabricated"
    else:
        draft["rows"]["wrong"] = row
    path.write_text(json.dumps(draft), encoding="utf-8")
    before = path.read_bytes()
    with pytest.raises(ValueError):
        invoke("ac06", packet, output, [])
    assert path.read_bytes() == before and not output.exists()


@pytest.mark.parametrize("payload", ["broken", "[]", '{"rows":{}}'])
def test_corrupt_draft_is_not_silently_replaced(ac06, payload):
    packet, output, _ = ac06
    path = grader._draft_path(output)
    path.write_text(payload, encoding="utf-8")
    with pytest.raises(ValueError):
        invoke("ac06", packet, output, [])
    assert path.read_text(encoding="utf-8") == payload


def test_output_and_concurrent_session_are_protected(ac06):
    packet, output, _ = ac06
    output.write_bytes(b"original")
    with pytest.raises(ValueError, match="CSV"):
        invoke("ac06", packet, output, [])
    assert output.read_bytes() == b"original"
    output.unlink()
    lock = output.with_name(output.name + ".lock")
    lock.write_text("existing")
    guard = grader._acquire_session(lock)
    try:
        with pytest.raises(ValueError, match="phiên khác"):
            invoke("ac06", packet, output, [])
    finally:
        guard.close()
    assert lock.read_text() == "existing"


def test_atomic_publish_never_overwrites(tmp_path):
    output = tmp_path / "original.csv"
    output.write_bytes(b"original")
    with pytest.raises(FileExistsError):
        grader._publish_csv(output, ("a",), [{"a": "b"}])
    assert output.read_bytes() == b"original"
    assert list(tmp_path.iterdir()) == [output]


@pytest.mark.parametrize("kind", ["ac06", "a88"])
def test_rejects_wrong_zip_hash(tmp_path, kind):
    packet = tmp_path / "wrong.zip"
    packet.write_bytes(b"not the locked packet")
    with pytest.raises(ValueError, match="SHA-256"):
        grader.load_locked_packet(kind, packet)


@pytest.mark.parametrize("mutation", ["manifest", "missing", "version"])
def test_manifest_and_version_validation(ac06, monkeypatch, mutation):
    packet, _, _ = ac06
    with ZipFile(packet) as archive:
        members = {n: archive.read(n) for n in archive.namelist()}
    if mutation == "missing":
        del members["cases.json"]
    elif mutation == "manifest":
        members["cases.json"] = b"[]"
    else:
        rubric = json.loads(members["rubric.json"])
        rubric["version"] = "wrong"
        members["rubric.json"] = json.dumps(rubric).encode()
        manifest = json.loads(members["manifest.json"])
        manifest["rubric_version"] = "wrong"
        manifest["sha256"]["rubric.json"] = grader.hashlib.sha256(
            members["rubric.json"]
        ).hexdigest()
        members["manifest.json"] = json.dumps(manifest).encode()
    packet.unlink()
    with ZipFile(packet, "x") as archive:
        for name, content in members.items():
            archive.writestr(name, content)
    # A test-only digest substitution reaches the inner validator; no CLI override exists.
    monkeypatch.setattr(
        receive_ac06, "LOCKED_SHA", grader.hashlib.sha256(packet.read_bytes()).hexdigest()
    )
    with pytest.raises((ValueError, KeyError)):
        grader.load_locked_packet("ac06", packet)


def test_missing_rows_cannot_finalize(ac06):
    packet, output, _ = ac06
    invoke("ac06", packet, output, ["no", "chốt", "lưu"])
    assert not output.exists()


def test_all_json_items_available_and_bad_citations_rejected():
    assert (".items[7]", "7") in grader.enumerate_json_paths({"items": list(range(8))})
    with pytest.raises(ValueError):
        grader.verify_a88_citations("", {})
    with pytest.raises(ValueError):
        grader.verify_a88_citations("source.json:$.missing", {"source.json": {}})


def test_failed_draft_replace_keeps_previous_saved_item(tmp_path, monkeypatch):
    path = tmp_path / "test-draft.json"
    grader._save_draft(path, {"rows": {"first": "saved"}})
    before = path.read_bytes()

    def fail(*_):
        raise OSError("simulated interruption before atomic replace")

    monkeypatch.setattr(grader.os, "replace", fail)
    with pytest.raises(OSError):
        grader._save_draft(path, {"rows": {"second": "not committed"}})
    assert path.read_bytes() == before


@pytest.mark.parametrize("mutation", ["manifest", "missing", "version"])
def test_a88_inner_integrity(a88_packet, monkeypatch, mutation):
    packet, _, _, _, _ = a88_packet
    with ZipFile(packet) as archive:
        members = {n: archive.read(n) for n in archive.namelist()}
    if mutation == "missing":
        del members[a88.GUIDE]
    else:
        manifest = json.loads(members[a88.MANIFEST])
        manifest["run_id" if mutation == "manifest" else "rubric_version"] = "wrong"
        members[a88.MANIFEST] = json.dumps(manifest).encode()
    packet.unlink()
    with ZipFile(packet, "x") as archive:
        for name, content in members.items():
            archive.writestr(name, content)
    monkeypatch.setattr(
        grader, "A88_ZIP_SHA", grader.hashlib.sha256(packet.read_bytes()).hexdigest()
    )
    with pytest.raises((ValueError, KeyError)):
        grader.load_locked_packet("a88", packet)


def test_abrupt_process_exit_releases_session_lock(tmp_path):
    path = tmp_path / "crash.lock"
    code = (
        "import sys; from pathlib import Path; "
        "from scripts.interactive_blind_grader import _acquire_session; "
        "guard=_acquire_session(Path(sys.argv[1])); print('locked',flush=True); "
        "sys.stdin.read()"
    )
    process = subprocess.Popen(
        [getattr(sys, "_base_executable", sys.executable), "-B", "-u", "-c", code, str(path)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        env=os.environ | {"PYTHONPATH": os.pathsep.join(sys.path)},
    )
    try:
        assert process.stdout.readline().strip() == "locked"
        process.kill()
        process.wait(timeout=10)
        guard = grader._acquire_session(path)
        guard.close()
    finally:
        if process.poll() is None:
            process.kill()
        process.communicate(timeout=10)
