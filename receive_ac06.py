"""Validate and receive AC06 labels locally; never alter the blind packet or CSV."""
import argparse
from collections import Counter
import csv
from datetime import datetime
import hashlib
import html
import io
import json
import os
from pathlib import Path
import zipfile

LOCKED_SHA = 'b300b5bd9d354807206df1c55349415a2842fecaff68e11783c5c3c3d7e9e707'
FIELDS = ['packet_id','case_id','criterion','reviewer','label','citation','rationale','started_at','submitted_at','seen_system_result']

def digest(data):
    return hashlib.sha256(data).hexdigest()

def load_packet(path, expected_sha):
    raw=Path(path).read_bytes()
    if digest(raw)!=expected_sha:raise ValueError('ZIP SHA-256 không khớp bản khóa.')
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        manifest=json.loads(archive.read('manifest.json'))
        for name,sha in manifest['sha256'].items():
            if digest(archive.read(name))!=sha:raise ValueError('Hash thành phần không khớp: '+name)
        cases=json.loads(archive.read('cases.json'));rubric=json.loads(archive.read('rubric.json'))
        template=list(csv.DictReader(io.StringIO(archive.read('phieu-ac06.csv').decode('utf-8-sig'))))
    if rubric['version']!=manifest['rubric_version']:raise ValueError('Rubric không khớp manifest.')
    expected={(r['case_id'],r['criterion']) for r in template}
    if len(template)!=27 or len(expected)!=27:raise ValueError('Mẫu phải có đúng 27 cặp khác nhau.')
    if expected!={(c['case_id'],k) for c in cases for k in rubric['criteria']}:raise ValueError('Mẫu không khớp nguồn/rubric.')
    return manifest,cases,rubric,expected

def validate(packet, returned, expected_sha=LOCKED_SHA, test_data=False):
    manifest,cases,rubric,expected=load_packet(packet,expected_sha)
    raw=Path(returned).read_bytes();reader=csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
    if reader.fieldnames!=FIELDS:raise ValueError('Tên/thứ tự cột không khớp phiếu gốc.')
    parsed=list(reader)
    malformed={i for i,r in enumerate(parsed,2) if None in r or any(r.get(k) is None for k in FIELDS)}
    rows=[{k:r.get(k) or '' for k in FIELDS} for r in parsed];counts=Counter((r['case_id'],r['criterion']) for r in rows)
    answers={c['case_id']:c['answer'] for c in cases};issues=[];accepted=[]
    reviewers={r['reviewer'].strip() for r in rows if r['reviewer'].strip()}
    for number,r in enumerate(rows,2):
        errors=['CSV: thiếu hoặc thừa ô trên dòng'] if number in malformed else [];pair=(r['case_id'],r['criterion'])
        if pair not in expected:errors.append('case_id/criterion: sai mã')
        if counts[pair]>1:errors.append('case_id/criterion: trùng dòng; loại tất cả bản trùng')
        if r['packet_id']!=manifest['packet_id']:errors.append('packet_id: sai gói')
        if not r['reviewer'].strip() or len(reviewers)!=1:errors.append('reviewer: cần một người chấm thống nhất')
        if test_data and 'dữ liệu thử' not in r['reviewer'].casefold():errors.append('reviewer: phiếu thử phải ghi dữ liệu thử')
        if not test_data and any(x in r['reviewer'].casefold() for x in ('dữ liệu thử','codex')):errors.append('reviewer: dữ liệu thử/AI không là nhãn chuyên gia')
        if r['label'] not in rubric['labels']:errors.append('label: phải là present/absent/unclear')
        if r['seen_system_result'].strip().lower()!='no':errors.append('seen_system_result: chưa đáp ứng điều kiện độc lập')
        if not r['rationale'].strip():errors.append('rationale: thiếu lý do')
        # Citation format: C01.answer: exact quote. Quotes may also substantiate absence/uncertainty.
        prefix=r['case_id']+'.answer:'
        quote=r['citation'][len(prefix):].strip() if r['citation'].startswith(prefix) else ''
        if not quote or quote not in answers.get(r['case_id'],''):errors.append('citation: cần case_id.answer: và đoạn nguyên văn trong câu trả lời')
        try:
            start=datetime.fromisoformat(r['started_at']);end=datetime.fromisoformat(r['submitted_at'])
            now=datetime.now().astimezone()
            if start.utcoffset() is None or end.utcoffset() is None or end<start or end>now:raise ValueError()
        except (ValueError,TypeError):errors.append('started_at/submitted_at: cần giờ thực có múi giờ, đúng thứ tự, không ở tương lai')
        if errors:issues.append({'line':number,'case_id':r['case_id'],'criterion':r['criterion'],'errors':errors})
        else:accepted.append(r)
    missing=sorted(expected-set(counts))
    return {'packet_sha256':expected_sha,'rubric_version':rubric['version'],'csv_sha256':digest(raw),'expected_labels':27,'submitted_rows':len(rows),'structurally_valid':len(accepted),'missing_pairs':missing,'issues':issues,'rows':accepted,'test_data':test_data}

