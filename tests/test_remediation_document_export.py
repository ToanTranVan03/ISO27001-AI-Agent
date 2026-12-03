from copy import deepcopy
from io import BytesIO
import pytest
from openpyxl import load_workbook
from pypdf import PdfReader
from backend.remediation_document_export import xlsx_report,pdf_report


def fixture():
    action=dict(action_id='action-1',title='Rà soát quyền truy cập',state='REWORK',department='CNTT',
        assignee='operator-1',due_date='2026-12-20',priority='high',steps='Đọc cấu hình, rà tài khoản và ghi lại căn cứ.',
        acceptance='Người xác minh độc lập đối chiếu từng tiêu chí.',resources='Chủ sở hữu tài khoản',
        proposal_origin='CONSULTANT_DRAFT',tasks=[dict(task_id='task-1',title='Kiểm kê tài khoản',done=True)],
        evidence=[dict(evidence_id='after-1',sha256_hash='after-hash')],
        verifications=[dict(at='2026-11-22T10:00:00+07:00',reviewer_id='verifier-1',outcome='partial',
            note='Cần bổ sung bằng chứng cho tài khoản đặc quyền.',review_token='after-token',conclusion='Partially Compliant')])
    doc=dict(finding_id='finding-1',control_id='A.8.2',description='Thiếu hồ sơ rà quyền',location='Hệ thống quản trị',
        root_cause='Chưa xác nhận nguyên nhân',risk='unconfirmed',actions=[action],
        baseline=dict(conclusion='Non-Compliant',review_token='before-token',criteria=['Rà quyền theo phạm vi đã xác nhận'],
            evidence=[dict(evidence_id='before-1',sha256_hash='before-hash')]))
    return dict(assessment_id='campaign-1',total_actions=1,overdue=0,by_state={'REWORK':1},
        context=[{'document':{'name':'Tổ chức thử nghiệm','isms_scope':'Một hệ thống và phòng CNTT.'}}],
        records=[dict(record_id='finding-1',document=doc,current_conclusion='Partially Compliant',
            current_human_conclusion='Insufficient Evidence',current_review_token='after-token',verification_stale=True)])


def test_xlsx_preserves_traceable_views_and_neutralizes_formulas_without_mutating():
    report=fixture();report['records'][0]['document']['description']='\ufeff =HYPERLINK("bad")'
    report['records'][0]['document']['actions'][0]['title']='@malicious'
    before=deepcopy(report);raw=xlsx_report(report)
    workbook=load_workbook(BytesIO(raw),data_only=False)
    assert workbook.sheetnames==['Summary','Findings','Actions','Tasks','Verification']
    assert workbook['Findings']['C2'].value.startswith("'")
    assert workbook['Actions']['D2'].value=="'@malicious"
    assert workbook['Findings']['G2'].value=='Non-Compliant'
    assert workbook['Findings']['H2'].value=='Partially Compliant'
    assert 'before-1' in workbook['Findings']['M2'].value
    assert 'after-1' in workbook['Actions']['N2'].value
    assert workbook['Tasks']['F2'].value is True
    assert workbook['Verification']['D2'].value=='verifier-1'
    for sheet in workbook:
        assert sheet.freeze_panes=='A2' and sheet.auto_filter.ref
        assert not any(cell.data_type=='f' for row in sheet for cell in row)
    assert report==before


def test_pdf_has_vietnamese_before_after_evidence_and_verification():
    report=fixture();before=deepcopy(report)
    raw=pdf_report(report);assert raw.startswith(b'%PDF-')
    reader=PdfReader(BytesIO(raw));text='\n'.join(p.extract_text() for p in reader.pages)
    for expected in ('Mã phát hiện: finding-1','Mã đầu việc: action-1','Tổ chức thử nghiệm','Non-Compliant','Partially Compliant','before-1','after-1','verifier-1','REWORK','không phải chứng nhận ISO'):
        assert expected in text
    assert report==before


