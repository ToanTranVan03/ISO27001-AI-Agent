"""Bounded model tool selection on synthetic A.8.8 lab observations."""
from datetime import datetime, timedelta, timezone
from time import monotonic
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from agent_core.a88_lab_decision import RUBRIC, decide
from lab_a8.software_update_demo import REQUIRED_VERSION

TARGET = {'environment_id': 'synthetic-linux-lab', 'application': 'iso-demo-inventory',
          'system': 'Linux', 'baseline_version': '1.0.0'}
CASE_VERSIONS = {'missing': None, 'unchanged': '1.0.0', 'updated': '1.1.0'}
TOOL = 'read_saved_measurement'


class Choice(BaseModel):
    model_config = ConfigDict(extra='forbid')
    action: Literal['read_saved_measurement', 'COLLECT_EVIDENCE', 'KEEP_OPEN', 'REQUEST_REVIEW',
                    'CHECK_CONFLICT']
    evidence_ids: list[str] = Field(max_length=1)
    reason: str = Field(min_length=1, max_length=500)


def run(case, choose, *, fixture=None, collect=None, binding=None):
    """Run within the local CLI trust boundary, without accepting tenant, path or host inputs."""
    target = TARGET if binding is None else binding
    version = (CASE_VERSIONS[case] if fixture is None else fixture['version']) if collect is None else None
    wrong_target = bool(fixture and fixture.get('wrong_target'))
    conflicting_digest = bool(fixture and fixture.get('conflicting_digest'))
    source = f'FIXTURE-A88-{case}'
    observation = ({'version': version, 'application': TARGET['application'],
                    'environment_id': 'other-synthetic-target' if wrong_target else TARGET['environment_id'],
                    'platform': TARGET['system'], 'health': 'ok',
                    'sha256': '1' * 64 if version == '1.0.0' else '2' * 64} if version else None)
    facts = {'rubric': RUBRIC, 'target': target.copy(), 'required_version': REQUIRED_VERSION,
             'available_tool': TOOL, 'observation': None}
    policy = None
    steps = []
    source_kind = 'LIVE_DISPOSABLE_LINUX_LAB' if collect else 'SYNTHETIC_FIXTURE'
    deadline = monotonic() + 30
    tool_used = False
    try:
        for _ in range(2):
            remaining = deadline - monotonic()
            if remaining <= 0:
                raise TimeoutError
            request = dict(facts)
            choice = Choice.model_validate_json(choose(request, min(12, remaining)))
            step = dict(input=request, choice=choice.model_dump())
            steps.append(step)
            if monotonic() > deadline:
                raise TimeoutError
            if not tool_used and choice.action == TOOL and not choice.evidence_ids:
                tool_used = True
                receipt = None
                if collect:
                    source, observation, receipt = collect()
                facts['observation'] = {'source_id': source, 'available': bool(observation),
                                        'measurement': observation,
                                        'reference_sha256': '3' * 64 if conflicting_digest else None}
                step['tool_result'] = facts['observation']
                if receipt is not None:
                    step['collector_receipt'] = receipt
                policy = decide(target, observation, stage='after', evidence_id=source if observation else None,
                                expected_hash=facts['observation']['reference_sha256'])
                target_mismatch = bool(observation and observation['environment_id'] != target['environment_id'])
                if target_mismatch:
                    policy.update(decision='CHECK_CONFLICT', reason='Mã môi trường đo khác đích đã khóa.')
                elif collect and observation and not fresh(observation.get('observed_at')):
                    policy.update(decision='CHECK_CONFLICT', reason='Phép đo đã hết hạn hoặc thiếu thời điểm hợp lệ.')
                    facts['comparison'] = 'STALE_SOURCE'
                facts['comparison'] = (
                    facts.get('comparison') or ('WRONG_TARGET' if target_mismatch else
                    {'CHECK_CONFLICT': 'CONFLICTING_SOURCE', 'COLLECT_EVIDENCE': 'MISSING', 'KEEP_OPEN': 'PRESENT_VERSION_DIFFERS',
                     'REQUEST_REVIEW': 'PRESENT_VERSION_MATCHES'}[policy['decision']])
                )
                continue
            if not tool_used or choice.action == TOOL:
                raise ValueError('tool_sequence_denied')
            if choice.evidence_ids != [source] or choice.action != policy['decision']:
                raise ValueError('decision_or_citation_denied')
            return dict(case=case, source_kind=source_kind, steps=steps,
                        decision=choice.action, policy_reason=policy['reason'],
                        display_explanation=explanation(facts, policy['reason']))
    except Exception as error:
        reason = (f"Đề xuất hoặc viện dẫn của mô hình không khớp yêu cầu {policy['decision']}. {policy['reason']}"
                  if policy else 'Chưa hoàn tất bước đọc nguồn hoặc phản hồi mô hình không hợp lệ.')
        return dict(case=case, source_kind=source_kind, steps=steps,
                    decision='MANUAL_REVIEW', error=type(error).__name__,
                    display_explanation=explanation(facts, 'Chuyển rà thủ công. ' + reason),
                    rubric_expected=policy['decision'] if policy else None,
                    rejection=str(error) if type(error) is ValueError else None)
    return dict(case=case, source_kind=source_kind, steps=steps,
                decision='MANUAL_REVIEW', error='StepLimit',
                display_explanation=explanation(facts, 'Đã hết số bước. Chuyển rà thủ công.'))


def fresh(value):
    try:
        observed = datetime.fromisoformat(value)
        return timedelta(0) <= datetime.now(timezone.utc) - observed <= timedelta(minutes=5)
    except (TypeError, ValueError):
        return False


def explanation(facts, reason):
    tool_result = facts['observation'] or {}
    measurement = tool_result.get('measurement') or {}
    target = facts['target']
    source = tool_result.get('source_id', 'chưa đọc nguồn')
    version = measurement.get('version')
    observed_target = measurement.get('environment_id', 'chưa xác định')
    observed = f'Có phép đo phiên bản {version}' if version else 'Chưa có phép đo phiên bản'
    return (f"{observed}. Nguồn {source}. Đích đo {observed_target}. "
            f"Đích yêu cầu {target['environment_id']} / {target['application']}. "
            f"Rubric {facts['rubric']} yêu cầu đúng phiên bản {facts['required_version']}. {reason}")
