"""Render AC11 records using the existing remediation PDF/XLSX serializers."""
import json

from backend.remediation_document_export import pdf_report, xlsx_report


def remediation_view(doc):
    plan = doc['plan']
    transport_kind = doc.get('transport')
    direct = transport_kind == 'HYPERV_DIRECT'
    vmware_winrm = transport_kind == 'WINRM'
    real_lab = direct or vmware_winrm
    evidence = [dict(evidence_id=e['evidence_id'], sha256_hash=e['sha256']) for e in doc['evidence']]
    banner = (
        'LAB Hyper-V · PowerShell Direct. Chỉ xác nhận theo nguồn đo.'
        if direct else
        'LAB VMware Workstation · WinRM. Chỉ xác nhận theo nguồn đo và snapshot đã duyệt.'
        if vmware_winrm else
        'DỮ LIỆU THỬ · transport MOCK_TEST_ONLY · không kết nối hoặc thay đổi VM thật.'
    )
    trace_label = (
        '\nDấu vết PowerShell Direct:'
        if direct else
        '\nDấu vết VMware Workstation / WinRM:'
        if vmware_winrm else
        '\nDấu vết adapter (WhatIf trong port giả, không chạy PowerShell thật):'
    )
    detail = '\n'.join([
        banner,
        'Đăng ký transport phía server: '+doc.get('transport_id','MOCK_TEST_ONLY (hồ sơ cũ)'),
        'Hash cấu hình transport: '+doc.get('transport_config_sha256','Hồ sơ cũ chưa ghi'),
        'Baseline nghiên cứu: '+plan['policy_version']+'; không phải ngưỡng ISO.',
        f"Trước: {plan['before']['seconds']} giây; mục tiêu kế hoạch: {plan['target_seconds']} giây.",
        'Hết hạn phê duyệt: '+plan['expires_at'],
        'Hash script cố định: '+plan['script_sha256'],
        'Kết quả thực thi: '+str((doc.get('execution') or {}).get('status','Chưa chạy')),
        'Đo lại độc lập: '+str((doc.get('measurement') or {}).get('reason','Chưa đo')),
        'Phục hồi: '+str((doc.get('recovery_result') or {}).get('status','Chưa phục hồi')),
        'Kết quả control ban đầu được giữ riêng; xác minh thử không thay quyết định vận hành.',
        '\nNguồn theo thứ tự trước/sau/phục hồi:',
        *[f"{e['evidence_id']} | {e['payload']['seconds']} giây | {e['payload']['observed_at']}"
          f" | revision {e['payload']['revision']} | SHA-256 {e['sha256']}" for e in doc['evidence']],
        '\nLịch sử (vai trò thử, không phải quyết định cá nhân thật):',
        *[f"{e['at']} | {e['event']} | {e['actor']} | {e['reason']}" for e in doc['history']],
        trace_label,
        *[json.dumps(e,ensure_ascii=False) for e in doc.get('transport_trace',[])],
    ])
    action_title = (
        'AC11 · LAB Hyper-V'
        if direct else
        'AC11 · LAB VMware/WinRM'
        if vmware_winrm else
        'AC11 · DỮ LIỆU THỬ · không thực thi VM thật'
    )
    resources_label = (
        'PowerShell Direct'
        if direct else
        'VMware Workstation (vmrun) + WinRM'
        if vmware_winrm else
        'MOCK_TEST_ONLY; Windows transport chưa được kích hoạt'
    )
    action = dict(action_id=doc['id'],title=action_title,
        state=doc['state'],steps=detail,acceptance='Đọc mới cùng VM/user/checkpoint; không tính mock là AC11 PASS.',
        department='Lab thử cô lập',assignee=plan['operator'],priority='medium',
        approved_by=(doc.get('approval') or {}).get('actor'),tasks=[],evidence=evidence[1:],
        verifications=[],resources=resources_label)
    if doc.get('verification'):
        v=doc['verification']
        # Preserve sources at verification, excluding later recovery observations.
        verified_index=next(i for i,e in enumerate(evidence) if e['evidence_id']==v['evidence_id'])
        action['verifications']=[dict(at=v['at'],reviewer_id=v['actor'],outcome='accepted_test_only',
            note=v['note'],evidence_at_verification=evidence[:verified_index+1],
            cited_evidence_ids=[v['evidence_id']])]
    finding = dict(finding_id=doc['id'],control_id=plan['control'],description='Baseline khóa màn hình nghiên cứu',
        location=json.dumps(plan['binding'],ensure_ascii=False),root_cause='Timeout nguồn thử vượt mục tiêu.',
        risk='medium',baseline=dict(conclusion='NON_COMPLIANT',review_token=doc['plan_hash'],
            evidence=evidence[:1],criteria=[plan['criterion']]),actions=[action],history=[])
    return dict(assessment_id=plan['binding']['assessment_id'],total_actions=1,overdue=0,
                by_state={doc['state']:1},records=[dict(record_id=doc['id'],document=finding)],context=[])


def render(doc, extension):
    # All details remain in JSON; PDF and Excel use the same source record and existing escaping.
    if extension == 'json':
        return json.dumps(doc,ensure_ascii=False,indent=2).encode(), 'application/json'
    report = remediation_view(doc)
    if extension == 'pdf': return pdf_report(report), 'application/pdf'
    return xlsx_report(report), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
