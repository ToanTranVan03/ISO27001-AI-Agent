import json
from pathlib import Path
from uuid import UUID
from urllib.parse import urlsplit,parse_qs
from evidence_collectors.source_intake import controls


def test_native_coverage_has_a_source_backed_run_for_each_catalog_control():
    root=Path(__file__).resolve().parents[1]
    summary=json.loads((root/'docs/native-source-summary-1212.json').read_text(encoding='utf-8'));rows=summary['controls'];catalog={c['control_id']:c for c in controls()}
    assert len(rows)==len({r['control_id'] for r in rows})==56
    assert {r['control_id'] for r in rows}==set(catalog)
    assert sum(r['criterion_count'] for r in rows)==113
    assert not summary['independent_expert_labels'] and summary['checklist_pass']==11
    for row in rows:
        assert row['criterion_count']==len(catalog[row['control_id']]['pass_criteria'])
        assert row['catalog_criteria']==catalog[row['control_id']]['pass_criteria']
        assert not row['full_control_acceptance'] and row['evidence_ids'] and row['subject_count']>0
        assert row['protocol']!='control-record-rules-v1'
        assert (root/row['mapper']).is_file() and (root/row['test']).is_file()
        assert row['model']=='qwen2.5:7b' and len(row['report_payload_sha256_canonical'])==64
        url=urlsplit(row['url']);query=parse_qs(url.fragment)
        assert url.hostname=='127.0.0.1' and query['control']==[row['control_id']]
        assert query['job']==[row['job_id']] and query['assessment']==[row['assessment_id']]
        UUID(row['job_id']);UUID(row['assessment_id'])
