import json
from pathlib import Path
from agent_core.control_matrix import profiles

ROOT=Path(__file__).resolve().parents[1]


def test_public_matrix_lists_each_profile_without_promoting_full_control_acceptance():
    summary=json.loads((ROOT/'docs/control-records-summary-1212.json').read_text(encoding='utf-8'))
    rows=summary['controls']
    assert len(rows)==len({r['control_id'] for r in rows})==56
    assert {r['control_id'] for r in rows}==set(profiles())
    assert sum(r['before_specific_partial'] for r in rows)==31
    assert sum(r['native_representative_probe'] for r in rows)==18
    assert summary['totals']==dict(controls=56,cases=392,passed=392)
    assert not summary['independent_expert_labels']
    assert summary['http_56']['base_head'].startswith('2763376')
    assert len(summary['http_56']['runs'])==56
    assert summary['qwen_three_groups']['base_head'].startswith('2763376')
    assert summary['qwen_three_groups']['ollama_http_200']==9
    assert len(summary['qwen_three_groups']['runs'])==3
    for row in rows:
        assert row['record_rules'] and not row['full_control_acceptance']
        assert row['synthetic_cases_passed']==row['synthetic_cases_total']==7
        assert row['criteria_fields']==[{k:r[k] for k in ('left','op','right')} for r in profiles()[row['control_id']]['checks']]


def test_offline_matrix_matches_its_markdown_source():
    from scripts.build_control_record_report import build_page,OUTPUT
    assert OUTPUT.read_text(encoding='utf-8')==build_page()
