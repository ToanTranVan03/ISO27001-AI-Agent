"""Fifty synthetic training records plus original question paper/submissions."""
import argparse,csv,json
from pathlib import Path
from io import StringIO
from hashlib import sha256
from docx import Document
from scripts.training_source_fixtures import fixture


def create(cid,assessment,output,case='complete',seed=42):
    if cid!='A.6.3':raise ValueError('Training awareness fixture only')
    folder=Path(output);folder.mkdir(parents=True,exist_ok=False)
    sources,_=fixture('missing' if case=='missing' else 'complete',seed,assessment,folder)
    from agent_core.training_sources import table
    roster=table(json.loads(sources[0]['content']))
    policy_path=folder/'policy.json';policy=json.loads(policy_path.read_text());policy['evidence_schema']='training-policy-v2';policy_path.write_text(json.dumps(policy),encoding='utf-8')
    questions=[('Q01','Bạn cần xác minh người yêu cầu trước khi cung cấp thông tin như thế nào?'),('Q02','Khi gặp thư nghi lừa đảo, bạn báo qua kênh nào?'),('Q03','Khi rời máy tại bàn làm việc, bạn bảo vệ màn hình ra sao?')]
    doc=Document();doc.add_paragraph('DỮ LIỆU MÔ PHỎNG · bộ đề nhận thức ABC, không phải phiếu chuyên gia AC06')
    grid=doc.add_table(rows=1,cols=2);grid.rows[0].cells[0].text='question_id';grid.rows[0].cells[1].text='question_text'
    for qid,text in questions:
        cells=grid.add_row().cells;cells[0].text=qid;cells[1].text=text
    doc.save(folder/'question-paper.docx')
    answers={'Q01':'Tôi xác minh lại qua đầu mối đã biết.','Q02':'Tôi báo cho bộ phận ATTT qua kênh nội bộ.','Q03':'Tôi khóa màn hình trước khi rời bàn.'}
    rows=[]
    for person,_ in roster:
        for qid,_ in questions:rows.append(dict(employee_id=person['employee_id'],system_id='ABC',period='2026-Q4',quiz_id='QUIZ-ABC-1',attempt_id='ATTEMPT-'+person['employee_id'],question_id=qid,answer=answers[qid],submitted_at='2026-12-02T00:00:00+07:00'))
    if case=='bad':rows[0]['answer']=''
    stream=StringIO();writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows);(folder/'quiz-responses.csv').write_text(stream.getvalue(),encoding='utf-8',newline='')
    registry=dict(evidence_schema='awareness-test-register-v1',assessment_id=assessment,control_id=cid,system_id='ABC',period='2026-Q4',quiz_id='QUIZ-ABC-1',version='QUIZ-1',effective_at=policy['effective_at'],expires_at=policy['expires_at'],required_question_ids=[q for q,_ in questions],sources={role:sha256((folder/name).read_bytes()).hexdigest() for role,name in [('question_paper','question-paper.docx'),('responses','quiz-responses.csv')]},is_synthetic=True)
    (folder/'quiz-register.json').write_text(json.dumps(registry),encoding='utf-8')
    return policy


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--control',default='A.6.3');p.add_argument('--assessment',required=True);p.add_argument('--output',required=True);p.add_argument('--case',default='complete',choices=['complete','bad','missing']);p.add_argument('--seed',type=int,default=42);a=p.parse_args();create(a.control,a.assessment,a.output,a.case,a.seed)
