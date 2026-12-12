from io import BytesIO
from openpyxl import load_workbook
from pypdf import PdfReader
from backend.assessment_export import xlsx,pdf
import json
import pytest


def report():
    return dict(job_id='job-lab-01',control_id='A.6.3',assessment_id='lab',conclusion='Insufficient Evidence',audit_trail=['VERIFY'],
        control_record_report=dict(scope='Dữ liệu thử, không phải chứng nhận',synthetic=True,issues=[],
          subjects=[dict(subject_id='=1+1',conclusion='Insufficient Evidence',reasons=['Thiếu hồ sơ'],evidence=[dict(file='training.csv',line=12)],remediation='Bổ sung nguồn')]))


def test_excel_contains_identity_conclusion_locations_and_no_executable_formula():
    book=load_workbook(BytesIO(xlsx(report())))
    row=list(book['Từng đối tượng'].values)[1]
    assert row[0].startswith("'") and 'training.csv' in row[3] and '12' in row[3]
    assert book['Từng đối tượng']['A2'].data_type=='s'


def test_pdf_unicode_identity_and_source_are_readable():
    text=''.join(p.extract_text() for p in PdfReader(BytesIO(pdf(report()))).pages)
    assert 'job-lab-01' in text and 'training.csv' in text and 'Thiếu hồ sơ' in text and 'VERIFY' in text


def test_per_criterion_source_fields_are_exported_without_losing_unknowns():
    data=report();subject=data['control_record_report']['subjects'][0]
    subject['criterion_results']=[dict(criterion_index=0,conclusion='Insufficient Evidence',source_fields=[dict(evidence_id='source-1',json_pointer='/records/0/status',value_preview='"pending"',value_sha256='a'*64,value_characters=9)])]
    book=load_workbook(BytesIO(xlsx(data)));row=list(book['Trường viện dẫn'].values)[1]
    assert row[2:5]==('source-1','/records/0/status','"pending"')
    assert list(book['Từng tiêu chí'].values)[1][3]=='Insufficient Evidence'
    text=''.join(p.extract_text() for p in PdfReader(BytesIO(pdf(data))).pages)
    assert '/records/0/status' in text and 'source-1' in text


def test_export_checker_detects_mismatched_per_criterion_pointer(tmp_path):
    from scripts.check_training_exports import check
    data=report();subject=data['control_record_report']['subjects'][0];subject['subject_id']='subject-1'
    subject['criterion_results']=[dict(criterion_index=0,conclusion='Insufficient Evidence',source_fields=[dict(evidence_id='source-1',json_pointer='/records/0/status',value_preview='"pending"',value_sha256='a'*64,value_characters=9,reader_location={'paragraph':2})])]
    path=tmp_path/'report.json';path.write_text(json.dumps(data),encoding='utf-8');path.with_suffix('.xlsx').write_bytes(xlsx(data));path.with_suffix('.pdf').write_bytes(pdf(data))
    assert check(path)['passed']
    book=load_workbook(path.with_suffix('.xlsx'));book['Trường viện dẫn']['D2']='/wrong';book.save(path.with_suffix('.xlsx'))
    with pytest.raises(AssertionError):check(path)