def receive(packet,returned,store,expected_sha=LOCKED_SHA,*,test_data=False,confirmed=False):
    result=validate(packet,returned,expected_sha,test_data)
    store=Path(store);store.mkdir(parents=True,exist_ok=True)
    lock=store/'intake.lock'
    fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    try:
        os.close(fd)
        ledger=store/'labels.json';state=json.loads(ledger.read_text(encoding='utf-8')) if ledger.exists() else {'packet_sha256':expected_sha,'test_data':test_data,'labels':{},'imports':[]}
        if state['packet_sha256']!=expected_sha or state['test_data']!=test_data:raise ValueError('Kho khác gói hoặc lẫn dữ liệu thử/thật.')
        original=store/(result['csv_sha256']+'.csv')
        if original.exists() and digest(original.read_bytes())!=result['csv_sha256']:raise ValueError('Bản lưu gốc không còn khớp hash.')
        if not original.exists():original.write_bytes(Path(returned).read_bytes())
        inserted=0;conflicts=[]
        if confirmed or test_data:
            for row in result['rows']:
                key='|'.join((row['reviewer'],row['case_id'],row['criterion']))
                previous=state['labels'].get(key)
                if previous and previous['row']!=row:
                    conflicts.append({'case_id':row['case_id'],'criterion':row['criterion'],'reason':'Nhãn đã khóa khác nội dung; giữ bản trước.'});continue
                if not previous:
                    state['labels'][key]={'row':row,'csv_sha256':result['csv_sha256']};inserted+=1
        if result['csv_sha256'] not in state['imports']:state['imports'].append(result['csv_sha256'])
        temp=store/'labels.pending.json';temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8');os.replace(temp,ledger)
        result.update(inserted=inserted,conflicts=conflicts,reviewer_confirmed=confirmed,stored_labels=len(state['labels']),expert_labels=0 if test_data else len({(v['row']['case_id'],v['row']['criterion']) for v in state['labels'].values()}),agreement=None,expert_seconds=None)
        return result
    finally:lock.unlink(missing_ok=True)

