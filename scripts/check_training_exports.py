"""Read exported documents and compare them to the same saved authorized JSON job."""
import argparse,json
from pathlib import Path
from openpyxl import load_workbook
from pypdf import PdfReader


def check(path):
    path=Path(path);report=json.loads(path.read_text(encoding='utf-8'))
    wanted={s['subject_id']:s for s in report['control_record_report']['subjects']}
    book=load_workbook(path.with_suffix('.xlsx'));metadata=dict(book['Lượt đánh giá'].values)
    assert metadata['job_id']==report['job_id'] and metadata['conclusion']==report['conclusion']
    rows=list(book['Từng đối tượng'].values)[1:]
    assert len(rows)==len(wanted) and {r[0] for r in rows}==set(wanted)
    for row in rows:
        assert row[1]==wanted[row[0]]['conclusion']
        assert json.loads(row[3])==wanted[row[0]]['evidence']
    text=''.join(page.extract_text() or '' for page in PdfReader(path.with_suffix('.pdf')).pages)
    assert report['job_id'] in text and all(key in text for key in wanted)
    return dict(passed=True,subjects=len(wanted),job_id=report['job_id'])


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('report');print(json.dumps(check(p.parse_args().report)))
