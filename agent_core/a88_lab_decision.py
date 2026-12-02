"""Deterministic decisions for one representative application-version criterion."""
from lab_a8.software_update_demo import REQUIRED_VERSION

RUBRIC = 'a88-sample-version-v1'
OPERATION = 'replace_disposable_application'


def decide(binding, observation, *, stage, evidence_id=None, execution=None, expected_hash=None):
    result = dict(rubric=RUBRIC, criterion='sample_application_meets_lab_version',
                  required_version=REQUIRED_VERSION, stage=stage, evidence_id=evidence_id,
                  target=binding['environment_id'], application=binding['application'],
                  execution=execution, observed_version=(observation or {}).get('version'),
                  observed_sha256=(observation or {}).get('sha256'),
                  operation=None)
    if execution=='FAILED':
        decision,reason='CHECK_EXECUTION','Công cụ ghi lỗi. Giữ đầu việc mở và kiểm tra biên nhận.'
    elif not observation or not evidence_id:
        decision,reason='COLLECT_EVIDENCE','Cần nguồn đo đã lưu từ đúng ứng dụng và đích lab.'
    elif (observation.get('application')!=binding['application'] or observation.get('platform')!=binding['system']
          or (expected_hash and observation.get('sha256')!=expected_hash)):
        decision,reason='CHECK_CONFLICT','Đối tượng, nền tảng hoặc hash quan sát không khớp hồ sơ.'
    elif observation.get('health')!='ok' or not observation.get('version') or not observation.get('sha256'):
        decision,reason='COLLECT_EVIDENCE','Nguồn thiếu phiên bản, trạng thái chạy hoặc mã băm hợp lệ.'
    elif observation['version']==REQUIRED_VERSION:
        decision,reason='REQUEST_REVIEW','Phiên bản khớp rubric lab. Chuyển chuyên viên xác minh tiêu chí đại diện.'
    elif stage=='before' and observation['version']==binding['baseline_version']=='1.0.0':
        decision,reason='PROPOSE_UPDATE','Ứng dụng mẫu đang ở 1.0.0. Rubric lab yêu cầu đúng phiên bản 1.1.0.'
        result['operation']=OPERATION
    else:
        decision,reason='KEEP_OPEN','Phiên bản chưa khớp rubric lab. Kiểm tra gói đã duyệt rồi đo lại.'
    return {**result,'decision':decision,'reason':reason}


def decide_after_receipt(binding, receipt, evidence_id):
    measurement = receipt.get('after') or {}
    approved_hash = (receipt.get('plan') or {}).get('candidate_sha256')
    result = decide(
        binding, measurement, stage='after', evidence_id=evidence_id,
        execution=(receipt.get('execution') or {}).get('status'),
        expected_hash=approved_hash if measurement.get('version') == REQUIRED_VERSION else None,
    )
    if result['decision'] == 'REQUEST_REVIEW' and (receipt.get('status') != 'VERIFIED_MET' or not approved_hash):
        return {**result, 'decision': 'CHECK_CONFLICT',
                'reason': 'Phiên bản khớp nhưng biên nhận chưa xác nhận gói đã duyệt. Kiểm tra lại phép đo.'}
    return result
