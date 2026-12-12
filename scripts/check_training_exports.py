"""Read exported documents and compare them to the same saved authorized JSON job."""
import argparse,json
from pathlib import Path
from openpyxl import load_workbook
from pypdf import PdfReader
from backend.remediation_document_export import excel_text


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
    expected_criteria=[];expected_fields=[];expected_locations=[]
    for subject in wanted.values():
        for item in subject.get('criterion_results',[]):
            expected_criteria.append((excel_text(subject['subject_id']),item['criterion_index']+1,item['conclusion']))
            for field in item.get('source_fields',[]):
                expected_fields.append((excel_text(subject['subject_id']),item['criterion_index']+1,*[excel_text(field.get(k,'')) for k in ('evidence_id','json_pointer','value_preview','value_sha256','value_characters')]))
                expected_locations.append(field.get('reader_location'))
    if expected_criteria:
        actual=[(r[0],r[1],r[3]) for r in list(book['Từng tiêu chí'].values)[1:]]
        assert actual==expected_criteria
        actual=[tuple('' if v is None else v for v in r[:7]) for r in list(book['Trường viện dẫn'].values)[1:]]
        assert actual==expected_fields
        for row,location in zip(list(book['Trường viện dẫn'].values)[1:],expected_locations):
            if location is not None:assert len(row)>=8 and json.loads(row[7])==location
    text=''.join(page.extract_text() or '' for page in PdfReader(path.with_suffix('.pdf')).pages)
    assert report['job_id'] in text and all(key in text for key in wanted)
    return dict(passed=True,subjects=len(wanted),job_id=report['job_id'])


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('report');print(json.dumps(check(p.parse_args().report)))
