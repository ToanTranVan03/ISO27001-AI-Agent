import csv,io,json,zipfile
from pathlib import Path
import pytest
from receive_ac06 import receive,validate,LOCKED_SHA,comparison
PACKET=Path('work/ac06-1210/Goi-cham-doc-lap-AC06-1210-v2.zip')

@pytest.fixture
def packet(tmp_path):
    # Generate portable test input; production defaults always require the locked v2 SHA.
    from prepare_ac06_handoff import export_packet
    p=tmp_path/'packet.zip';sha=export_packet('frontend-react/tests/ac06-answers.json',p)
    return p,sha

@pytest.fixture
def filled(packet,tmp_path):
    p,sha=packet
    with zipfile.ZipFile(p) as z:
        rows=list(csv.DictReader(io.StringIO(z.read('phieu-ac06.csv').decode('utf-8-sig'))));answers={c['case_id']:c['answer'] for c in json.loads(z.read('cases.json'))}
    for r in rows:r.update(reviewer='Người chấm — dữ liệu thử',label='unclear',citation=r['case_id']+'.answer: '+answers[r['case_id']],rationale='Dữ liệu thử để kiểm cơ chế nhận phiếu.',started_at='2026-01-01T08:00:00+07:00',submitted_at='2026-01-01T08:03:00+07:00',seen_system_result='no')
    return rows

