import hashlib
import json

import pytest

from agent_core.technical_sources import evaluate
from scripts.development_export_fixtures import generate
from scripts.training_source_fixtures import AID
from tests.test_technical_sources import load


@pytest.mark.parametrize("control", ["A.8.25", "A.8.28", "A.8.32"])
def test_derived_exports_only_cite_paths_in_original_json(tmp_path, control):
    folder = tmp_path / "sources"
    generate(control, AID, folder, "bad")
    sources = load(folder, control)
    originals = {}
    for source in sources:
        wrapper = json.loads(source["content"])
        if wrapper["file"].endswith(".json"):
            originals[source["evidence_id"]] = json.loads(wrapper["content"])
    report = evaluate(control, sources, AID)
    assert report["conclusion"] == "Partially Compliant"
    count = 0
    for subject in report["subjects"]:
        for criterion in subject["criterion_results"]:
            for field in criterion["source_fields"]:
                if field["evidence_id"] not in originals or "json_pointer" not in field:
                    continue
                value = originals[field["evidence_id"]]
                for part in field["json_pointer"].split("/")[1:]:
                    part = part.replace("~1", "/").replace("~0", "~")
                    value = value[int(part)] if isinstance(value, list) else value[part]
                encoded = json.dumps(value, ensure_ascii=False, sort_keys=True).encode()
                assert hashlib.sha256(encoded).hexdigest() == field["value_sha256"]
                count += 1
    assert count > 0
