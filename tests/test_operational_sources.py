import csv,json
from io import StringIO
from hashlib import sha256
from copy import deepcopy
import pytest
from evidence_collectors.source_intake import prepare,controls
from agent_core.operational_sources import physical_entry,backup_restore
from scripts.training_source_fixtures import AID


def source(cid,name,data):
    raw=json.dumps(data).encode() if isinstance(data,dict) else data if isinstance(data,bytes) else data.encode()
    kind=next(c for c in controls() if c['control_id']==cid)['expected_evidence_types'][0]
    item=prepare(AID,cid,name,raw,kind,'DỮ LIỆU THỬ · isolated domain sources')
    return {'evidence_id':item['evidence_id'],'content':item['extracted_text']}


def csv_source(cid,name,rows):
    output=StringIO();writer=csv.DictWriter(output,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    return source(cid,name,output.getvalue())


def physical_fixture(unauthorized=True):
    scope=dict(site_id='SITE-A',zone_id='SERVER-01')
    people=[dict(subject_id='PERSON-A',**scope)]
    grants=[dict(credential_id='CARD-17',subject_id='PERSON-B' if unauthorized else 'PERSON-A',**scope,status='active',valid_from='2026-01-01T00:00:00+07:00',valid_until='2027-01-01T00:00:00+07:00')]
    events=[dict(event_id='EVENT-X',credential_id='CARD-17',subject_id=grants[0]['subject_id'],**scope,entered_at='2026-12-11T12:00:00+07:00',outcome='granted')]
    items=[csv_source('A.7.2',n,r) for n,r in [('a.csv',people),('b.csv',grants),('c.csv',events)]]
    policy=dict(evidence_schema='physical-entry-policy-v1',assessment_id=AID,**scope,version='entry-1',is_synthetic=True,
        effective_at='2026-01-01T00:00:00+07:00',expires_at='2027-01-01T00:00:00+07:00',measured_at='2026-12-11T13:00:00+07:00')
    for name,item in zip(('authorized_people','permissions','entry_events'),items):policy[name+'_sha256']=json.loads(item['content'])['original_sha256']
    return items+[source('A.7.2','policy.json',policy)]


@pytest.mark.parametrize('unauthorized,expected',[(True,'Partially Compliant'),(False,'Compliant')])
def test_access_rows_are_joined_by_subject_site_zone_and_time(unauthorized,expected):
    result=physical_entry(physical_fixture(unauthorized),AID)
    assert result['conclusion']==expected and result['subjects'][0]['subject_id']=='CARD-17'
    assert result['subjects'][0]['evidence'][0]['locations']['credential_id']['line_end']==2


def test_access_manifest_hash_not_filename_selects_sources():
    data=physical_fixture();bad=deepcopy(data);wrapper=json.loads(bad[-1]['content']);policy=json.loads(wrapper['content']);policy['permissions_sha256']='0'*64;wrapper['content']=json.dumps(policy);bad[-1]['content']=json.dumps(wrapper)
    assert physical_entry(bad,AID)['conclusion']=='Insufficient Evidence'
    assert physical_entry(bad,AID)['synthetic'] is True


def backup_fixture(mismatch=True):
    raw=b'ABC synthetic recovery data 12-12\n';restored=b'ABC changed recovery data 12-12\n' if mismatch else raw
    common=dict(backup_id='BACKUP-A',asset_id='ASSET-A',object_id='DATA-A',is_synthetic=True,assessment_id=AID)
    backup=dict(**common,schema='a813-backup-receipt-v1',data_file='a.txt',created_at='2026-12-11T11:00:00+07:00',backup_sha256=sha256(raw).hexdigest())
    restore=dict(**common,schema='a813-restore-receipt-v1',data_file='b.txt',restored_at='2026-12-11T12:00:00+07:00',input_sha256=sha256(raw).hexdigest(),restored_sha256=sha256(restored).hexdigest())
    return [source('A.8.13','a.json',backup),source('A.8.13','b.json',restore),source('A.8.13','a.txt',raw),source('A.8.13','b.txt',restored)]


@pytest.mark.parametrize('mismatch,expected',[(True,'Partially Compliant'),(False,'Compliant')])
def test_backup_compares_actual_data_hash_not_receipt_json_hash(mismatch,expected):
    result=backup_restore(backup_fixture(mismatch),AID)
    assert result['conclusion']==expected
    refs=result['subjects'][0]['evidence'];assert any('byte_sha256' in r['locations'] for r in refs)


def test_receipt_without_data_cannot_prove_success():
    assert backup_restore(backup_fixture(False)[:2],AID)['conclusion']=='Insufficient Evidence'


def test_recovery_keeps_bad_history_and_uses_new_measurement_same_backup():
    before=backup_fixture(True);repaired=backup_fixture(False)
    document=json.loads(json.loads(repaired[1]['content'])['content']);document['restored_at']='2026-12-11T13:00:00+07:00'
    result=backup_restore(before+[source('A.8.13','fresh.json',document),repaired[3]],AID)
    assert result['conclusion']=='Compliant' and '2' in result['subjects'][0]['reasons'][-1]


def test_backup_wrong_asset_stays_unknown():
    data=backup_fixture(False);document=json.loads(json.loads(data[1]['content'])['content']);document['asset_id']='other'
    data[1]=source('A.8.13','wrong.json',document)
    assert backup_restore(data,AID)['conclusion']=='Insufficient Evidence'


def test_matching_backup_bytes_do_not_substitute_for_missing_restored_file():
    data=backup_fixture(False)
    assert backup_restore(data[:3],AID)['conclusion']=='Insufficient Evidence'


def test_physical_repair_links_new_snapshot_and_retains_old_sources(tmp_path, monkeypatch):
    from datetime import datetime, timedelta, timezone
    from scripts import physical_entry_fixtures as fixture

    # The host clock can return the same instant for two consecutive fixture writes.
    # Keep the strict ordering rule, including rejection of tied snapshots.
    start = datetime.now(timezone.utc) - timedelta(seconds=5)
    class FixtureClock:
        value = start

        @classmethod
        def now(cls, tz):
            return cls.value.astimezone(tz)

    monkeypatch.setattr(fixture, 'datetime', FixtureClock)
    fixture.create(tmp_path,AID,'before')
    FixtureClock.value = start + timedelta(seconds=2)
    fixture.create(tmp_path,AID,'after')
    def load(phase):return [source('A.7.2',p.name,p.read_bytes()) for p in (tmp_path/phase).iterdir()]
    before=load('before');after=load('after')
    assert physical_entry(before,AID)['conclusion']=='Partially Compliant'
    result=physical_entry(before+after,AID)
    assert result['conclusion']=='Compliant' and result['total_subjects']==2
    FixtureClock.value = start
    fixture.create(tmp_path/'tie',AID,'before')
    fixture.create(tmp_path/'tie',AID,'after')
    tied = load('tie/before') + load('tie/after')
    assert physical_entry(tied,AID)['conclusion']=='Insufficient Evidence'


def test_docker_source_driver_requires_explicit_isolated_flag(tmp_path,monkeypatch):
    from scripts.a813_source_lab import begin
    monkeypatch.delenv('ISO_ISOLATED_TEST',raising=False)
    with pytest.raises(ValueError,match='isolated-test'):begin(tmp_path/'new',AID)


@pytest.mark.parametrize('cid,handler,data',[('A.7.2',physical_entry,physical_fixture()),('A.8.13',backup_restore,backup_fixture())])
def test_domain_mapping_is_used_in_application_graph(cid,handler,data):
    from agent_core.graph_builder import node_evaluate,node_verify
    state=dict(control_id=cid,assessment_id=AID,collected_evidences=data,audit_trail=[])
    result=node_verify(node_evaluate(state))
    assert result['control_record_report']['protocol']==handler(data,AID)['protocol']
    assert result['compliance_status']=='Partially Compliant' and result['validated_evidence_ids']


def test_future_restore_receipt_does_not_pass_with_matching_bytes():
    data=backup_fixture(False);document=json.loads(json.loads(data[1]['content'])['content']);document['restored_at']='2099-01-01T00:00:00+07:00'
    data[1]=source('A.8.13','future.json',document)
    assert backup_restore(data,AID)['conclusion']=='Insufficient Evidence'


@pytest.mark.parametrize('cid,handler,data',[('A.7.2',physical_entry,physical_fixture(False)),('A.8.13',backup_restore,backup_fixture(False))])
def test_unmapped_extra_source_requires_review(cid,handler,data):
    data=data+[source(cid,'additional.txt','An additional unlinked policy record requires review.')]
    assert handler(data,AID)['conclusion']=='Insufficient Evidence'


@pytest.mark.parametrize('cid',['A.6.3','A.7.2','A.8.13'])
def test_authorized_exclusion_keeps_precedence_over_raw_source_mapper(cid,tmp_path,monkeypatch):
    from backend import a8_api
    from agent_core.graph_builder import node_evaluate,node_verify
    monkeypatch.setattr(a8_api,'STORE',tmp_path);folder=tmp_path/AID/'settings';folder.mkdir(parents=True)
    (folder/'scope56-decisions.json').write_text(json.dumps([dict(control_id=cid,applicable=False,recorded_by='authorized-test-admin',reason='Explicit trial scope exclusion')]),encoding='utf-8')
    result=node_verify(node_evaluate(dict(control_id=cid,assessment_id=AID,collected_evidences=[],audit_trail=[])))
    assert result['compliance_status']=='Not Applicable' and not result['validated_evidence_ids']
