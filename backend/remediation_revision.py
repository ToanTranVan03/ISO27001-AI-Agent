"""Immutable revision lineage and explicitly bounded action verification."""
from copy import deepcopy
import hashlib
import json


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def status(document, control, scope, context_version):
    current = control.get('control_rubric_sha256')
    recorded = document.get('control_rubric_sha256')
    rubric_changed = recorded != current if recorded and current else document.get('rubric_sha256') != scope['rubric_sha256']
    criteria_changed = document['baseline']['criteria'] != control['pass_criteria']
    context_changed = document.get('context_snapshot', {}).get('version') != context_version
    baseline_changed = document['baseline']['review_token'] != control['review_token']
    reasons = []
    if rubric_changed: reasons.append('Rubric của hồ sơ không còn hiện hành.')
    if criteria_changed: reasons.append('Tiêu chí đã thay đổi; cần chọn lại phạm vi, không tự ánh xạ theo chỉ số cũ.')
    if context_changed: reasons.append('Phạm vi/chính sách doanh nghiệp đã đổi phiên bản.')
    old = {e['evidence_id']: e.get('sha256_hash') for e in document['baseline'].get('evidence', [])}
    new = {e['evidence_id']: e.get('sha256_hash') for e in control.get('evidence', [])}
    changed = [key for key, value in old.items() if new.get(key) != value]
    if changed: reasons.append('Nguồn baseline đã thiếu hoặc thay hash.')
    if baseline_changed: reasons.append('Snapshot nguồn/kết quả hiện hành khác baseline.')
    submitted = [a for a in document['actions'] if a.get('submitted_token') and a['submitted_token'] != control['review_token']]
    if submitted: reasons.append('Snapshot gửi xác minh đã cũ; không được xác minh trên token cũ.')
    return dict(stale=bool(reasons), reasons=reasons, rubric_changed=rubric_changed,
                criteria_changed=criteria_changed, context_changed=context_changed,
                old_rubric=document.get('rubric_sha256'), current_rubric=scope['rubric_sha256'],
                old_control_rubric=recorded, current_control_rubric=current,
                old_rubric_snapshot=document.get('rubric_snapshot'),current_rubric_snapshot=control.get('control_rubric_snapshot'),
                old_snapshot_identity=document['baseline'].get('snapshot_identity'),
                current_snapshot_identity={k:control.get(k) for k in ('latest_evaluation_id','assessment_state','company_snapshot_hash','control_rubric_sha256')},
                old_criteria=document['baseline']['criteria'], current_criteria=control['pass_criteria'],
                changed_evidence_ids=changed, baseline_changed=baseline_changed,
                submitted_changed=bool(submitted), legacy_global_hash=not bool(recorded))


def request_review(document, action_id, actor, role, note, revision):
    doc = deepcopy(document)
    item = next((a for a in doc['actions'] if a['action_id'] == action_id), None)
    if not item: raise ValueError('Không tìm thấy hành động.')
    if role not in ('consultant', 'verifier') or str(actor) in [str(item.get('assignee')), *map(str, item.get('collaborator_ids', []))]:
        raise PermissionError('Cần tư vấn/người xác minh độc lập trong đúng đợt.')
    if not revision['stale']: raise ValueError('Hồ sơ còn hiện hành; dùng quy trình xác minh thông thường.')
    if item['state'] not in ('AWAITING_VERIFICATION', 'NEEDS_INFORMATION', 'REWORK'):
        raise ValueError('Chỉ yêu cầu rà soát hồ sơ đang chờ hoặc cần bổ sung.')
    from backend.remediation import now
    key = fingerprint(revision)
    if any(h.get('command') == 'request_revision' and h.get('revision_key') == key and h.get('action_id') == action_id for h in doc['history']):
        return doc
    before = item['state']
    item['state'] = 'NEEDS_INFORMATION'
    doc['history'].append(dict(command='request_revision', action_id=action_id, actor=str(actor), role=role,
                               note=note, at=now(), before=before, after=item['state'],
                               revision_key=key, revision=deepcopy(revision)))
    return doc


def pointer(data, path):
    if not path.startswith('/') or len(path) > 500: raise ValueError('Cần JSON Pointer bắt đầu bằng /.')
    try:
        for key in path[1:].split('/'):
            key = key.replace('~1', '/').replace('~0', '~')
            data = data[int(key)] if isinstance(data, list) else data[key]
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise ValueError('Trường viện dẫn không tồn tại trong bản gốc.') from exc
    return data


