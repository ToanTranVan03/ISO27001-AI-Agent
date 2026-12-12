"""Versioned research checks over supplied records, never proof of physical inspection."""
from datetime import datetime, timezone
from pathlib import Path
from hashlib import sha256
from typing import Any
import json

VERSION='control-record-rules-v1'
TRACE='CONTROL CRITERIA REPORT '
ROOT=Path(__file__).resolve().parents[1]


def profiles() -> dict[str,dict[str,Any]]:
    return json.loads((ROOT/'configs/control_record_rules.json').read_text(encoding='utf-8'))


def date(value: str) -> datetime:
    result=datetime.fromisoformat(value)
    if result.tzinfo is None:raise ValueError('Thời gian phải có múi giờ')
    return result


def compare(rule: dict[str,Any], facts: dict[str,Any], policy: dict[str,Any], now: datetime | None=None) -> bool:
    """No executable expressions, coercion of bools or model-selected operators."""
    left=facts[rule['left']];right=policy[rule['right']] if rule.get('policy') else facts[rule['right']]
    op=rule['op']
    if op in ('subset','same_set'):
        if not isinstance(left,list) or not isinstance(right,list):raise ValueError('Cần danh sách định danh')
        if not all(isinstance(v,str) and v.strip() for v in left+right):raise ValueError('Định danh không hợp lệ')
        if len(set(left))!=len(left) or len(set(right))!=len(right):raise ValueError('Định danh trùng')
        if not left and not right and not facts.get('in_scope_subject_ids'):raise ValueError('Chưa có đối tượng trong phạm vi để đối chiếu số không')
        return set(left)<=set(right) if op=='subset' else set(left)==set(right)
    if op in ('max','min'):
        if type(left) not in (int,float) or type(right) not in (int,float):raise ValueError('Cần số đo và ngưỡng chính sách')
        import math
        if not math.isfinite(left) or not math.isfinite(right) or min(left,right)<0:raise ValueError('Số đo ngoài miền')
        return left<=right if op=='max' else left>=right
    if op=='equal':
        if not isinstance(left,str) or not isinstance(right,str) or not left.strip() or not right.strip():raise ValueError('Cần hai giá trị liên kết')
        if 'sha256' in rule['left'] or 'sha256' in rule['right']:
            import re
            if not all(re.fullmatch('[0-9a-f]{64}',x) for x in (left,right)):raise ValueError('SHA-256 sai định dạng')
        return left==right
    if op=='before':return date(left)<=date(right)
    if op=='fresh':return date(left)<=(now or datetime.now(timezone.utc))<date(right)
    raise ValueError('Phép so không được đăng ký')


def unpack(
    source: dict[str,Any],
    *,
    control_id: str | None=None,
    assessment_id: str | None=None,
) -> dict[str,Any] | None:
    raw=source.get('content','')
    for _ in range(3):
        if isinstance(raw,str):
            if len(raw)>100000:raise ValueError('Nguồn quá lớn')
            try:raw=json.loads(raw)
            except ValueError:break
        if not isinstance(raw,dict):break
        if raw.get('protocol')=='control-record-evidence-v1':return raw
        raw=raw.get('content')
    if control_id:
        from evidence_collectors.domain_readers import adapt_source_to_record_packet
        adapted=adapt_source_to_record_packet(
            source,
            control_id=control_id,
            assessment_id=str(assessment_id or ''),
        )
        if adapted is not None:
            return adapted
    return None


