import json
from hashlib import sha256

import pytest

from scripts.prepare_reliability_holdout import prepare


def test_new_snapshot_is_frozen_unique_and_not_overwritten(tmp_path):
    output = tmp_path / "locked"
    prepare(output)
    raw = (output / "locked-cases.json").read_bytes()
    rows = json.loads(raw)
    assert len(rows) == 8 and len({r["case_id"] for r in rows}) == 8
    assert sha256(raw).hexdigest() == (output / "locked-cases.sha256").read_text()
    assert any(r["initial_sources"] for r in rows)
    assert any(len({s["evidence_type"] for s in r["sources"]}) > 1 for r in rows)
    with pytest.raises(FileExistsError):
        prepare(output)
