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

def paired_scores(pairs):
    """Exact agreement and macro-F1 on the union of observed and predicted labels."""
    pairs = list(pairs)
    scores = {}
    for label in sorted({item for pair in pairs for item in pair}):
        support = sum(ref == label for ref, _ in pairs)
        predicted = sum(pred == label for _, pred in pairs)
        hits = sum(ref == pred == label for ref, pred in pairs)
        scores[label] = {"reference": support, "predicted": predicted,
                         "f1": 2 * hits / (support + predicted)}
    hits = sum(ref == pred for ref, pred in pairs)
    return {"n": len(pairs), "matches": hits, "mismatches": len(pairs) - hits,
            "agreement": hits / len(pairs) if pairs else None,
            "macro_f1": sum(v["f1"] for v in scores.values()) / len(scores) if scores else None,
            "classes": scores}


def intake_metrics(rows, labels, test_data):
    metrics = {}
    for key in ("keyword_label", "qwen_proposed_label", "advisory_label"):
        metrics[key] = paired_scores((r["reviewer_label"], r[key]) for r in rows
                                     if r["reviewer_label"] and r[key] is not None)
    spans = {}
    for entry in labels:
        row = entry["row"]
        spans.setdefault(row["reviewer"], []).append(
            (datetime.fromisoformat(row["started_at"]), datetime.fromisoformat(row["submitted_at"])))
    elapsed = {name: (max(end for _, end in times) - min(start for start, _ in times)).total_seconds()
               for name, times in spans.items()}
    return {"paired_metrics": metrics, "reviewer_window_seconds": elapsed,
            "expert_seconds": next(iter(elapsed.values())) if len(elapsed) == 1 and not test_data else None,
            "timing_comparable": False,
            "uncited": sum(r["system_available"] and r["qwen_evidence_status"] == "NOT_CITED" for r in rows),
            "unavailable_system_rows": sum(not r["system_available"] for r in rows)}