def test_exports_trace_the_selected_a8_capture():
    report=fixture()
    capture=dict(run_id='a8-run-1',report_sha256='a'*64,asset_id='DEBIAN-LAB-01',evidence_id='A8CAP-1')
    report['records'][0]['document']['a8_capture']=capture
    pdf=''.join(p.extract_text() for p in PdfReader(BytesIO(pdf_report(report))).pages)
    workbook=load_workbook(BytesIO(xlsx_report(report)))
    row=[cell.value for cell in workbook['Findings'][2]]
    for value in capture.values():
        assert value in ''.join(pdf.split())
        assert value in row


def test_exports_preserve_react_job_and_finding_action_identity():
    report=fixture()
    report['records'][0]['document']['react_run']=dict(job_id='react-job-1',evidence_id='before-1')
    pdf='\n'.join(page.extract_text() for page in PdfReader(BytesIO(pdf_report(report))).pages)
    workbook=load_workbook(BytesIO(xlsx_report(report)))
    assert 'Mã lượt ReAct: react-job-1' in pdf
    assert 'Mã đầu việc: action-1' in pdf
    assert 'react-job-1' in [cell.value for cell in workbook['Findings'][2]]
    assert workbook['Verification']['B2'].value=='action-1'


def test_xlsx_agent_trace_keeps_decisions_tool_outcome_and_human_verification_separate():
    report = fixture()
    document = report['records'][0]['document']
    document['control_id'] = 'A.8.8'
    document['react_run'] = {'job_id': 'react-job-1', 'evidence_id': 'before-1'}
    decision_context = {
        'target': 'campaign-1:linux_lab',
        'application': 'iso-demo-inventory',
        'criterion': 'sample_application_meets_lab_version',
        'rubric': 'a88-sample-version-v1',
        'required_version': '1.1.0',
    }
    document['agent_before'] = {
        **decision_context, 'decision': 'PROPOSE_UPDATE', 'reason': 'Phiên bản quan sát là 1.0.0.',
        'observed_version': '1.0.0', 'observed_sha256': 'before-artifact-hash', 'evidence_id': 'before-1',
    }
    action = document['actions'][0]
    action['agent_after'] = {
        **decision_context, 'decision': 'REQUEST_REVIEW', 'reason': 'Cần người xác minh kiểm tra tiêu chí.',
        'observed_version': '1.1.0', 'observed_sha256': 'after-artifact-hash', 'evidence_id': 'after-1',
        'execution': 'SUCCEEDED',
    }
    failed_action = deepcopy(action)
    failed_action['action_id'] = 'action-2'
    failed_action['verifications'] = []
    failed_action['agent_after'] = {
        **decision_context, 'decision': 'CHECK_EXECUTION', 'reason': 'Công cụ ghi lỗi.', 'execution': 'FAILED',
    }
    document['actions'].append(failed_action)
    workbook = load_workbook(BytesIO(xlsx_report(report)))
    headings, *values = workbook['Dấu vết Agent'].values
    initial, after, failed = (dict(zip(headings, row)) for row in values)
    for row in (initial, after, failed):
        assert row['Mã phát hiện'] == 'finding-1'
        assert row['Mã lượt ReAct'] == 'react-job-1'
        assert row['Đích lab'] == 'campaign-1:linux_lab'
        assert row['Rubric'] == 'a88-sample-version-v1'
    assert initial['Giai đoạn'] == 'Trước khắc phục'
    assert initial['Mã đầu việc'] is None
    assert initial['Quyết định Agent'] == 'PROPOSE_UPDATE'
    assert initial['Mã nguồn'] == 'before-1'
    assert initial['SHA-256 nguồn'] == 'before-hash'
    assert after['Giai đoạn'] == 'Sau thực hiện'
    assert after['Mã đầu việc'] == 'action-1'
    assert after['Quyết định Agent'] == 'REQUEST_REVIEW'
    assert after['Kết quả thực thi của công cụ'] == 'SUCCEEDED'
    assert after['Phiên bản quan sát'] == '1.1.0'
    assert after['SHA-256 nguồn'] == 'after-hash'
    assert after['SHA-256 gói quan sát'] == 'after-artifact-hash'
    assert failed['Quyết định Agent'] == 'CHECK_EXECUTION'
    assert failed['Kết quả thực thi của công cụ'] == 'FAILED'
    assert failed['Phiên bản quan sát'] is None
    assert failed['Mã nguồn'] is None and failed['SHA-256 nguồn'] is None
    assert workbook['Verification']['D2'].value == 'verifier-1'
    assert workbook['Verification']['E2'].value == 'partial'
    pdf = '\n'.join(page.extract_text() for page in PdfReader(BytesIO(pdf_report(report))).pages)
    assert 'Agent sau đo lại: REQUEST_REVIEW' in pdf
    assert 'Agent sau đo lại: CHECK_EXECUTION' in pdf


