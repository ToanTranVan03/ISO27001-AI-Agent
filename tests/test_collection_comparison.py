import json

from agent_core import react_collection
from scripts.compare_collection_strategies import run, summarize


def test_reference_locked_before_model_and_not_in_prompt(tmp_path, monkeypatch):
    output = tmp_path / "trial"

    class Client:
        def __init__(self, **kwargs):
            pass

        def chat(self, **kwargs):
            assert (output / "locked-cases.sha256").is_file()
            payload = json.loads(kwargs["messages"][1]["content"])
            assert "expected" not in payload and "case_id" not in payload
            return {"message": {"content": '{"tool":"finish","reason":"test only"}'}}

    monkeypatch.setattr(react_collection.ollama, "Client", Client)
    run(output, repeats=1)
    rows = json.loads((output / "results.json").read_text(encoding="utf8"))
    assert len(rows) == 30
    # Fixed fixtures must not expire as the calendar advances.
    for row in rows:
        if row["method"] == "linear":
            assert row["actual"] == row["expected"]
            assert row["unread_ids"] == []
        assert row["verifications"][-1]["after"] == row["actual"]
        assert set(row["read_ids"]).isdisjoint(row["unread_ids"])
    assert json.loads((output / "summary.json").read_text(encoding="utf8"))["record_clock"]
    assert all(r["model_calls"] == 0 for r in rows if r["method"] == "linear")
    assert len(json.loads((output / "locked-cases.json").read_text(encoding="utf8"))) == 15
    assert summarize(output)["summary"]["linear"]["total"] == 15