def reuse_origin(document, predecessor, source, action):
    """Explicitly reaccept a historical receipt or a scoped baseline observation."""
    def matches(ref):return ref['evidence_id']==source['evidence_id'] and ref['sha256_hash']==source['sha256_hash']
    if any(matches(ref) for item in predecessor['actions'] for ref in item.get('evidence',[])):
        return 'PREDECESSOR_ACTION_EVIDENCE'
    scope=action.get('verification_scope')
    if scope and action.get('approved_scope_hash')==fingerprint(scope):
        selected={check['evidence_id'] for check in scope['checks']}|{scope['time_evidence_id']}
        if source['evidence_id'] in selected and any(matches(ref) for ref in document['baseline'].get('evidence',[])):
            return 'APPROVED_SCOPED_BASELINE_OBSERVATION'
    raise ValueError('Nguồn không thuộc bằng chứng tiền nhiệm hoặc baseline được chọn rõ trong phạm vi đã duyệt.')


def check_action_scope(contract, evidence, originals):
    """Compare only human-approved fixed facts; never assert control compliance."""
    required = dict(asset=contract['asset_id'], subject=contract['subject'], before=contract['before_value'],
                    after=contract['expected_value'], measurement=0 if contract.get('measurement_mode')=='exit_zero' else True)
    if {c['fact'] for c in contract['checks']} != set(required) or len(contract['checks']) != 5:
        raise ValueError('Cần đúng năm căn cứ: tài sản, đối tượng, trước, sau và phép đo độc lập.')
    available = {e['evidence_id']: e for e in evidence}
    observed = []
    for check in contract['checks']:
        if check['fact']=='measurement' and check['pointer'].startswith('/execution'):
            raise ValueError('Mã thành công công cụ không thay phép đo độc lập sau hành động.')
        source = available.get(check['evidence_id'])
        if not source or source.get('source_quality', {}).get('usable') is False:
            raise ValueError('Nguồn phạm vi hành động thiếu hoặc không đọc được.')
        raw = originals(source)
        actual = pointer(raw, check['pointer'])
        expected = required[check['fact']]
        if type(actual) is not type(expected) or actual != expected:
            raise ValueError('Phép đo không đáp ứng phạm vi hành động: ' + check['fact'])
        observed.append(dict(**check, observed=actual, sha256_hash=source['sha256_hash']))
    # Do not cherry-pick a favorable receipt when another attached receipt contradicts it.
    paths={check['fact']:check['pointer'] for check in contract['checks']}
    for source in evidence:
        raw=originals(source)
        # Existing lab receipts bind each observation to its own endpoint identity.
        for stage in ('before','after'):
            asset=(raw.get(stage,{}).get('asset') or {}) if isinstance(raw,dict) and isinstance(raw.get(stage),dict) else {}
            if isinstance(asset,dict) and asset.get('id') and asset['id']!=required['asset']:
                raise ValueError('Đích trước/sau trong biên nhận không phải cùng tài sản đã duyệt.')
        try:values={fact:pointer(raw,path) for fact,path in paths.items()}
        except ValueError:continue  # A differently structured attachment is not a comparable receipt.
        if values['asset']==required['asset'] and values['subject']==required['subject']:
            if values['before']!=required['before'] or values['after']!=required['after'] or type(values['measurement']) is not type(required['measurement']) or values['measurement']!=required['measurement']:
                raise ValueError('Các biên nhận cùng tài sản/đối tượng mâu thuẫn; cần người thẩm định phân xử.')
    from datetime import datetime,timezone
    time_source=available.get(contract['time_evidence_id'])
    if not time_source or time_source.get('source_quality',{}).get('usable') is False:
        raise ValueError('Thiếu nguồn thời gian thực hiện và đo lại độc lập.')
    raw=originals(time_source)
    try:
        measured=datetime.fromisoformat(pointer(raw,contract['measured_at_pointer']).replace('Z','+00:00'))
        executed=datetime.fromisoformat(pointer(raw,contract['executed_at_pointer']).replace('Z','+00:00'))
        if measured.tzinfo is None or executed.tzinfo is None:raise ValueError('Thiếu múi giờ.')
    except (TypeError,AttributeError,ValueError) as exc:raise ValueError('Thời gian thực hiện/đo lại không hợp lệ.') from exc
    if not executed<=measured<=datetime.now(timezone.utc):raise ValueError('Phép đo phải sau thực hiện và không ở tương lai.')
    if (datetime.now(timezone.utc)-measured).total_seconds()>contract['max_age_seconds']:
        raise ValueError('Phép đo quá hạn hợp đồng; cần nguồn đọc độc lập mới.')
    observed.append(dict(fact='measured_at',evidence_id=time_source['evidence_id'],pointer=contract['measured_at_pointer'],
                         observed=measured.isoformat(),sha256_hash=time_source['sha256_hash']))
    return observed
