import json
from types import SimpleNamespace

import pytest

from backend import react_remediation
from evidence_collectors import source_verification


@pytest.mark.parametrize(("stage", "platform", "target", "version", "usable", "expected"), [
    ("baseline", "linux_lab", "campaign", "1.0.0", True, True),
    ("baseline", "local", "campaign", "1.0.0", True, False),
    ("baseline", "linux_lab", "different", "1.0.0", True, False),
    ("after", "linux_lab", "campaign", "1.0.0", True, False),
    ("baseline", "linux_lab", "campaign", "1.1.0", True, False),
    ("baseline", "linux_lab", "campaign", "1.0.0", False, False),
])
def test_only_verified_baseline_for_the_same_lab_creates_a_candidate(
    monkeypatch, stage, platform, target, version, usable, expected,
):
    payload = dict(stage=stage, binding=dict(platform_target=platform,
        environment_id=target+':linux_lab', application=react_remediation.TARGET, system='Linux',
        baseline_artifact_sha256='b'*64, baseline_version=version),
        observation=dict(application=react_remediation.TARGET, platform='Linux',
                         sha256='b'*64, health='ok', version=version))
    row = ('EVID_TECH_VULN_CONFIG', 'upload-source://A.8.8/source.json',
           json.dumps({'content':json.dumps(payload)}), 'a'*64)
    cur = SimpleNamespace(execute=lambda *_: None, fetchone=lambda: row)
    monkeypatch.setattr(source_verification, 'source_quality', lambda *_: {'usable':usable})
    proof = react_remediation.baseline(cur, 'campaign', 'WEB-source')
    assert (proof is not None) is expected
    if proof:
        assert proof['evidence_id'] == 'WEB-source'
        assert proof['source_sha256'] == 'a'*64
        assert proof['decision']['decision'] == 'PROPOSE_UPDATE'
