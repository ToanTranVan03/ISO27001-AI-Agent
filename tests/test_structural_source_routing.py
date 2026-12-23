import json
from collections import Counter

from agent_core.react_collection import source_tool
from agent_core.source_routing import observed_summary
from scripts.training_awareness_fixtures import create
from scripts.training_source_fixtures import AID
from tests.test_training_awareness import load


def test_one_evidence_type_can_offer_three_disjoint_readers(tmp_path):
    folder = tmp_path / "inputs"
    create("A.6.3", AID, folder)
    sources = load(folder)
    for source in sources:
        source["evidence_type"] = "EVID_TRAINING"
    counts = Counter(source_tool(source) for source in sources)
    assert counts == {"read_inventory": 1, "read_probe_receipts": 2, "read_configuration": 3}
    assert sum(counts.values()) == len(sources)
    # Renaming cannot affect selection, and summaries contain no employee answers.
    for source in sources:
        before = source_tool(source)
        wrapper = json.loads(source["content"])
        wrapper["file"] = "arbitrary-name"
        source["content"] = json.dumps(wrapper)
        assert source_tool(source) == before
        summary = json.dumps(observed_summary(source), ensure_ascii=False)
        assert "Tôi xác minh" not in summary and "ABC1000" not in summary


def test_unknown_and_malformed_formats_keep_legacy_type_route():
    assert source_tool({"content": "invalid", "evidence_type": "EVID_LOG"}) == "read_probe_receipts"
    assert source_tool({"content": "[]", "evidence_type": "EVID_ASSET"}) == "read_inventory"
    assert source_tool({"content": "{}", "evidence_type": "EVID_UNKNOWN"}) == "read_configuration"