def test_pdf_handles_escaped_markup_and_long_fields_across_pages():
    report=fixture();doc=report['records'][0]['document']
    doc['description']='<script>test & evidence</script>'
    doc['actions'][0]['steps']='Chuỗi dài cần phân trang. '*1500
    raw=pdf_report(report);reader=PdfReader(BytesIO(raw))
    assert len(reader.pages)>3
    assert '<script>test & evidence</script>' in '\n'.join(p.extract_text() for p in reader.pages)
    assert all(p.mediabox.width>500 for p in reader.pages)


def test_exports_keep_action_roles_and_historical_sources_separate():
    report=fixture()
    doc=report['records'][0]['document']
    action=doc['actions'][0]
    doc['history']=[
        dict(command='approve',action_id='other-action',actor='other-approver'),
        dict(command='approve',action_id='action-1',actor='approver-1',at='2026-11-22T09:00:00+07:00'),
        dict(command='submit',action_id='action-1',actor='submitter-1',at='2026-11-22T09:50:00+07:00'),
    ]
    action['software_lab_receipt']=dict(status='VERIFIED_NOT_MET',execution=dict(tool='fixture-tool',status='SUCCEEDED'),
        approval=dict(operator_declared='runner-1'),after=dict(observed_at='2026-11-22T09:30:00+07:00'))
    action['verifications'].append(dict(action['verifications'][0],outcome='accepted',
        evidence_at_verification=[dict(evidence_id='older-1',sha256_hash='older-hash')],cited_evidence_ids=['older-1']))
    workbook=load_workbook(BytesIO(xlsx_report(report)))
    cols, values = workbook['Actions'].values
    row=dict(zip(cols,values))
    assert row['Người duyệt (ID)']=='approver-1'
    assert row['Người gửi (ID)']=='submitter-1'
    assert row['Người chạy công cụ (ID)']=='runner-1'
    assert row['Kết quả thực thi']=='SUCCEEDED' and row['Kết quả đo độc lập']=='VERIFIED_NOT_MET'
    assert workbook['Verification']['K2'].value=='Lượt cũ chưa lưu bản chụp nguồn'
    assert workbook['Verification']['K3'].value=='older-1 | older-hash'
    assert workbook['Verification']['L3'].value=='older-1'
    pdf=' '.join(' '.join(page.extract_text() for page in PdfReader(BytesIO(pdf_report(report))).pages).split())
    for value in ('Người duyệt: approver-1','Người gửi xác minh: submitter-1','Công cụ thực thi: fixture-tool',
                  'Đo độc lập sau thao tác: VERIFIED_NOT_MET','Nguồn đính lúc xác minh: older-1 | older-hash'):
        assert value in pdf


def test_empty_reports_export_without_invented_findings():
    report=dict(assessment_id='empty',total_actions=0,overdue=0,records=[],context=[],by_state={})
    workbook=load_workbook(BytesIO(xlsx_report(report)))
    assert workbook['Findings'].max_row==1 and workbook['Actions'].max_row==1
    assert len(PdfReader(BytesIO(pdf_report(report))).pages)==1


def test_missing_or_incompatible_configured_font_is_explicit(monkeypatch,tmp_path):
    monkeypatch.setenv('REMEDIATION_PDF_FONT',str(tmp_path/'missing.ttf'))
    with pytest.raises(ValueError,match='Unicode'):pdf_report(fixture())


def test_excel_cell_limit_is_not_silently_truncated():
    report=fixture();report['records'][0]['document']['description']='x'*32768
    with pytest.raises(ValueError,match='32767'):xlsx_report(report)