def materialize(packet: dict[str,Any], profile: dict[str,Any] | None=None) -> dict[str,Any]:
    """Project optional inspection/HR/technical rows, retaining provenance for review."""
    if 'record_rows' not in packet:
        if packet.get('require_record_rows') is True:
            raise ValueError('Thiếu record_rows khi yêu cầu kiểm tra mức bản ghi')
        return packet['facts']
    rows=packet['record_rows']
    if not isinstance(rows,list) or not 1<=len(rows)<=500:raise ValueError('Số dòng hồ sơ không hợp lệ')
    grouped={}
    required=('record_id','field','target_id','observed_at','origin_reference','recorded_by')
    allowed_asset_types: set[str] | None=None
    if packet['control_id'].startswith('A.6.'):required+=('subject_id',)
    if packet['control_id'].startswith('A.7.'):required+=('site_id','asset_id','inspection_id','confirmed_by')
    if packet['control_id'].startswith('A.8.'):
        row_schema=(profile or {}).get('record_row_schema') or {}
        extra_fields=tuple(row_schema.get('required_fields') or ('asset_id','asset_type'))
        required+=extra_fields
        raw_allowed=row_schema.get('allowed_asset_types')
        if isinstance(raw_allowed,list) and raw_allowed:
            allowed_asset_types=set(raw_allowed)
    seen=set()
    for row in rows:
        if not isinstance(row,dict) or any(not isinstance(row.get(k),str) or not row[k].strip() for k in required):raise ValueError('Dòng hồ sơ thiếu định danh/nguồn/người ghi nhận')
        if allowed_asset_types is not None and row.get('asset_type') not in allowed_asset_types:
            raise ValueError(f"Loại tài sản '{row.get('asset_type')}' không thuộc họ tài sản của {packet['control_id']}")
        if row['record_id'] in seen:raise ValueError('Trùng mã dòng hồ sơ')
        seen.add(row['record_id'])
        if row['target_id']!=packet['target_id'] or date(row['observed_at'])>date(packet['observed_at']):raise ValueError('Dòng sai đích hoặc thời điểm')
        value=row['value']
        if isinstance(value,list):
            grouped.setdefault(row['field'],[]).extend(value)
        elif row['field'] in grouped and grouped[row['field']]!=value:raise ValueError('Dòng hồ sơ mâu thuẫn cùng trường')
        else:grouped[row['field']]=value
    if packet.get('facts') and packet['facts']!=grouped:
        differences={k:dict(summary_only=sorted(set(v)-set(grouped.get(k,[]))),
                            detail_only=sorted(set(grouped.get(k,[]))-set(v)))
                     for k,v in packet['facts'].items() if isinstance(v,list) and isinstance(grouped.get(k),list) and set(v)!=set(grouped[k])}
        raise ValueError('Tóm tắt facts khác dữ liệu dòng gốc: '+json.dumps(differences,ensure_ascii=False))
    return grouped


