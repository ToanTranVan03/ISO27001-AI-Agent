import json
from pathlib import Path
from zipfile import ZipFile

import pytest

from scripts.check_intake import MODE, run


def test_portable_trials_keep_denominators_sources_and_reimport(tmp_path):
    folder = tmp_path / 'trial'
    result = run(folder)
    assert result['execution_mode'] == MODE and result['expert_labels'] == 0
    assert result['ac06']['test_labels'] == 27 and result['ac06']['repeat_inserted'] == 0
    assert (result['a88']['test_labels'], result['a88']['matched']) == (2, 1)
    with ZipFile(folder / 'ac06-synthetic.zip') as archive:
        assert json.loads(archive.read('manifest.json'))['packet_id'] == 'AC06-PORTABLE-TRIAL-v1'
    ac06 = json.loads((folder / 'ac06-result.json').read_text(encoding='utf-8'))
    c06 = next(row for row in ac06['rows']
               if (row['case_id'], row['criterion']) == ('C06', 'safe_response'))
    omitted = next(row for row in ac06['rows']
                   if (row['case_id'], row['criterion']) == ('C06', 'report'))
    assert c06['raw_match'] is False and c06['qwen_evidence_status'] == 'CONTRADICTED'
    assert omitted['qwen_evidence_status'] == 'NOT_CITED' and omitted['qwen_proposed_label'] is None
    a88 = json.loads((folder / 'a88-result.json').read_text(encoding='utf-8'))
    for link in a88['source_files'].values():
        assert (folder / link).is_file()
    for name in ('ac06-result.html', 'a88-result.html'):
        assert MODE in (folder / name).read_text(encoding='utf-8')
    assert a88['expert_match_rate'] is None
    before = {p: p.read_bytes() for p in folder.rglob('*') if p.is_file()}
    with pytest.raises(FileExistsError):
        run(folder)
    assert all(p.read_bytes() == data for p, data in before.items())


def test_portable_runner_has_no_machine_specific_inputs():
    source = Path('scripts/check_intake.py').read_text(encoding='utf-8')
    assert 'intake-e2e-1211' not in source
    assert 'system-results.json' not in source
    assert 'Goi-cham-mu-A88-a8cb2edc-1201.zip' not in source
