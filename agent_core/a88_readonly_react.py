"""Bounded model tool selection on fixed synthetic A.8.8 observations."""
from time import monotonic
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from agent_core.a88_lab_decision import RUBRIC, decide

TARGET = {'environment_id': 'synthetic-linux-lab', 'application': 'iso-demo-inventory',
          'system': 'Linux', 'baseline_version': '1.0.0'}
CASE_VERSIONS = {'missing': None, 'unchanged': '1.0.0', 'updated': '1.1.0'}
TOOL = 'read_saved_measurement'


class Choice(BaseModel):
    model_config = ConfigDict(extra='forbid')
    action: Literal['read_saved_measurement', 'COLLECT_EVIDENCE', 'KEEP_OPEN', 'REQUEST_REVIEW']
    evidence_ids: list[str] = Field(max_length=1)
    reason: str = Field(min_length=1, max_length=500)


def run(case, choose):
    """Run within the local CLI trust boundary, without accepting tenant, path or host inputs."""
    version = CASE_VERSIONS[case]
    source = f'FIXTURE-A88-{case}'
    observation = ({'version': version, 'application': TARGET['application'],
                    'platform': TARGET['system'], 'health': 'ok',
                    'sha256': '1' * 64 if version == '1.0.0' else '2' * 64} if version else None)
    facts = {'rubric': RUBRIC, 'target': TARGET.copy(), 'required_version': '1.1.0',
             'available_tool': TOOL, 'observation': None}
    steps = []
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
                facts['observation'] = {'source_id': source, 'available': bool(observation),
                                        'measurement': observation}
                step['tool_result'] = facts['observation']
                continue
            if not tool_used or choice.action == TOOL:
                raise ValueError('tool_sequence_denied')
            policy = decide(TARGET, observation, stage='after',
                            evidence_id=source if observation else None)
            if choice.evidence_ids != [source] or choice.action != policy['decision']:
                raise ValueError('decision_or_citation_denied')
            return dict(case=case, source_kind='SYNTHETIC_FIXTURE', steps=steps,
                        decision=choice.action, policy_reason=policy['reason'])
    except Exception as error:
        return dict(case=case, source_kind='SYNTHETIC_FIXTURE', steps=steps,
                    decision='MANUAL_REVIEW', error=type(error).__name__,
                    rejection=str(error) if type(error) is ValueError else None)
    return dict(case=case, source_kind='SYNTHETIC_FIXTURE', steps=steps,
                decision='MANUAL_REVIEW', error='StepLimit')