def evaluate(control_id: str, sources: list[dict[str,Any]], assessment_id: str, *,
             now: datetime | None=None, decision: dict[str,Any] | None=None) -> dict[str,Any] | None:
    """Only trusted runtime may supply scope decisions. Payload cannot approve itself."""
    now=now or datetime.now(timezone.utc)
    profile=profiles().get(control_id)
    if profile is None:return None  # Preserve A.5 MVP evaluators outside this 56-control registry.
    packets=[];issues=[];recognized=False;uninterpreted=[]
    for source in sources:
        try:packet=unpack(source,control_id=control_id,assessment_id=assessment_id)
        except ValueError as exc:issues.append(str(exc));continue
        if packet is None:
            uninterpreted.append(source.get('evidence_id','Không ghi mã nguồn'))
            continue
        recognized=True
        try:
            if packet['control_id']!=control_id or packet['assessment_id']!=str(assessment_id):raise ValueError('Nguồn sai control/đợt')
            if packet['rules_version']!=VERSION:raise ValueError('Sai phiên bản bộ luật')
            if not isinstance(packet['policy_version'],str) or not packet['policy_version'].strip():raise ValueError('Thiếu phiên bản chính sách')
            if type(packet['is_synthetic']) is not bool:raise ValueError('Thiếu nhãn nguồn mô phỏng/vận hành')
            if not isinstance(packet['target_id'],str) or not packet['target_id'].strip():raise ValueError('Thiếu đích hồ sơ')
            if not date(packet['observed_at'])<=now<date(packet['valid_until']):raise ValueError('Nguồn chưa có hiệu lực hoặc hết hạn')
            scope=packet['policy_scope']
            if scope['target_id']!=packet['target_id']:raise ValueError('Chính sách thuộc tài sản/phạm vi khác')
            if not date(scope['effective_at'])<=date(packet['observed_at'])<date(scope['expires_at']):
                raise ValueError('Chính sách chưa có hiệu lực hoặc hết hạn tại thời điểm đo')
            if not packet.get('origin_reference'):raise ValueError('Thiếu nguồn gốc hồ sơ')
            if not source.get('evidence_id'):raise ValueError('Thiếu mã nguồn')
            packet={**packet,'facts':materialize(packet,profile=profile)}
            packets.append((source['evidence_id'],packet))
        except (ValueError,KeyError,TypeError) as exc:issues.append(str(exc))
    excluded=bool(decision and decision.get('applicable') is False and decision.get('recorded_by') and decision.get('reason'))
    if not recognized and not excluded:return None
    if recognized and uninterpreted:
        issues.append('Còn nguồn cùng lượt chưa được bộ luật hồ sơ diễn giải; không dùng bản tổng hợp thay thế nguồn đó: '+', '.join(uninterpreted))
    targets={p['target_id'] for _,p in packets};versions={p.get('policy_version') for _,p in packets}
    if len(targets)>1 or len(versions)>1:issues.append('Nguồn mâu thuẫn về đích hoặc phiên bản chính sách')
    rows=[]
    for i,rule in enumerate(profile['checks']):
        observations=[];errors=[]
        for eid,p in packets:
            try:
                value=compare(rule,p['facts'],p['policy'],date(p['observed_at']))
                observations.append(dict(evidence_id=eid,value=value,
                    problematic_ids=sorted(set(p['facts'][rule['left']])-set((p['policy'] if rule.get('policy') else p['facts'])[rule['right']])) if rule['op']=='subset' else [],
                    fields=[f"facts.{rule['left']}",('policy.' if rule.get('policy') else 'facts.')+rule['right']],
                    left=p['facts'][rule['left']],right=(p['policy'] if rule.get('policy') else p['facts'])[rule['right']]))
            except (KeyError,ValueError,TypeError) as exc:errors.append(str(exc))
        outcomes={x['value'] for x in observations}
        if observations:
            for other in observations[1:]:
                for key in ('left','right'):
                    a=observations[0][key];b=other[key]
                    if (set(a)!=set(b) if isinstance(a,list) and isinstance(b,list) else a!=b):
                        errors.append('Hai nguồn khác giá trị cùng trường/phiên bản; cần người thẩm định giải quyết')
        status='Insufficient Evidence' if issues or errors or len(outcomes)!=1 else 'Compliant' if True in outcomes else 'Non-Compliant'
        rows.append(dict(criterion_id=f'{control_id}:{i+1}',description=rule['description'],conclusion=status,
            observations=observations,missing_evidence=issues+errors or ([] if observations else ['Thiếu trường dữ liệu bắt buộc']),
            rationale='Đối chiếu trường hồ sơ theo chính sách nghiên cứu; không xác thực sự kiện ngoài hệ thống.',
            remediation=rule['remediation']))
    states={r['conclusion'] for r in rows}
    verdict='Insufficient Evidence' if 'Insufficient Evidence' in states else 'Partially Compliant' if len(states)>1 else next(iter(states))
    if excluded:verdict='Not Applicable'
    return dict(protocol=VERSION,control_id=control_id,conclusion=verdict,criteria=rows,
        rule_profile_sha256=sha256(json.dumps(profile,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
        assessed_at=now.isoformat(),evidence_ids=sorted({eid for eid,_ in packets}),
        uninterpreted_source_ids=uninterpreted,
        source_bindings=[
            dict(
                evidence_id=eid,
                **{key:p[key] for key in ('target_id','observed_at','valid_until','policy_version','policy_scope','origin_reference')},
                **({k:p[k] for k in ('adapter_kind','original_sha256','provenance_verified') if k in p}),
            )
            for eid,p in packets
        ],
        applicability_decision=decision if excluded else None,
        scope='Đối chiếu hồ sơ có cấu trúc do người dùng nộp; không xác nhận toàn bộ control ISO.',
        certification_claim=False,professional_confirmation=False,
        synthetic=any(p.get('is_synthetic') is True for _,p in packets))