def comparison(packet,system,ledger,output,expected_sha=LOCKED_SHA):
    _,cases,rubric,_=load_packet(packet,expected_sha)
    system_sha=digest(Path(system).read_bytes())
    system=json.loads(Path(system).read_text(encoding='utf-8'))
    state=json.loads(Path(ledger).read_text(encoding='utf-8')) if ledger and Path(ledger).exists() else None
    if state and (state['packet_sha256']!=expected_sha or state['test_data']):raise ValueError('Không dùng kho thử hoặc khác gói để tính chuyên gia.')
    labels=state['labels'].values() if state else []
    result=[];agree=disagree=0;model_agree=model_disagree=0
    for c in cases:
        observation=system.get(digest(c['answer'].encode()))
        if observation and observation.get('question_sha256')!=digest(c['question'].encode()):observation=None
        for criterion in rubric['criteria']:
            experts=[x['row']['label'] for x in labels if x['row']['case_id']==c['case_id'] and x['row']['criterion']==criterion]
            expert=experts[0] if len(set(experts))==1 and experts else None
            keyword=observation.get('checks',{}).get(criterion) if observation else None
            model=observation.get('model_assessment',{}) if observation else {}
            quotes=[x['quote'] for x in model.get('raw',{}).get('evidence',[]) if x['criterion']==criterion]
            inspected=next((x for x in model.get('criterion_reviews',[]) if x['criterion']==criterion),None)
            evidence_status=(inspected['status'] if inspected else
                'NOT_CITED' if not quotes else 'INVALID_CITATION' if model.get('citations_valid') is False else 'UNVERIFIED_MEANING')
            if expert and isinstance(keyword,bool):
                if expert==('present' if keyword else 'absent'):agree+=1
                else:disagree+=1
            if expert and model.get('status')=='ADVISORY' and model.get('citations_valid') and quotes and (not inspected or inspected['status']=='SUPPORTED_ADVISORY'):
                if expert=='present':model_agree+=1
                else:model_disagree+=1
            result.append({'case_id':c['case_id'],'criterion':criterion,'answer':c['answer'],'keyword':keyword,'qwen_status':model.get('status'),'qwen_run_id':model.get('run_id'),'qwen_review':model.get('raw',{}).get('review'),'qwen_quotes':quotes,'qwen_citations_valid':model.get('citations_valid'),'qwen_proposed_label':'present' if quotes else None,'qwen_evidence_status':evidence_status,'qwen_rationale':inspected.get('rationale') if inspected else 'Qwen chưa viện dẫn; chưa kết luận thiếu ý.' if not quotes else 'Hồ sơ cũ chưa có kiểm tra ý nghĩa.','expert':expert})
    report={'packet_sha256':expected_sha,'system_results_sha256':system_sha,'rows':result,'valid_expert_labels':sum(x['expert'] is not None for x in result),'agreement_target':'keyword hints; Qwen omission is not an absent label','comparable':agree+disagree,'agreed':agree,'disagreed':disagree,'agreement':agree/(agree+disagree) if agree+disagree else None}
    report.update(qwen_comparable=model_agree+model_disagree,qwen_agreed=model_agree,qwen_disagreed=model_disagree,qwen_agreement=model_agree/(model_agree+model_disagree) if model_agree+model_disagree else None)
    output=Path(output);output.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    cells=lambda r:''.join('<td>'+html.escape(str(r[k] if r[k] is not None else 'Chưa có'))+'</td>' for k in ('case_id','criterion','answer','keyword','qwen_status','qwen_quotes','qwen_citations_valid','qwen_evidence_status','qwen_rationale','expert'))
    output.with_suffix('.html').write_text('<meta charset="utf-8"><title>AC06 · Điều phối viên</title><h1>AC06 · Chỉ mở sau khi người chấm đã khóa phiếu</h1><p>Trống nhãn chuyên gia không phải bất đồng. Qwen thiếu viện dẫn không suy thành nhãn absent. Trích đúng chữ chưa chứng minh đúng nghĩa; kiểm tra ý nghĩa từ mô hình vẫn cần người thẩm định.</p><table border="1"><tr><th>Ca</th><th>Ý</th><th>Câu gốc</th><th>Từ khóa</th><th>Qwen</th><th>Trích dẫn Qwen</th><th>Có nguyên văn</th><th>Trạng thái viện dẫn</th><th>Lý do</th><th>Chuyên gia</th></tr>'+''.join('<tr>'+cells(r)+'</tr>' for r in result)+'</table>',encoding='utf-8')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--packet',default='work/ac06-1210/Goi-cham-doc-lap-AC06-1210-v2.zip')
    p.add_argument('--packet-sha256',default=LOCKED_SHA)
    p.add_argument('--returned',required=True);p.add_argument('--store',required=True)
    p.add_argument('--test-data',action='store_true');p.add_argument('--confirm-reviewer',action='store_true')
    p.add_argument('--system-results');p.add_argument('--comparison-output')
    a=p.parse_args();r=receive(a.packet,a.returned,a.store,a.packet_sha256,test_data=a.test_data,confirmed=a.confirm_reviewer)
    if a.system_results and a.comparison_output:
        r['comparison']=comparison(a.packet,a.system_results,Path(a.store)/'labels.json',a.comparison_output,a.packet_sha256)
    print(json.dumps(r,ensure_ascii=False,indent=2))
    raise SystemExit(1 if r['issues'] or r['missing_pairs'] or r['conflicts'] else 0)