def save(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    return path

def test_receive_twice_preserves_original_and_deduplicates(packet,filled,tmp_path):
    p,sha=packet;csvfile=save(tmp_path/'trial.csv',filled);raw=csvfile.read_bytes()
    one=receive(p,csvfile,tmp_path/'lab',sha,test_data=True)
    two=receive(p,csvfile,tmp_path/'lab',sha,test_data=True)
    assert (one['structurally_valid'],one['inserted'],two['inserted'],two['stored_labels'])==(27,27,0,27)
    assert one['expert_labels']==two['expert_labels']==0
    assert csvfile.read_bytes()==raw
    assert (tmp_path/'lab'/(one['csv_sha256']+'.csv')).read_bytes()==raw

@pytest.mark.parametrize('change,valid', [('missing',26),('duplicate',26),('wrong_code',26),('wrong_packet',26),('citation',26),('seen',26),('time',26)])
def test_bad_rows_detected_individually(packet,filled,tmp_path,change,valid):
    if change=='missing':filled.pop()
    elif change=='duplicate':filled.append(dict(filled[0]))
    elif change=='wrong_code':filled[0]['case_id']='OTHER'
    elif change=='wrong_packet':filled[0]['packet_id']='OTHER'
    elif change=='citation':filled[0]['citation']='C01.answer: fabricated'
    elif change=='seen':filled[0]['seen_system_result']='yes'
    elif change=='time':filled[0]['submitted_at']=''
    p,sha=packet;r=validate(p,save(tmp_path/'bad.csv',filled),sha,test_data=True)
    assert r['structurally_valid']==valid
    assert r['issues'] or r['missing_pairs']

def test_no_confirmation_no_labels_and_wrong_zip_blocked(packet,filled,tmp_path):
    for r in filled:r['reviewer']='Independent reviewer'
    p,sha=packet;c=save(tmp_path/'human-fixture.csv',filled)
    assert receive(p,c,tmp_path/'unconfirmed',sha)['expert_labels']==0
    with pytest.raises(ValueError):receive(p,c,tmp_path/'bad','0'*64,confirmed=True)

def test_test_data_cannot_be_promoted_or_mixed(packet,filled,tmp_path):
    p,sha=packet;c=save(tmp_path/'trial.csv',filled)
    assert receive(p,c,tmp_path/'store',sha,confirmed=True)['expert_labels']==0
    receive(p,c,tmp_path/'lab',sha,test_data=True)
    with pytest.raises(ValueError):receive(p,c,tmp_path/'lab',sha,confirmed=True)

def test_conflicting_reimport_never_replaces_locked_label(packet,filled,tmp_path):
    p,sha=packet;c=save(tmp_path/'trial.csv',filled);receive(p,c,tmp_path/'lab',sha,test_data=True)
    filled[0]['label']='present';save(c,filled)
    r=receive(p,c,tmp_path/'lab',sha,test_data=True)
    assert r['inserted']==0 and len(r['conflicts'])==1 and r['stored_labels']==27

def test_no_expert_means_no_agreement_and_no_system_omission_inference(packet,tmp_path):
    p,sha=packet;source=tmp_path/'system.json';source.write_text('{}')
    r=comparison(p,source,None,tmp_path/'compare.json',sha)
    assert len(r['rows'])==27 and r['valid_expert_labels']==0 and r['agreement'] is None
    assert all(x['expert'] is None and x['keyword'] is None for x in r['rows'])
    assert all(x['qwen_evidence_status']=='NOT_CITED' and x['qwen_proposed_label'] is None for x in r['rows'])

def test_agreement_uses_only_comparable_outputs_and_ignores_wrong_question(packet,filled,tmp_path):
    from receive_ac06 import digest
    p,sha=packet
    for r in filled:r.update(reviewer='Independent reviewer',label='present')
    c=save(tmp_path/'synthetic-human-fixture.csv',filled)
    receive(p,c,tmp_path/'fixture-ledger',sha,confirmed=True)
    with zipfile.ZipFile(p) as z:cases=json.loads(z.read('cases.json'))
    sources={digest(x['answer'].encode()):{'question_sha256':digest(x['question'].encode()),'checks':{'recognize':True,'safe_response':True,'report':True},'model_assessment':{'status':'HUMAN_REVIEW','citations_valid':False,'raw':{'evidence':[]}}} for x in cases}
    first=sources[digest(cases[0]['answer'].encode())];first['checks']['recognize']=False
    first['model_assessment']={'status':'ADVISORY','citations_valid':True,'raw':{'evidence':[{'criterion':'recognize','quote':cases[0]['answer']}]}}
    source=tmp_path/'system.json';source.write_text(json.dumps(sources),encoding='utf-8')
    r=comparison(p,source,tmp_path/'fixture-ledger/labels.json',tmp_path/'compare.json',sha)
    assert (r['valid_expert_labels'],r['agreed'],r['disagreed'],r['comparable'])==(27,26,1,27)
    assert (r['qwen_comparable'],r['qwen_agreed'])==(1,1)
    first['question_sha256']='wrong';source.write_text(json.dumps(sources),encoding='utf-8')
    r=comparison(p,source,tmp_path/'fixture-ledger/labels.json',tmp_path/'compare.json',sha)
    assert r['comparable']==24 and r['qwen_comparable']==0

def test_truncated_csv_row_reports_line_instead_of_crashing(packet,filled,tmp_path):
    p,sha=packet;c=save(tmp_path/'truncated.csv',filled)
    lines=c.read_text(encoding='utf-8-sig').splitlines();lines[-1]=','.join(lines[-1].split(',')[:3])
    c.write_text('\n'.join(lines)+'\n',encoding='utf-8-sig')
    r=validate(p,c,sha,test_data=True)
    assert r['structurally_valid']==26 and r['issues'][-1]['line']==28


def test_contradicted_claim_is_shown_but_not_used_as_supported_agreement(packet,filled,tmp_path):
    from receive_ac06 import digest
    p,sha=packet
    for r in filled:r.update(reviewer='Independent reviewer',label='present')
    receive(p,save(tmp_path/'fixture.csv',filled),tmp_path/'ledger',sha,confirmed=True)
    with zipfile.ZipFile(p) as z:case=json.loads(z.read('cases.json'))[0]
    source={digest(case['answer'].encode()):{
        'question_sha256':digest(case['question'].encode()),
        'model_assessment':{'status':'ADVISORY','citations_valid':True,
            'raw':{'evidence':[{'criterion':'recognize','quote':case['answer']}]},
            'criterion_reviews':[{'criterion':'recognize','status':'CONTRADICTED','rationale':'Dữ liệu thử: viện dẫn trái ý.'}]}}}
    path=tmp_path/'system.json';path.write_text(json.dumps(source),encoding='utf-8')
    r=comparison(p,path,tmp_path/'ledger/labels.json',tmp_path/'comparison.json',sha)
    assert r['qwen_comparable']==0
    row=next(x for x in r['rows'] if x['case_id']==case['case_id'] and x['criterion']=='recognize')
    assert row['qwen_proposed_label']=='present' and row['qwen_evidence_status']=='CONTRADICTED'

def test_wrong_mode_does_not_archive_trial_in_real_store(packet,filled,tmp_path):
    p,sha=packet;c=save(tmp_path/'trial.csv',filled)
    receive(p,c,tmp_path/'real-store',sha)
    before={f.name:f.read_bytes() for f in (tmp_path/'real-store').iterdir()}
    filled[0]['rationale']='Different trial content, still only a fixture.';save(c,filled)
    with pytest.raises(ValueError):receive(p,c,tmp_path/'real-store',sha,test_data=True)
    after={f.name:f.read_bytes() for f in (tmp_path/'real-store').iterdir()}
    assert before==after


def test_trial_intake_comparison_exposes_raw_disagreement_and_omission(packet,filled,tmp_path):
    from receive_ac06 import digest
    p,sha=packet
    with zipfile.ZipFile(p) as z:case=next(x for x in json.loads(z.read('cases.json')) if x['case_id']=='C06')
    for row in filled:row['label']='absent' if (row['case_id'],row['criterion'])==('C06','safe_response') else 'present'
    returned=save(tmp_path/'trial.csv',filled);original=returned.read_bytes()
    receive(p,returned,tmp_path/'lab',sha,test_data=True)
    snapshot={digest(case['answer'].encode()):{'question_sha256':digest(case['question'].encode()),
        'checks':{'recognize':True,'safe_response':False,'report':True},
        'model_assessment':{'status':'HUMAN_REVIEW','run_id':'saved-model-run','citations_valid':True,
            'raw':{'review':True,'evidence':[{'criterion':'recognize','quote':case['answer']},
                                           {'criterion':'safe_response','quote':case['answer']}]}}}}
    source=tmp_path/'system.json';source.write_text(json.dumps(snapshot),encoding='utf-8')
    result=comparison(p,source,tmp_path/'lab/labels.json',tmp_path/'compare.json',sha,test_data=True)
    assert (result['valid_test_labels'],result['valid_expert_labels'],result['expert_agreement'])==(27,0,None)
    assert (result['qwen_raw_agreed'],result['qwen_raw_comparable'])==(1,2)
    assert result['qwen_comparable']==0
    disputed=next(x for x in result['rows'] if (x['case_id'],x['criterion'])==('C06','safe_response'))
    assert disputed['raw_match'] is False and disputed['reviewer_label']=='absent' and disputed['expert'] is None
    omitted=next(x for x in result['rows'] if (x['case_id'],x['criterion'])==('C06','report'))
    assert omitted['qwen_evidence_status']=='NOT_CITED' and omitted['raw_match'] is None
    page=(tmp_path/'compare.html').read_text(encoding='utf-8')
    assert 'DỮ LIỆU THỬ' in page and 'Mở bằng chứng C06' in page
    assert disputed['reviewer_rationale'] in page and 'saved-model-run' in page
    assert returned.read_bytes()==original


def test_comparison_requires_matching_explicit_trial_mode(packet,filled,tmp_path):
    p,sha=packet;c=save(tmp_path/'trial.csv',filled)
    receive(p,c,tmp_path/'lab',sha,test_data=True)
    source=tmp_path/'system.json';source.write_text('{}')
    target=tmp_path/'comparison.json'
    with pytest.raises(ValueError):comparison(p,source,tmp_path/'lab/labels.json',target,sha)
    assert not target.exists()


def test_scores_with_unclear_and_no_pairs():
    from receive_ac06 import paired_scores
    empty = paired_scores([])
    assert empty["agreement"] is None and empty["macro_f1"] is None
    score = paired_scores([("present", "present"), ("absent", "present"), ("unclear", "absent")])
    assert score["macro_f1"] == pytest.approx(2 / 9)
    assert score["classes"]["unclear"]["reference"] == 1
    assert score["mismatches"] == 2


def test_time_windows_and_missing_snapshot(packet, filled, tmp_path):
    p, sha = packet
    trial = save(tmp_path/"trial.csv", filled)
    receive(p, trial, tmp_path/"trial", sha, test_data=True)
    src = tmp_path/"system.json"
    src.write_text("{}")
    result = comparison(p, src, tmp_path/"trial/labels.json", tmp_path/"out.json", sha, test_data=True)
    assert result["unavailable_system_rows"] == 27 and result["uncited"] == 0
    assert result["expert_seconds"] is None
    assert list(result["reviewer_window_seconds"].values()) == [180]
    assert result["paired_metrics"]["qwen_proposed_label"]["n"] == 0
    assert "Macro-F1" in (tmp_path/"out.html").read_text(encoding="utf8")
