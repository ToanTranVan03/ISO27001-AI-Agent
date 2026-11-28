import json
from pathlib import Path

from agent_core.a8_assessment import rules
from evidence_collectors import a8_raw
from run_a8_followup import historical, prepare
from run_a8_decision_check import checked


def test_historical_replay_keeps_all_ten_appearances_and_raw_evidence():
    rows=historical()
    assert len(rows)==len({r['case_id'] for r in rows})==10
    assert sum(r['historical_error'] is not None for r in rows)==4
    assert sum(r['historical_status']=='Partially Compliant' for r in rows)==6
    assert all(r['evidence']['source_sha256'] and r['historical_report_sha256'] for r in rows)


def test_candidate_pack_keeps_missing_and_conflict_sources_blind(tmp_path):
    root=tmp_path/'pack'
    prepare(root)
    pack=checked(root/'candidate-sources.json')
    unknown=[r for r in pack['cases'] if rules(r['evidence'])['status']=='Insufficient Evidence']
    assert {r['profile'] for r in unknown}=={'missing','conflict'}
    conflict=next(r for r in unknown if r['profile']=='conflict')
    assert 'secondary-capture.sha256' in rules(conflict['evidence'])['rationale']
    blind=checked(root/'candidate-blind.json')
    assert all('facts' not in r['evidence'] and 'profile' not in r and not r['review']['conclusion'] for r in blind['cases'])


def test_blank_mfa_source_is_unknown_instead_of_negative_fact(tmp_path,monkeypatch):
    monkeypatch.setattr(a8_raw,'ROOT',tmp_path)
    folder=tmp_path/'mixed'/'A.8.5'
    folder.mkdir(parents=True)
    (folder/'capture.json').write_text(json.dumps(dict(asset_id='TEST',observed_at='2026-11-28T00:00:00Z')))
    (folder/'sshd_config').write_text('AuthenticationMethods publickey,keyboard-interactive')
    (folder/'legacy-auth.conf').write_text('  \n')
    evidence=a8_raw.collect_raw('mixed',dict(control_id='A.8.5',checks=['mfa','legacy']))
    assert evidence['facts']=={'mfa':True,'legacy':None}
    assert rules(evidence)['status']=='Insufficient Evidence'
