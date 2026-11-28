import csv
import json
from collections import Counter

import pytest

from prepare_a8_blind_handoff import export, validate_return, verify_pack
from run_a8_followup import prepare
from run_a8_full_replay import archived, report


def test_source_only_handoff_and_citation_validation(tmp_path):
    prepared=tmp_path/'prepared'
    prepare(prepared)
    pack=verify_pack(prepared/'candidate-blind.json')
    out=tmp_path/'handoff'
    export(pack,out)
    assert sorted(p.name for p in out.iterdir())==[
        'Mo-cac-ca-cham.html','candidate-blind.json','doc-nguon.md','manifest-review.json','phieu-cham.csv']
    assert all('facts' not in case['evidence'] for case in verify_pack(out/'candidate-blind.json')['cases'])
    with (out/'phieu-cham.csv').open(encoding='utf-8-sig',newline='') as stream:
        rows=list(csv.DictReader(stream))
    for row,case in zip(rows,pack['cases']):
        row.update(conclusion='Insufficient Evidence',citations=case['evidence']['artifacts'][0]['artifact'],
                   rationale='Dữ liệu kiểm thử cấu trúc, không dùng làm nhãn nghiên cứu',confidence='low')
    path=out/'fixture.csv'
    def write_rows():
        with path.open('w',encoding='utf-8',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    write_rows()
    assert len(validate_return(pack,path))==4
    rows[0]['citations']='unrelated.txt'
    write_rows()
    with pytest.raises(ValueError,match='ngoài nguồn'):
        validate_return(pack,path)


def test_replay_has_exact_repeats_and_partial_summary(tmp_path):
    cases=archived()
    repeats=Counter(row['original_case'] for row in cases)
    assert len(repeats)==108 and set(repeats.values())=={2}
    row=cases[0]
    report(tmp_path,cases,[dict(case_id=row['case_id'],control_id=row['control']['control_id'],
           status=row['reference'],evidence=row['evidence'],error=None,duration_ms=0)])
    summary=json.loads((tmp_path/'summary.json').read_text(encoding='utf-8'))
    assert (summary['executed'],summary['remaining'],summary['correct'])==(1,215,1)
