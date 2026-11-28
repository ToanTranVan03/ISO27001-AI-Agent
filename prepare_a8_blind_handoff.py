"""Build a source-only handoff and validate reviewer returns without publishing labels."""
import argparse
import csv
import hashlib
from html import escape
from pathlib import Path

from agent_core.a8_assessment import STATUSES, digest
from run_a8_decision_check import checked, write


def verify_pack(path):
    pack=checked(path)
    rows=pack['cases']
    if len(rows)!=4 or len({r['case_id'] for r in rows})!=4:
        raise ValueError('Expected four distinct review cases')
    for row in rows:
        evidence=row['evidence']
        if 'facts' in evidence or not row['rubric'] or row['review'].get('conclusion'):
            raise ValueError('Blind packet contains verdicts or is incomplete')
        artifacts=evidence['artifacts']
        if not artifacts or any(hashlib.sha256(a['content'].encode()).hexdigest()!=a['sha256'] for a in artifacts):
            raise ValueError('Artifact integrity check failed')
    return pack


def export(pack, directory):
    directory.mkdir(parents=True,exist_ok=False)
    write(directory/'candidate-blind.json',pack)
    write(directory/'manifest-review.json',dict(packet_sha256=pack['sha256'],cases=[
        dict(case_id=r['case_id'],control=r['control_id'],source_sha256=r['evidence']['source_sha256'],
             rubric_sha256=digest(r['rubric']),rubric=r['rubric']) for r in pack['cases']]))
    fields=['packet_sha256','case_id','conclusion','citations','rationale','confidence']
    with (directory/'phieu-cham.csv').open('x',encoding='utf-8-sig',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=fields)
        writer.writeheader()
        writer.writerows(dict(packet_sha256=pack['sha256'],case_id=r['case_id']) for r in pack['cases'])
    with (directory/'doc-nguon.md').open('x',encoding='utf-8') as file:
        file.write('# Nguồn chấm A.8.8\n\n')
        for row in pack['cases']:
            file.write(f"## {row['case_id']} · {row['control_id']}\n\n")
            for criterion in row['rubric']:
                file.write(f"- {criterion.get('check','Tiêu chí')}: {criterion.get('pass_condition','Xem rubric trong JSON.')}\n")
            for artifact in row['evidence']['artifacts']:
                file.write(f"\n### {artifact['artifact']}\n\n    "+artifact['content'].replace('\n','\n    ')+'\n')
            for issue in row['evidence'].get('collection_errors',[]):
                file.write(f"\n- Trạng thái thu: {issue['artifact']} · {issue['error']}\n")
    sections=[]
    for row in pack['cases']:
        evidence=row['evidence']
        criteria=''.join(f"<li>{escape(c['check'])}: {escape(c['pass_condition'])}</li>" for c in row['rubric'])
        sources=''.join(f"<h3>{escape(a['artifact'])}</h3><pre>{escape(a['content'])}</pre>"
                        for a in evidence['artifacts'])
        issues=''.join(f"<li>{escape(i['artifact'])} · {escape(i['error'])}</li>"
                       for i in evidence.get('collection_errors',[]))
        sections.append(f"<section><h2>{escape(row['case_id'])}</h2><ul>{criteria}</ul>{sources}<ul>{issues}</ul></section>")
    with (directory/'Mo-cac-ca-cham.html').open('x',encoding='utf-8') as file:
        file.write('''<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Bốn ca chấm mù A.8.8</title><style>
body{max-width:56rem;margin:2rem auto;padding:0 1rem;color:#172934;font:16px/1.55 system-ui,sans-serif}
section{padding:1rem 0;border-top:1px solid #b7c8cf}pre{white-space:pre-wrap;background:#edf4f7;padding:1rem}
</style><h1>Bốn ca chấm mù A.8.8</h1><p>Đọc từng ca rồi ghi kết luận, tên nguồn, căn cứ và độ chắc chắn vào
<a href="phieu-cham.csv" download>phiếu chấm CSV</a>. Nộp cả bốn ca trước khi xem kết quả.</p>'''+''.join(sections)+'</html>')


def validate_return(pack, path):
    with path.open(encoding='utf-8-sig',newline='') as stream:
        rows=list(csv.DictReader(stream))
    scoped={r['case_id']:r for r in pack['cases']}
    if len(rows)!=4 or {r['case_id'] for r in rows}!=set(scoped):
        raise ValueError('Thiếu hoặc trùng mã ca')
    for row in rows:
        if row['packet_sha256']!=pack['sha256'] or row['conclusion'] not in STATUSES:
            raise ValueError('Sai phiên bản gói hoặc trạng thái kết luận')
        if len(row['rationale'].strip())<10 or row['confidence'] not in ('low','medium','high'):
            raise ValueError('Thiếu căn cứ hoặc mức chắc chắn')
        evidence=scoped[row['case_id']]['evidence']
        names={a['artifact'] for a in evidence['artifacts']}|{a['artifact'] for a in evidence.get('collection_errors',[])}
        citations={item.strip() for item in row['citations'].split(';') if item.strip()}
        if not citations or not citations<=names:
            raise ValueError('Viện dẫn trống hoặc nằm ngoài nguồn của ca')
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=('export','validate-return'))
    parser.add_argument('packet',type=Path)
    parser.add_argument('target',type=Path)
    args=parser.parse_args()
    pack=verify_pack(args.packet)
    if args.command=='export':
        export(pack,args.target)
    else:
        rows=validate_return(pack,args.target)
        print(f'{len(rows)} kết luận đúng cấu trúc và khớp gói. Cần xác minh danh tính, chuyên môn và quy trình chấm.')


if __name__=='__main__':
    main()
