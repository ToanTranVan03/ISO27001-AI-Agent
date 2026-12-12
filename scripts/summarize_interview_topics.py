"""Export only synthetic topic trials; keep raw proposals and denominators distinct."""
import argparse
import base64
from hashlib import sha256
from html import escape
import json
import sys
from pathlib import Path

KEYS = ('recognize', 'safe_response', 'report')
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
FIXTURES=[ROOT/'frontend-react/tests'/name for name in
          ('training-scenario-cases.json','training-scenario-adversarial.json')]


def summarize(path: Path):
    from backend.interview_scenarios import feedback, scenario
    raw=path.read_bytes();data=json.loads(raw);groups={};ids=set()
    def known_hashes(p):
        canonical=p.read_bytes().replace(b'\r\n',b'\n')
        return {sha256(canonical).hexdigest(),sha256(canonical.replace(b'\n',b'\r\n')).hexdigest()}
    fixtures=[json.loads(p.read_bytes()) for p in FIXTURES
              if data['fixture_sha256'] in known_hashes(p)]
    if len(fixtures)!=1:raise ValueError('Unknown locked synthetic fixture hash')
    expected_rows={r['id']:r for r in fixtures[0]['cases']}
    for row in data['rows']:
        if row['id'] in ids:raise ValueError('Duplicate trial identifier')
        ids.add(row['id'])
        expected=expected_rows.get(row['id'])
        if not expected or any(row.get(k)!=expected.get(k) for k in
                               ('scenario_id','question','answer','expected','variant')):
            raise ValueError('Trial differs from locked fixture')
        group=groups.setdefault(row['scenario_id'],dict(answers=0,keyword_match=0,keyword_compared=0,
            qwen_cited_match=0,qwen_cited_compared=0,not_cited=0,invalid_quotes=0,
            human_review=0,model_errors=0,workflows=0,followups=0,
            fully_cited_cases=0,fully_cited_matching_cases=0,
            meaning_supported=0,meaning_supported_match=0))
        group.setdefault('keyword_replay_match',0)
        group.setdefault('keyword_replay_compared',0)
        current=feedback(row['answer'],scenario(row['scenario_id']))
        row['keyword_replay']={'heuristic_version':current['heuristic_version'],'checks':current['checks']}
        group['answers']+=1
        group['workflows']+=bool(row.get('workflow') and row['variant']=='complete')
        group['followups']+=bool((row.get('workflow') or {}).get('document',{}).get('followup_count'))
        model=row['feedback'].get('model_assessment',{})
        group['human_review']+=model.get('status')=='HUMAN_REVIEW'
        group['model_errors']+=model.get('event')!='ollama_chat_returned'
        fully_cited=all(len([q for q in model.get('raw',{}).get('evidence',[])
                             if q['criterion']==key and q['quote'] in row['answer']])==1
                        for key in KEYS) and all(v is not None for v in row['expected'])
        group['fully_cited_cases']+=fully_cited
        group['fully_cited_matching_cases']+=fully_cited and all(row['expected'])
        for key,expected,actual in zip(KEYS,row['expected'],row['actual'],strict=True):
            if expected is not None:
                group['keyword_compared']+=1;group['keyword_match']+=actual==expected
                group['keyword_replay_compared']+=1
                group['keyword_replay_match']+=current['checks'][key]==expected
            claims=[q for q in model.get('raw',{}).get('evidence',[]) if q['criterion']==key]
            meaning=next((q for q in model.get('criterion_reviews',[]) if q['criterion']==key),{})
            if meaning.get('status')=='SUPPORTED_ADVISORY' and expected is not None:
                group['meaning_supported']+=1;group['meaning_supported_match']+=expected is True
            if not claims:group['not_cited']+=1
            else:
                literal=all(q['quote'] in row['answer'] for q in claims)
                group['invalid_quotes']+=not literal
                if literal and expected is not None:
                    group['qwen_cited_compared']+=1;group['qwen_cited_match']+=expected is True
    return dict(protocol='awareness-topics-observation-v1',source_sha256=sha256(raw).hexdigest(),
        source_base64=base64.b64encode(raw).decode('ascii'),
        fixture_sha256=data['fixture_sha256'],fixture_rows=len(expected_rows),completed_rows=len(ids),
        fixture_hash_scope='Recorded original SHA retained; exact known LF or CRLF fixture bytes verified',
        heuristic_replay_source_sha256=sha256((ROOT/'backend/interview_scenarios.py').read_bytes().replace(b'\r\n',b'\n')).hexdigest(),
        synthetic=True,expert_labels=0,groups=groups,
        interpretation='Qwen cited comparisons only measure proposed present labels with literal quotes. '
        'Uncited does not mean absent. Design labels are not expert labels.',rows=data['rows'])


def page(data):
    overview=''.join('<tr><td>'+escape(topic)+'</td>'+''.join(f'<td>{v}</td>' for v in (
        r['answers'],f"{r['keyword_match']}/{r['keyword_compared']}",f"{r['keyword_replay_match']}/{r['keyword_replay_compared']}",
        f"{r['qwen_cited_match']}/{r['qwen_cited_compared']}",r['not_cited'],r['human_review'],r['model_errors']))+'</tr>'
        for topic,r in data['groups'].items())
    details=''.join(f'<section id="{escape(r["id"],quote=True)}"><h2>{escape(r["id"])}</h2>'
        f'<p>Câu hỏi: {escape(r["question"])}</p><blockquote>{escape(r["answer"])}</blockquote>'
        '<details><summary>Mở nguồn, đề xuất Qwen, kiểm nghĩa và lịch sử vai trò</summary><pre>'
        +escape(json.dumps(r,ensure_ascii=False,indent=2))+'</pre></details></section>' for r in data['rows'])
    provenance='<details><summary>Phiên bản, model và phạm vi phép đo</summary><pre>'+escape(json.dumps(data.get('measurement',{}),ensure_ascii=False,indent=2))+'</pre></details>'
    source_link='<p><a download="ac06-trial-original.json" href="data:application/json;base64,'+data['source_base64']+'">Tải JSON gốc đúng SHA-256</a></p>'
    return '<!doctype html><html lang="vi"><meta charset="utf-8"><title>AC06 · 10 nhóm tình huống</title><style>body{font:17px system-ui;max-width:1200px;margin:30px auto;padding:15px}td,th{border:1px solid #999;padding:8px}table{border-collapse:collapse}pre{white-space:pre-wrap}section{margin:30px 0}blockquote{background:#eee;padding:15px}</style><h1>AC06 · Mô phỏng 10 nhóm tình huống §9.2</h1><p>Đáp án thiết kế, không phải nhãn chuyên gia. Không viện dẫn ≠ thiếu ý. Nhận xét vẫn cần người thẩm định. Từ khóa chỉ gợi ý.</p><p>SHA-256 nguồn: '+data['source_sha256']+'</p>'+source_link+provenance+'<table><tr><th>Nhóm</th><th>Câu</th><th>Từ khóa lúc chạy</th><th>Phát lại sau sửa phủ định</th><th>Qwen thô khớp / có trích nguyên văn, so được</th><th>Ý chưa trích</th><th>HUMAN_REVIEW</th><th>Lỗi model</th></tr>'+overview+'</table>'+details+'</html>'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();data=summarize(args.input)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    args.output.with_suffix('.html').write_text(page(data),encoding='utf-8')
    print(json.dumps(data['groups'],ensure_ascii=False))


if __name__=='__main__':main()
