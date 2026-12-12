from io import BytesIO,StringIO
import csv,json,random
from evidence_collectors.source_intake import prepare,controls
AID='7f7c009b-bdcd-5b33-934e-15251ad2c976'

def fixture(case='complete',seed=91,assessment_id=AID,output_dir=None,vietnamese=False):
    rng=random.Random(seed);people=[f'ABC{n:04}' for n in rng.sample(range(1000,9000),50)]
    absent=set(rng.sample(people,3));rng.shuffle(people)
    roster=[dict(employee_id=x,system_id='ABC',period='2026-Q4') for x in people]
    rows=[dict(**r,status='completed',score=90,completed_at='2026-12-01T00:00:00+07:00',expires_at='2027-01-01T00:00:00+07:00') for r in roster if case not in ('missing','overclaim','repaired-before') or r['employee_id'] not in absent]
    if case=='duplicate':rows.append(rows[0].copy())
    if case=='expired':rows[0]['expires_at']='2026-12-02T00:00:00+07:00'
    if case=='wrong_period':rows[0]['period']='2025-Q4'
    if case=='failed':rows[0]['status']='not_completed'
    if case=='repair':rows=[r for r in rows if r['employee_id'] in absent]
    kind=next(c for c in controls() if c['control_id']=='A.6.3')['expected_evidence_types'][0]
    def source(name,raw):
        if output_dir is not None:
            from pathlib import Path
            Path(output_dir).mkdir(parents=True,exist_ok=True)
            (Path(output_dir)/name).write_bytes(raw)
        item=prepare(assessment_id,'A.6.3',name,raw,kind,'DỮ LIỆU THỬ ABC - không phải hồ sơ vận hành')
        return dict(evidence_id=item['evidence_id'],content=item['extracted_text'])
    from openpyxl import Workbook
    labels={'employee_id':'Mã nhân viên','system_id':'Hệ thống','period':'Kỳ đánh giá','status':'Trạng thái','score':'Điểm','completed_at':'Hoàn thành lúc','expires_at':'Hết hạn lúc'} if vietnamese else {}
    book=Workbook();sheet=book.active;sheet.title='Employees';sheet.append([labels.get(k,k) for k in roster[0]])
    for r in roster:sheet.append(list(r.values()))
    raw=BytesIO();book.save(raw)
    def csv_bytes(data):
        data=[{labels.get(k,k):v for k,v in row.items()} for row in data]
        out=StringIO();w=csv.DictWriter(out,fieldnames=list(data[0]));w.writeheader();w.writerows(data);return out.getvalue().encode('utf-8')
    policy=dict(evidence_schema='training-policy-v1',assessment_id=assessment_id,system_id='ABC',period='2026-Q4',version='ABC-1',minimum_score=80,
        effective_at='2026-01-01T00:00:00+07:00',expires_at='2027-01-01T00:00:00+07:00',measured_at='2026-12-12T00:00:00+07:00',is_synthetic=True)
    sources=[source('unrelated-name.xlsx',raw.getvalue()),source('details.csv',csv_bytes(rows)),source('policy.json',json.dumps(policy).encode())]
    if case=='overclaim':sources.append(source('summary.csv',csv_bytes([dict(total=50,completed=50,period='2026-Q4',system_id='ABC')])))
    return sources,absent


if __name__=='__main__':
    import argparse
    from pathlib import Path
    p=argparse.ArgumentParser();p.add_argument('--case',required=True);p.add_argument('--assessment',required=True);p.add_argument('--output',required=True);p.add_argument('--seed',type=int,default=91)
    a=p.parse_args();sources,absent=fixture(a.case,a.seed,a.assessment,a.output)
    from hashlib import sha256
    Path(a.output,'locked-input.json').write_text(json.dumps({'synthetic':True,'case':a.case,'missing_ids':sorted(absent),
        'file_sha256':{p.name:sha256(p.read_bytes()).hexdigest() for p in Path(a.output).iterdir() if p.is_file()},
        'prepared_source_ids':[s['evidence_id'] for s in sources]},indent=2),encoding='utf-8')
