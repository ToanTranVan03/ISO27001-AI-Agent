import json

from scripts.multitool_stress_trial import freeze
from scripts.multitool_trial import freeze as freeze_base


def test_reference_revision_preserves_v1_and_identical_observable_inputs(tmp_path):
    base = tmp_path / "base"
    freeze_base(base, 918472)
    freeze(tmp_path / "v1", base, 1)
    freeze(tmp_path / "v2", base, 2)
    old = json.loads((tmp_path / "v1" / "locked.json").read_text(encoding="utf8"))
    new = json.loads((tmp_path / "v2" / "locked.json").read_text(encoding="utf8"))
    assert len(old["cases"]) == len(new["cases"]) == 9
    assert old["cases"][-1]["expected"] == "Non-Compliant"
    assert new["cases"][-1]["expected"] == "Partially Compliant"
    assert old["cases"][-1]["sources"] == new["cases"][-1]["sources"]
    assert old["cases"][4]["sources"] == old["cases"][5]["sources"]
    assert old["cases"][4]["tool_order"] == list(reversed(old["cases"][5]["tool_order"]))
