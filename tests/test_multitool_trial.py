import json
from hashlib import sha256

from agent_core.react_collection import source_tool
from scripts.multitool_trial import freeze


def test_new_cases_freeze_twenty_distinct_scoped_inputs_and_reference(tmp_path):
    folder = tmp_path / "trial"
    manifest = freeze(folder, 71627)
    raw = (folder / "locked.json").read_bytes()
    assert sha256(raw).hexdigest() == (folder / "locked.sha256").read_text()
    assert len(manifest["cases"]) == 20
    assert len({c["assessment_id"] for c in manifest["cases"]}) == 20
    assert manifest["max_reads"] == 3 and manifest["deadline_seconds"] == 35
    for case in manifest["cases"]:
        assert len({source_tool(s) for s in case["sources"]}) == 3
        for source in case["sources"]:
            payload = json.loads(source["content"])
            assert "expected" not in payload and "ground_truth" not in payload
        assert case["expected"] not in json.dumps(case["sources"], ensure_ascii=False)