def comparison(packet,system,ledger,output,expected_sha=LOCKED_SHA,*,test_data=False):
    _,cases,rubric,_=load_packet(packet,expected_sha)
    system_sha=digest(Path(system).read_bytes())
    system=json.loads(Path(system).read_text(encoding='utf-8'))
    state=json.loads(Path(ledger).read_text(encoding='utf-8')) if ledger and Path(ledger).exists() else None
    if state and (state['packet_sha256']!=expected_sha or state['test_data']!=test_data):raise ValueError('Kho khác gói hoặc chế độ thử/thật không khớp; không dùng kho thử để tính chuyên gia.')
    labels=state['labels'].values() if state else []
    result=[];agree=disagree=0;model_agree=model_disagree=0
    for c in cases:
        observation=system.get(digest(c['answer'].encode()))
        if observation and observation.get('question_sha256')!=digest(c['question'].encode()):observation=None
        for criterion in rubric['criteria']:
            returned=[x['row'] for x in labels if x['row']['case_id']==c['case_id'] and x['row']['criterion']==criterion]
            experts=[x['label'] for x in returned]
            expert=experts[0] if len(set(experts))==1 and experts else None
            reviewer=returned[0] if expert else None
            keyword=observation.get('checks',{}).get(criterion) if observation else None
            model=observation.get('model_assessment',{}) if observation else {}
            quotes=[x['quote'] for x in model.get('raw',{}).get('evidence',[]) if x['criterion']==criterion]
            inspected=next((x for x in model.get('criterion_reviews',[]) if x['criterion']==criterion),None)
            literal=all(q in c['answer'] for q in quotes) if quotes else None
            evidence_status=(inspected['status'] if inspected else
                'NOT_CITED' if not quotes else 'INVALID_CITATION' if not literal else 'UNVERIFIED_MEANING')
            if expert and isinstance(keyword,bool):
                if expert==('present' if keyword else 'absent'):agree+=1
                else:disagree+=1
            keyword_label = ('present' if keyword else 'absent') if isinstance(keyword, bool) else None
            advisory_label = None
            if expert and model.get('status')=='ADVISORY' and model.get('citations_valid') and quotes and (not inspected or inspected['status']=='SUPPORTED_ADVISORY'):
                advisory_label = 'present'
                if expert=='present':model_agree+=1
                else:model_disagree+=1
            raw_match=(expert=='present') if expert and quotes else None
            reason=('Chưa so được: Qwen chưa viện dẫn, không suy thành absent.' if not quotes else
                'Chưa có nhãn trên phiếu để so.' if expert is None else
                'Nhãn phiếu khớp đề xuất thô; vẫn phải kiểm căn cứ.' if raw_match else
                'Nhãn phiếu khác đề xuất thô Có ý; đọc lý do trên phiếu và câu gốc, không tự thay nhãn.')
            result.append({'case_id':c['case_id'],'criterion':criterion,'question':c['question'],'answer':c['answer'],'keyword':keyword,'qwen_status':model.get('status'),'qwen_run_id':model.get('run_id'),'qwen_review':model.get('raw',{}).get('review'),'qwen_quotes':quotes,'qwen_citations_valid':model.get('citations_valid'),'qwen_quote_literal_valid':literal,'qwen_proposed_label':'present' if quotes else None,'qwen_evidence_status':evidence_status,'qwen_rationale':inspected.get('rationale') if inspected else 'Qwen chưa viện dẫn; chưa kết luận thiếu ý.' if not quotes else 'Hồ sơ cũ chưa có kiểm tra ý nghĩa.','expert':expert if not test_data else None,'reviewer_label':expert,'reviewer':reviewer['reviewer'] if reviewer else None,'reviewer_citation':reviewer['citation'] if reviewer else None,'reviewer_rationale':reviewer['rationale'] if reviewer else None,'qwen_raw':model.get('raw'),'raw_match':raw_match,'comparison_reason':reason})
            result[-1].update(keyword_label=keyword_label, advisory_label=advisory_label,
                              system_available=bool(observation))
            if not observation:
                result[-1].update(qwen_rationale="Không ghép được snapshot đúng câu hỏi và câu trả lời.",
                                  comparison_reason="Chưa có dữ liệu hệ thống tương ứng để so.")
    valid=sum(x['reviewer_label'] is not None for x in result)
    raw_pairs=[x for x in result if x['raw_match'] is not None]
    report={'packet_sha256':expected_sha,'system_results_sha256':system_sha,'rows':result,'test_data':test_data,'valid_labels':valid,'valid_test_labels':valid if test_data else 0,'valid_expert_labels':valid if not test_data else 0,'expert_agreement':agree/(agree+disagree) if agree+disagree and not test_data else None,'agreement_target':'keyword hints; Qwen omission is not an absent label','comparable':agree+disagree,'agreed':agree,'disagreed':disagree,'agreement':agree/(agree+disagree) if agree+disagree else None,'qwen_raw_comparable':len(raw_pairs),'qwen_raw_agreed':sum(x['raw_match'] for x in raw_pairs),'qwen_raw_disagreed':sum(not x['raw_match'] for x in raw_pairs)}
    report.update(qwen_comparable=model_agree+model_disagree,qwen_agreed=model_agree,qwen_disagreed=model_disagree,qwen_agreement=model_agree/(model_agree+model_disagree) if model_agree+model_disagree else None)
    report.update(intake_metrics(result, labels, test_data))
    report.update(rubric_version=rubric['version'],rubric=rubric)
    output=Path(output);output.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    write_comparison_html(output.with_suffix('.html'),report)
    return report


