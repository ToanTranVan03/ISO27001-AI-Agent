"""Versioned research checks over supplied records, never proof of physical inspection."""
from datetime import datetime, timezone
from pathlib import Path
import json

VERSION='control-record-rules-v1'
TRACE='CONTROL CRITERIA REPORT '
ROOT=Path(__file__).resolve().parents[1]


def profiles():
    return json.loads((ROOT/'configs/control_record_rules.json').read_text(encoding='utf-8'))


def date(value):
    result=datetime.fromisoformat(value)
    if result.tzinfo is None:raise ValueError('Thời gian phải có múi giờ')
    return result


def compare(rule, facts, policy, now=None):
    """No executable expressions, coercion of bools or model-selected operators."""
    left=facts[rule['left']];right=policy[rule['right']] if rule.get('policy') else facts[rule['right']]
    op=rule['op']
    if op in ('subset','same_set'):
        if not isinstance(left,list) or not isinstance(right,list):raise ValueError('Cần danh sách định danh')
        if not all(isinstance(v,str) and v.strip() for v in left+right):raise ValueError('Định danh không hợp lệ')
        if len(set(left))!=len(left) or len(set(right))!=len(right):raise ValueError('Định danh trùng')
        if not left and not right:raise ValueError('Chưa có đối tượng để đối chiếu')
        return set(left)<=set(right) if op=='subset' else set(left)==set(right)
    if op in ('max','min'):
        if type(left) not in (int,float) or type(right) not in (int,float):raise ValueError('Cần số đo và ngưỡng chính sách')
        import math
        if not math.isfinite(left) or not math.isfinite(right) or min(left,right)<0:raise ValueError('Số đo ngoài miền')
        return left<=right if op=='max' else left>=right
    if op=='equal':
        if not isinstance(left,str) or not isinstance(right,str) or not left.strip() or not right.strip():raise ValueError('Cần hai giá trị liên kết')
        return left==right
    if op=='before':return date(left)<=date(right)
    if op=='fresh':return date(left)<=(now or datetime.now(timezone.utc))<date(right)
    raise ValueError('Phép so không được đăng ký')


def unpack(source):
    raw=source.get('content','')
    for _ in range(3):
        if isinstance(raw,str):
            if len(raw)>100000:raise ValueError('Nguồn quá lớn')
            try:raw=json.loads(raw)
            except ValueError:return None
        if not isinstance(raw,dict):return None
        if raw.get('protocol')=='control-record-evidence-v1':return raw
        raw=raw.get('content')
    return None


def evaluate(control_id, sources, assessment_id, *, now=None, decision=None):
    """Only trusted runtime may supply scope decisions. Payload cannot approve itself."""
    now=now or datetime.now(timezone.utc)
    profile=profiles()[control_id]
    packets=[];issues=[];recognized=False
    for source in sources:
        try:packet=unpack(source)
        except ValueError as exc:issues.append(str(exc));continue
        if packet is None:continue
        recognized=True
        try:
            if packet['control_id']!=control_id or packet['assessment_id']!=str(assessment_id):raise ValueError('Nguồn sai control/đợt')
            if packet['rules_version']!=VERSION:raise ValueError('Sai phiên bản bộ luật')
            if not isinstance(packet['policy_version'],str) or not packet['policy_version'].strip():raise ValueError('Thiếu phiên bản chính sách')
            if type(packet['is_synthetic']) is not bool:raise ValueError('Thiếu nhãn nguồn mô phỏng/vận hành')
            if not isinstance(packet['target_id'],str) or not packet['target_id'].strip():raise ValueError('Thiếu đích hồ sơ')
            if not date(packet['observed_at'])<=now<date(packet['valid_until']):raise ValueError('Nguồn chưa có hiệu lực hoặc hết hạn')
            if not packet.get('origin_reference'):raise ValueError('Thiếu nguồn gốc hồ sơ')
            if not source.get('evidence_id'):raise ValueError('Thiếu mã nguồn')
            packets.append((source['evidence_id'],packet))
        except (ValueError,KeyError,TypeError) as exc:issues.append(str(exc))
    if not recognized:return None
    targets={p['target_id'] for _,p in packets};versions={p.get('policy_version') for _,p in packets}
    if len(targets)>1 or len(versions)>1:issues.append('Nguồn mâu thuẫn về đích hoặc phiên bản chính sách')
    rows=[]
    for i,rule in enumerate(profile['checks']):
        observations=[];errors=[]
        for eid,p in packets:
            try:
                value=compare(rule,p['facts'],p['policy'],now)
                observations.append(dict(evidence_id=eid,value=value,
                    fields=[f"facts.{rule['left']}",('policy.' if rule.get('policy') else 'facts.')+rule['right']],
                    left=p['facts'][rule['left']],right=(p['policy'] if rule.get('policy') else p['facts'])[rule['right']]))
            except (KeyError,ValueError,TypeError) as exc:errors.append(str(exc))
        outcomes={x['value'] for x in observations}
        status='Insufficient Evidence' if issues or errors or len(outcomes)!=1 else 'Compliant' if True in outcomes else 'Non-Compliant'
        rows.append(dict(criterion_id=f'{control_id}:{i+1}',description=rule['description'],conclusion=status,
            observations=observations,missing_evidence=issues+errors or ([] if observations else ['Thiếu trường dữ liệu bắt buộc']),
            rationale='Đối chiếu trường hồ sơ theo chính sách nghiên cứu; không xác thực sự kiện ngoài hệ thống.',
            remediation=rule['remediation']))
    states={r['conclusion'] for r in rows}
    verdict='Insufficient Evidence' if 'Insufficient Evidence' in states else 'Partially Compliant' if len(states)>1 else next(iter(states))
    excluded=bool(decision and decision.get('applicable') is False and decision.get('recorded_by') and decision.get('reason'))
    if excluded:verdict='Not Applicable'
    return dict(protocol=VERSION,control_id=control_id,conclusion=verdict,criteria=rows,
        assessed_at=now.isoformat(),evidence_ids=sorted({eid for eid,_ in packets}),
        applicability_decision=decision if excluded else None,
        scope='Đối chiếu hồ sơ có cấu trúc do người dùng nộp; không xác nhận toàn bộ control ISO.',
        certification_claim=False,professional_confirmation=False,
        synthetic=any(p.get('is_synthetic') is True for _,p in packets))
