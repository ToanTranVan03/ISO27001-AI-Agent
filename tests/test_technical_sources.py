import pytest
from agent_core.technical_sources import CONTROLS,evaluate
from scripts.technical_source_fixtures import create
from evidence_collectors.source_intake import prepare,controls
from scripts.training_source_fixtures import AID
import json
from hashlib import sha256


def load(folder,cid):
    kind=next(c for c in controls() if c['control_id']==cid)['expected_evidence_types'][0];sources=[]
    for path in folder.iterdir():
        item=prepare(AID,cid,path.name,path.read_bytes(),kind,'DỮ LIỆU THỬ · configuration exports, not a live endpoint')
        sources.append(dict(evidence_id=item['evidence_id'],content=item['extracted_text']))
    return sources


@pytest.mark.parametrize('cid',CONTROLS)
@pytest.mark.parametrize('case,expected',[('complete','Compliant'),('bad','Partially Compliant'),('missing','Insufficient Evidence')])
def test_technical_domain_checks_use_original_exports(tmp_path,cid,case,expected):
    folder=tmp_path/'input';create(cid,AID,folder,case);result=evaluate(cid,load(folder,cid),AID)
    assert result['conclusion']==expected and result['total_subjects']==3
    expected_count=len(next(c for c in controls() if c['control_id']==cid)['pass_criteria'])
    assert len(result['criteria'])==expected_count and result['synthetic'] is True


def alter(folder,role,mutate):
    file=folder/('configuration-export.json' if role=='configuration_export' else 'policy.json')
    data=json.loads(file.read_text(encoding='utf-8'));mutate(data);file.write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
    if role=='configuration_export':
        policy_path=folder/'policy.json';policy=json.loads(policy_path.read_text(encoding='utf-8'));policy['sources'][role]=sha256(file.read_bytes()).hexdigest();policy_path.write_text(json.dumps(policy),encoding='utf-8')


@pytest.mark.parametrize('expires,expected',[('2026-12-12T00:00:01+07:00','Compliant'),('2026-12-12T00:00:00+07:00','Insufficient Evidence'),('2026-12-11T00:00:00+07:00','Insufficient Evidence')])
def test_catalogue_expiry_uses_saved_measurement_half_open_interval(tmp_path,expires,expected):
    folder=tmp_path/'input';create('A.8.19',AID,folder)
    alter(folder,'policy',lambda p:p['software_catalogs'][0].update(expires_at=expires))
    assert evaluate('A.8.19',load(folder,'A.8.19'),AID)['subjects'][0]['conclusion']==expected


@pytest.mark.parametrize('cid,role,mutate,index',[
 ('A.8.8','configuration_export',lambda d:d['records'][0]['os_patch'].update(measured_version='1.0'),1),
 ('A.8.10','configuration_export',lambda d:d['records'][0].update(after_objects=['OBJECT-old']),1),
 ('A.8.19','policy',lambda p:p['software_catalogs'][0]['packages'][0].update(version='2.0'),1),
])
def test_tool_success_or_package_presence_does_not_override_measurement(tmp_path,cid,role,mutate,index):
    folder=tmp_path/'input';create(cid,AID,folder);alter(folder,role,mutate)
    assert evaluate(cid,load(folder,cid),AID)['subjects'][0]['criterion_results'][index]['conclusion']=='Non-Compliant'


@pytest.mark.parametrize('cid,mutate,index',[
 ('A.8.22',lambda r:r['prohibited_cross_vlan_probes'][0].update(result='timeout'),1),
 ('A.8.23',lambda r:r['web_filter']['probes'][0].update(result='timeout'),1),
 ('A.8.28',lambda r:r['sast'].update(status='error'),1),
 ('A.8.1',lambda r:r.update(collection_status='failed'),None),
 ('A.8.29',lambda r:r['security_acceptance'].update(report_sha256='0'*64),1),
])
def test_unknown_or_inconsistent_sources_are_not_compliant_or_violations(tmp_path,cid,mutate,index):
    folder=tmp_path/'input';create(cid,AID,folder);alter(folder,'configuration_export',lambda d:mutate(d['records'][0]))
    subject=evaluate(cid,load(folder,cid),AID)['subjects'][0]
    assert (subject['criterion_results'][index]['conclusion'] if index is not None else subject['conclusion'])=='Insufficient Evidence'


def test_container_cannot_substitute_for_vm_patch_evidence(tmp_path):
    from agent_core.technical_sources import checks
    from agent_core.training_sources import instant
    functions=checks('A.8.8',{},dict(asset_id='container',asset_kind='container'),{},instant('2026-12-12T00:00:00+07:00'),'')
    with pytest.raises(ValueError,match='VM'):functions[1]()


def test_main_graph_keeps_native_fields_and_verify_citations(tmp_path):
    from agent_core.graph_builder import node_evaluate,node_verify
    folder=tmp_path/'input';create('A.8.19',AID,folder)
    state=dict(control_id='A.8.19',assessment_id=AID,collected_evidences=load(folder,'A.8.19'),audit_trail=[])
    result=node_verify(node_evaluate(state))
    assert result['compliance_status']=='Compliant'
    fields=result['control_record_report']['subjects'][0]['criterion_results'][1]['source_fields']
    assert any(f['json_pointer'].endswith('/expires_at') for f in fields)
    assert all(f['evidence_id'] in result['proposed_evidence_ids'] for f in fields)


def test_catalogue_uses_configuration_measurement_not_later_assessment_cutoff(tmp_path):
    folder=tmp_path/'input';create('A.8.19',AID,folder)
    alter(folder,'policy',lambda p:p['software_catalogs'][0].update(expires_at='2026-12-11T12:00:00+07:00'))
    alter(folder,'configuration_export',lambda d:d['records'][0].update(observed_at='2026-12-11T00:00:00+07:00'))
    assert evaluate('A.8.19',load(folder,'A.8.19'),AID)['subjects'][0]['conclusion']=='Compliant'


def test_explicit_scoped_not_applicable_precedes_raw_document_grading(tmp_path,monkeypatch):
    from backend import a8_api
    from agent_core.graph_builder import node_evaluate
    folder=tmp_path/'input';create('A.8.19',AID,folder);store=tmp_path/'store';monkeypatch.setattr(a8_api,'STORE',store)
    settings=store/AID/'settings';settings.mkdir(parents=True);(settings/'scope56-decisions.json').write_text(json.dumps([dict(control_id='A.8.19',applicable=False,recorded_by='lab-admin',reason='Explicit test exclusion')]))
    state=dict(control_id='A.8.19',assessment_id=AID,collected_evidences=load(folder,'A.8.19'),audit_trail=[])
    assert node_evaluate(state)['compliance_status']=='Not Applicable'


def test_document_clause_retains_exact_paragraph_alongside_configuration_fields(tmp_path):
    folder=tmp_path/'input';create('A.8.21',AID,folder)
    result=evaluate('A.8.21',load(folder,'A.8.21'),AID)
    fields=result['subjects'][0]['criterion_results'][0]['source_fields']
    assert any(f.get('reader_location',{}).get('paragraph') for f in fields)
    assert all(f['evidence_id'] in result['evidence_ids'] for f in fields)
