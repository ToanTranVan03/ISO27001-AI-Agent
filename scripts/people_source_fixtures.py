"""Synthetic HR export files, not employee or professional evidence."""
import argparse,csv,json,random
from hashlib import sha256
from pathlib import Path
from io import BytesIO
from docx import Document
from agent_core.people_sources import ROLES


def create(cid,aid,output,case='complete',seed=42,employment_started_at=None):
    folder=Path(output);folder.mkdir(parents=True,exist_ok=False);rng=random.Random(seed)
    people=[f'TEST-{n}' for n in rng.sample(range(1000,9999),3)];rng.shuffle(people)
    common=dict(system_id='ABC',period='2026-Q4');rows=[dict(employee_id=p,**common) for p in people]
    at='2026-12-12T00:00:00+07:00';old='2026-12-01T00:00:00+07:00';end='2027-01-01T00:00:00+07:00'
    policy=dict(evidence_schema='people-source-policy-v1',control_id=cid,assessment_id=aid,**common,version='HR-1',is_synthetic=True,
        measured_at=at,effective_at='2026-01-01T00:00:00+07:00',expires_at=end,sources={},
        required_security_phrases=['Bảo vệ thông tin theo phạm vi được cấp quyền'],publication_phrase='Đã ban hành',
        remote_policy_phrase='Làm việc từ xa qua VPN và thiết bị được bảo vệ',form_version='FORM-1',report_channel='Kênh báo cáo nội bộ',recipient_id='TRIAL-SOC')
    files={}
    def document(role,text):
        doc=Document();doc.add_paragraph('DỮ LIỆU MÔ PHỎNG · '+policy['version'])
        for line in text.splitlines():doc.add_paragraph(line)
        raw=BytesIO();doc.save(raw);files[role+'.docx']=raw.getvalue();policy['sources'][role]=sha256(raw.getvalue()).hexdigest()
    def record(index,**extra):return dict(employee_id=people[index],**common,**extra)
    data={}
    if cid=='A.6.1':
        if employment_started_at:
            for row in rows:row['employment_started_at']=employment_started_at
        data['screenings']=[record(i,screening_reference='SCREEN-'+str(i),screened_at=old) for i in range(3)]
        data['hr_reviews']=[record(i,screening_reference='SCREEN-'+str(i),reviewer_id='TRIAL-HR',reviewed_at=old) for i in range(3)]
        if case=='bad':data['hr_reviews'][0]['screening_reference']='OTHER-RECORD'
    elif cid=='A.6.2':
        document('template',policy['required_security_phrases'][0])
        data['contracts']=[record(i,document_sha256=policy['sources']['template'],signature_status='signed',signature_reference='SIGN-'+str(i),signed_at=old,signer_id=people[i]) for i in range(3)]
        if case=='bad':data['contracts'][0]['signature_status']='not_signed'
    elif cid=='A.6.4':
        document('procedure',policy['publication_phrase'])
        data['acknowledgements']=[record(i,receipt_id='ACK-'+str(i),received_at=old,procedure_version=policy['version']) for i in range(3)]
        if case=='bad':data['acknowledgements'][0]['procedure_version']='OLD-VERSION'
    elif cid=='A.6.5':
        for i,row in enumerate(rows):row.update(assigned_asset_ids='LAPTOP-'+str(i),account_id='ACCOUNT-'+str(i))
        data['returns']=[record(i,asset_id=rows[i]['assigned_asset_ids'],receipt_id='RETURN-'+str(i),return_status='returned',observed_at=old,effective_at=old,expires_at=end) for i in range(3)]
        data['disabled_accounts']=[record(i,account_id=rows[i]['account_id'],status='disabled',disabled_at=old) for i in range(3)]
        if case=='bad':data['disabled_accounts'][0]['status']='active'
    elif cid=='A.6.6':
        document('template','NDA-1 · cam kết bảo mật mô phỏng')
        data['ndas']=[record(i,signature_status='signed',signature_reference='NDA-SIGN-'+str(i),signer_id=people[i],signed_at=old,document_version='NDA-1',document_sha256=policy['sources']['template'],effective_at=old,expires_at=end) for i in range(3)]
        if case=='bad':data['ndas'][0]['expires_at']='2026-12-02T00:00:00+07:00'
    elif cid=='A.6.7':
        document('remote_policy',policy['remote_policy_phrase'])
        for i,row in enumerate(rows):row['device_id']='DEVICE-'+str(i)
        data['devices']=[record(i,device_id=rows[i]['device_id'],encryption='enabled',vpn='enabled',measured_at=old) for i in range(3)]
        if case=='bad':data['devices'][0]['encryption']='disabled'
    elif cid=='A.6.8':
        document('form',policy['form_version']+'\n'+policy['report_channel'])
        for i,row in enumerate(rows):row.update(event_id='EVENT-'+str(i),reported_at=old)
        data['receiver_log']=[dict(event_id=rows[i]['event_id'],sender_id=people[i],**common,recipient_id='TRIAL-SOC',received_at=old,receiver_reference='RX-'+str(i)) for i in range(3)]
        if case=='bad':data['receiver_log'][0]['sender_id']='DIFFERENT-SENDER'
    else:raise ValueError('Unknown HR adapter')
    if case=='missing':
        role=next(iter(data));data[role]=data[role][1:]
    data['roster']=rows
    for role,values in data.items():
        path=folder/(role+'.csv')
        with path.open('w',encoding='utf-8',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(values[0]));writer.writeheader();writer.writerows(values)
        policy['sources'][role]=sha256(path.read_bytes()).hexdigest()
    for name,raw in files.items():(folder/name).write_bytes(raw)
    (folder/'policy.json').write_text(json.dumps(policy,ensure_ascii=False,indent=2),encoding='utf-8')
    return policy


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--control',choices=ROLES,required=True);p.add_argument('--assessment',required=True);p.add_argument('--output',required=True);p.add_argument('--case',choices=['complete','bad','missing'],default='complete');p.add_argument('--seed',type=int,default=42);p.add_argument('--employment-start',default='2026-12-05T00:00:00+07:00');a=p.parse_args();create(a.control,a.assessment,a.output,a.case,a.seed,a.employment_start)
