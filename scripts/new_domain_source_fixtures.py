"""New source layouts for two representative controls; no real endpoint operations."""
from pathlib import Path
from hashlib import sha256
import json,csv,re,argparse
from openpyxl import load_workbook
from docx import Document


def create(cid,aid,output,case='complete',seed=42):
    if cid=='A.7.4':from scripts.physical_source_fixtures import create as base
    elif cid=='A.8.19':from scripts.technical_source_fixtures import create as base
    else:raise ValueError('Only the two locked representative controls are supported')
    base(cid,aid,output,case,seed+90000);root=Path(output);policy_path=root/'policy.json';policy=json.loads(policy_path.read_text(encoding='utf-8'));old={sha256(p.read_bytes()).hexdigest():p.name for p in root.iterdir()}
    def value(v):
        if isinstance(v,dict):return {k:value(x) for k,x in v.items()}
        if isinstance(v,list):return [value(x) for x in v]
        if isinstance(v,str):
            if v=='ABC':return 'COSMOS-LAB'
            if v=='SITE-A':return 'COSMOS-BRANCH-17'
            if v=='2026-Q4':return '2026-12'
            if re.match(r'^\d{4}-\d{2}-\d{2}T',v):return v[:10].replace('-','/')+v[10:]
        return v
    for path in root.iterdir():
        if path==policy_path:continue
        if path.suffix=='.json':path.write_text(json.dumps(value(json.loads(path.read_text(encoding='utf-8'))),ensure_ascii=False,indent=2),encoding='utf-8')
        elif path.suffix=='.csv':
            with path.open(encoding='utf-8',newline='') as h:rows=list(csv.DictReader(h))
            fields=list(reversed(list(rows[0])));rows=list(reversed(rows));names={k:k.replace('_',' ').title() for k in fields}
            with path.open('w',encoding='utf-8',newline='') as h:
                writer=csv.DictWriter(h,fieldnames=list(names.values()));writer.writeheader();writer.writerows({names[k]:value(r[k]) for k in fields} for r in rows)
        elif path.suffix=='.xlsx':
            book=load_workbook(path);sheet=book.active
            for row in sheet:
                for cell in row:cell.value=value(cell.value)
            for cell in sheet[1]:cell.value=str(cell.value).replace('_',' ').title()
            book.save(path)
        elif path.suffix=='.docx':
            doc=Document(path);doc.paragraphs[0].insert_paragraph_before('COSMOS LAB · synthetic test cover page, not operational evidence');doc.save(path)
    policy=value(policy);policy['sources']={role:sha256((root/old[digest]).read_bytes()).hexdigest() for role,digest in policy['sources'].items()};policy_path.write_text(json.dumps(policy,ensure_ascii=False,indent=2),encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--control',required=True);p.add_argument('--assessment',required=True);p.add_argument('--output',required=True);p.add_argument('--case',required=True);p.add_argument('--seed',type=int,default=42);a=p.parse_args();create(a.control,a.assessment,a.output,a.case,a.seed)