def write_comparison_html(output,report):
    esc=lambda value:html.escape(str(value if value is not None else 'Chưa có'))
    rows=[]
    for r in report['rows']:
        evidence=(f'<details id="{esc(r["case_id"])}-{esc(r["criterion"])}"><summary>Mở bằng chứng {esc(r["case_id"])} · {esc(r["criterion"])}</summary>'
            f'<p>Câu hỏi: {esc(r["question"])}</p><blockquote>{esc(r["answer"])}</blockquote>'
            f'<p>Người ghi phiếu: {esc(r["reviewer"])} · Nhãn: {esc(r["reviewer_label"])}</p>'
            f'<p>Viện dẫn trên phiếu: {esc(r["reviewer_citation"])}</p><p>Lý do trên phiếu: {esc(r["reviewer_rationale"])}</p>'
            f'<p>Mã nhận xét Qwen: {esc(r["qwen_run_id"])}</p><pre>{esc(json.dumps(r["qwen_raw"],ensure_ascii=False,indent=2))}</pre></details>')
        rows.append('<tr>'+''.join('<td>'+esc(r[k])+'</td>' for k in ('case_id','criterion','reviewer_label','keyword','qwen_proposed_label','qwen_status','qwen_evidence_status'))+'<td>'+esc(r['comparison_reason'])+'<br>'+esc(r['qwen_rationale'])+'</td><td>'+evidence+'</td></tr>')
    mode='DỮ LIỆU THỬ — không tính nhãn chuyên gia' if report['test_data'] else 'Đối chiếu phiếu đã tiếp nhận'
    summaries = []
    for name, key in (("Từ khóa", "keyword_label"), ("Qwen thô có trích dẫn", "qwen_proposed_label"),
                      ("Qwen ADVISORY", "advisory_label")):
        score = report["paired_metrics"][key]
        rate = f'{score["agreement"]:.2%}' if score["n"] else "—"
        f1 = f'{score["macro_f1"]:.4f}' if score["n"] else "—"
        summaries.append(f'<tr><th>{name}</th><td>{score["n"]}</td><td>{score["matches"]}</td>'
                         f'<td>{score["mismatches"]}</td><td>{rate}</td><td>{f1}</td></tr>')
    text=('<!doctype html><html lang="vi"><meta charset="utf-8"><title>AC06 · Đối chiếu phiếu</title>'
        '<style>body{font:16px/1.5 Arial;margin:24px}table{border-collapse:collapse;width:100%}td,th{border:1px solid #cbd5e1;padding:10px;text-align:left;vertical-align:top}pre{white-space:pre-wrap}blockquote{margin:8px 0;border-left:3px solid #64748b;padding:8px}summary{cursor:pointer;color:#075da8}td:last-child{min-width:280px}</style>'
        f'<h1>AC06 · {mode}</h1><p>Nhãn tham chiếu: {report["valid_labels"]}/27 · Nhãn chuyên gia thật: {report["valid_expert_labels"]}/27.</p>'
        '<table><tr><th>Phương pháp</th><th>So được</th><th>Khớp</th><th>Khác</th><th>Đồng ý</th><th>Macro-F1</th></tr>'
        + ''.join(summaries) + '</table>'
        '<p>Macro-F1 lấy trung bình các lớp xuất hiện ở ít nhất một phía trong các cặp so được. Đề xuất thô chỉ xét ý có trích dẫn, kể cả khi cần rà nghĩa. Mẫu số khác nhau không dùng để xếp hạng.</p>'
        f'<p>Qwen chưa viện dẫn {report["uncited"]} ý. Không ghép được snapshot {report["unavailable_system_rows"]} ý. '
        f'Khoảng thời gian chuyên gia (giây) {esc(report["expert_seconds"])}. Tính từ lúc bắt đầu đến lúc nộp của một người, không cộng thời gian lặp trên các dòng hay so tốc độ với AI.</p>'
        f'<p>Từ khóa khớp {report["agreed"]}/{report["comparable"]}; đề xuất thô Qwen khớp {report["qwen_raw_agreed"]}/{report["qwen_raw_comparable"]}; nhận xét Qwen ADVISORY so được {report["qwen_comparable"]}.</p>'
        '<p>Chỉ mở sau khi người chấm khóa phiếu. Qwen chưa viện dẫn không có nghĩa người trả lời thiếu ý. Nhãn khớp vẫn cần kiểm căn cứ; HUMAN_REVIEW chưa phải kết luận của người thẩm định.</p>'
        f'<details><summary>Mở rubric đã khóa</summary><pre>{esc(json.dumps(report["rubric"],ensure_ascii=False,indent=2))}</pre></details>'
        f'<p>SHA-256 snapshot hệ thống: <code>{esc(report["system_results_sha256"])}</code> · <a href="{esc(output.with_suffix(".json").name)}">Mở JSON đối chiếu đầy đủ</a></p>'
        '<table><tr><th>Ca</th><th>Ý</th><th>Nhãn phiếu</th><th>Từ khóa</th><th>Đề xuất thô Qwen</th><th>Qwen đã lưu</th><th>Viện dẫn</th><th>Giải thích</th><th>Mở nguồn và phiếu</th></tr>'+''.join(rows)+'</table></html>')
    output.write_text(text,encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--packet',default='work/ac06-1210/Goi-cham-doc-lap-AC06-1210-v2.zip')
    p.add_argument('--packet-sha256',default=LOCKED_SHA)
    p.add_argument('--returned',required=True);p.add_argument('--store',required=True)
    p.add_argument('--test-data',action='store_true');p.add_argument('--confirm-reviewer',action='store_true')
    p.add_argument('--system-results');p.add_argument('--comparison-output')
    a=p.parse_args();r=receive(a.packet,a.returned,a.store,a.packet_sha256,test_data=a.test_data,confirmed=a.confirm_reviewer)
    if a.system_results and a.comparison_output:
        r['comparison']=comparison(a.packet,a.system_results,Path(a.store)/'labels.json',a.comparison_output,a.packet_sha256,test_data=a.test_data)
    print(json.dumps(r,ensure_ascii=False,indent=2))
    raise SystemExit(1 if r['issues'] or r['missing_pairs'] or r['conflicts'] else 0)
