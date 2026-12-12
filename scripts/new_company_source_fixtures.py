"""Frozen design labels for new organizations; never sent to the selector."""
import csv,json,random
from io import StringIO,BytesIO
from openpyxl import Workbook
from evidence_collectors.source_intake import prepare,controls
from scripts.training_source_fixtures import AID

def dataset(size,case,assessment_id=AID,output=None):
    if type(size) is not int or not 2<=size<=500:raise ValueError('Synthetic company size must be 2..500')
    if case not in {'complete','violation','missing','duplicate','expired','wrong_person','wrong_period','overclaim','conflicting','repair_still_failed'}:raise ValueError('Unknown locked case')
    rng=random.Random(12000+size);ids=rng.sample(range(10000,99000),size);company='LAB-ORION-'+str(size);period='2026-12'
    roster=[{'Staff ID':'EMP-'+str(i),'System':company,'Assessment Period':period,'Department':'TEAM-'+str(i%4)} for i in ids]
    rows=[{**r,'Course Status':'completed','Training Score':91,'Completion Time':'2026/12/10 00:00:00+07:00','Expiry Time':'2027/01/01 00:00:00+07:00'} for r in roster];target=rng.randrange(size)
    if case in ('violation','repair_still_failed'):rows[target]['Training Score']=20
    if case in ('missing','overclaim'):rows.pop(target)
    if case=='duplicate':rows.append(rows[target].copy())
    if case=='conflicting':rows.append({**rows[target],'Course Status':'not_completed'})
    if case=='expired':rows[target]['Expiry Time']='2026/12/11 00:00:00+07:00'
    if case=='wrong_person':rows[target]['Staff ID']='NOT-IN-ROSTER'
    if case=='wrong_period':rows[target]['Assessment Period']='2025-12'
    rng.shuffle(roster);rng.shuffle(rows);fields=list(roster[0]);rng.shuffle(fields);book=Workbook();sheet=book.active;sheet.title='Orion';sheet.append(fields)
    for row in roster:sheet.append([row[k] for k in fields])
    buffer=BytesIO();book.save(buffer);files={'people.xlsx':buffer.getvalue()}
    fields=list(rows[0]);rng.shuffle(fields);stream=StringIO();writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows);files['courses.csv']=stream.getvalue().encode()
    policy=dict(evidence_schema='training-policy-v1',assessment_id=assessment_id,system_id=company,period=period,version='ORION-LOCKED-1',minimum_score=80,effective_at='2026-01-01T00:00:00+07:00',expires_at='2027-01-01T00:00:00+07:00',measured_at='2026-12-12T00:00:00+07:00',is_synthetic=True);files['policy.json']=json.dumps(policy).encode()
    if case=='overclaim':files['summary.csv']=('total,completed,period,system_id\n'+str(size)+','+str(size)+','+period+','+company+'\n').encode()
    kind=next(c for c in controls() if c['control_id']=='A.6.3')['expected_evidence_types'][0]
    if output:
        from pathlib import Path
        directory=Path(output);directory.mkdir(parents=True,exist_ok=False)
        for name,raw in files.items():(directory/name).write_bytes(raw)
    return [dict(evidence_id=(p:=prepare(assessment_id,'A.6.3',name,raw,kind,'Synthetic new company acceptance'))['evidence_id'],content=p['extracted_text']) for name,raw in files.items()]

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--size',type=int,required=True);p.add_argument('--case',required=True);p.add_argument('--assessment',required=True);p.add_argument('--output',required=True);a=p.parse_args();dataset(a.size,a.case,a.assessment,a.output)

