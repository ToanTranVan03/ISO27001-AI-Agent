"""Seal the representative A.8.8 source actually read by an assessment job."""
import json
import os

from agent_core.a88_lab_decision import RUBRIC, decide
from evidence_collectors import a88_live_reads
from lab_a8.software_update_demo import TARGET

TRACE_PREFIX = 'REACT APPLICATION BASELINE '


def baseline(cur, assessment_id, evidence_id):
    from evidence_collectors.source_verification import source_quality

    cur.execute("""SELECT evidence_type,source,extracted_text,sha256_hash FROM evidence
        WHERE assessment_id=%s AND control_id='A.8.8' AND evidence_id=%s
          AND evidence_origin='SERVER_SOFTWARE_LAB' AND is_sample=false""", (assessment_id, evidence_id))
    row = cur.fetchone()
    if not row or not source_quality(assessment_id, 'A.8.8', evidence_id, *row)['usable']:
        return None
    kind, _, content, source_hash = row
    if kind != 'EVID_TECH_VULN_CONFIG':
        return None
    try:
        payload = json.loads(json.loads(content)['content'])
        binding = payload['binding']
        observation = payload['observation']
        if (payload['stage'] != 'baseline' or binding['platform_target'] != 'linux_lab'
                or binding['environment_id'] != f'{assessment_id}:linux_lab'
                or binding['application'] != TARGET or binding['system'] != 'Linux'
                or not binding['baseline_artifact_sha256']):
            return None
        verdict = decide(binding, observation, stage='before', evidence_id=evidence_id,
                         expected_hash=binding['baseline_artifact_sha256'])
    except (KeyError, TypeError, ValueError, AttributeError):
        return None
    if verdict['decision'] != 'PROPOSE_UPDATE':
        return None
    return dict(evidence_id=evidence_id, source_sha256=source_hash, binding=binding, decision=verdict)


def enabled(assessment_id):
    return os.getenv('ISO_MFA_DEMO_ENABLED') == '1' and a88_live_reads.available(str(assessment_id), 'A.8.8')


def seal_application_baseline(state, rubric_hash):
    from backend.database import get_connection

    if state['control_id'] != 'A.8.8' or not enabled(state['assessment_id']):
        return
    observations = [r for r in state.get('react_observations', [])
                    if r.get('source_kind') == 'stored_dossier' and r.get('status') == 'new_sources']
    sources = {source_id: r['tool'] for r in observations for source_id in r['evidence_ids']}
    with get_connection() as con, con.cursor() as cur:
        for source in reversed(state['collected_evidences']):
            evidence_id = source['evidence_id']
            if evidence_id not in sources:
                continue
            proof = baseline(cur, state['assessment_id'], evidence_id)
            if proof and proof['source_sha256'] == source['sha256_hash']:
                proof.update(rubric_sha256=rubric_hash, tool=sources[evidence_id])
                state['audit_trail'].append(TRACE_PREFIX + json.dumps(proof, ensure_ascii=False))
                if all(s['evidence_id'] in (evidence_id, 'WEB-d755782d3355988b69fce1647d8b5abf')
                       or s['source'].startswith(f'a8-capture://{a88_live_reads.ASSET}/')
                       for s in state['collected_evidences']):
                    state.update(compliance_status='Insufficient Evidence', confidence=0.0,
                                 rationale='Nguồn chỉ bao phủ ứng dụng mẫu và container lab. '
                                           'Còn thiếu báo cáo quét định kỳ và bằng chứng vá hệ điều hành trên VM.')
                return


def saved_baseline(evaluation):
    for entry in evaluation.get('audit_trail', []):
        if isinstance(entry, str) and entry.startswith(TRACE_PREFIX):
            proof = json.loads(entry[len(TRACE_PREFIX):])
            if proof['decision']['rubric'] == RUBRIC:
                return proof
    return None
