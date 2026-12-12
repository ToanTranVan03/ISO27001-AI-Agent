from scripts.check_control_record_matrix import run
import json
from hashlib import sha256


def test_export_has_locked_inputs_and_all_seven_cases(tmp_path):
    folder=tmp_path/'trial';result=run(folder)
    assert result['totals']==dict(controls=56,cases=392,passed=392)
    manifest=json.loads((folder/'locked-manifest.json').read_text(encoding='utf-8'))
    for row in manifest['cases']:
        assert sha256((folder/row['input']).read_bytes()).hexdigest()==row['sha256']
    assert len({r['control_id'] for r in result['results']})==56
    assert 'independent_expert_labels' in manifest and not manifest['independent_expert_labels']
    assert (folder/'matrix.csv').read_text(encoding='utf-8-sig').startswith('control_id,case,')
