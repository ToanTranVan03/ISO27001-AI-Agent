"""Read-only lab dossier; incident cleanup is not a compliance conclusion."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from backend.enterprise_spec import NODE_SPECS, CONTROL_TO_NODE
from backend.database import get_connection
from backend.a8_evidence_import import ORIGIN as A8_CAPTURE_ORIGIN,capture_reference
from evidence_collectors.source_verification import source_quality


def campaign_evidence(assessment_id):
    """All campaign evidence metadata, including uploads; no cross-campaign samples."""
    with get_connection() as con:
        with con.cursor() as cur:
            cur.execute('''SELECT control_id,evidence_id,evidence_type,source,sha256_hash,
                                  created_at,is_synthetic,extracted_text,evidence_origin
                           FROM evidence WHERE assessment_id=%s ORDER BY created_at DESC''', (assessment_id,))
            rows = cur.fetchall()
    grouped = {}
    for cid, eid, kind, source, digest, created, synthetic, text, origin in rows:
        payload = {}
        if synthetic:
            try:
                payload = json.loads(text)
                if not isinstance(payload, dict):
                    payload = {}
            except (TypeError, ValueError):
                pass
        software_lab=None
        if origin=='SERVER_SOFTWARE_LAB':
            try:
                observation=json.loads(json.loads(text)['content'])
                software_lab={'stage':observation.get('stage'),'binding':observation.get('binding'),'action_id':observation.get('action_id')}
            except (ValueError,TypeError,KeyError):
                pass
        grouped.setdefault(cid, []).append({'evidence_id': eid, 'evidence_type': kind,
            'source': source, 'sha256_hash': digest, 'created_at': created.isoformat(),
            'a8_capture': capture_reference(assessment_id,cid,eid,source,digest,text) if origin==A8_CAPTURE_ORIGIN else None,
            'is_synthetic': synthetic, 'software_lab': software_lab, 'revision': payload.get('revision'),
            'facts': payload.get('facts', {}), 'entity_refs': payload.get('entity_refs', {}),
            'snapshot_hash': payload.get('snapshot_hash'), 'origin': 'lab' if synthetic else 'uploaded_or_imported',
            'evidence_origin': origin,
            'source_quality': source_quality(assessment_id,cid,eid,kind,source,text,digest)})
    return grouped


def newer_evidence(evidence, evaluation):
    try:
        return datetime.fromisoformat(evidence['created_at']) > datetime.fromisoformat(evaluation['created_at'])
    except (KeyError, TypeError, ValueError):
        # Unknown freshness must not be silently presented as current.
        return True


def build_dossier(assessment_id, board, evidence_by_control, history_by_control=None, company_snapshot=None):
    from backend.company_evidence import PEOPLE_CONTROLS
    from agent_core.people_assessment import CONTROLS
    criteria = {c[0]: {'required_checks': c[2], 'owner': c[3], 'recommended_action': c[4]} for c in CONTROLS}
    records = []
    for item in board:
        cid = item['control_id']
        node = NODE_SPECS.get(CONTROL_TO_NODE.get(cid), {})
        evaluated = bool(item.get('latest_evaluation_id'))
        history = (history_by_control or {}).get(cid, [])
        latest = next((h for h in history if h['evaluation_id'] == item.get('latest_evaluation_id')), None)
        stale = bool(latest and any(newer_evidence(e, latest) for e in evidence_by_control.get(cid, [])))
        used = [e for e in evidence_by_control.get(cid, []) if latest and e.get('evidence_id') in latest.get('evidence_ids', [])]
        # Losing/tampering with a cited original invalidates freshness even when
        # the database row itself was not edited. Preserve the historical result.
        stale = stale or any(e.get('source_quality',{}).get('integrity',{}).get('state')=='failed' for e in used)
        document_only=bool(latest and any('USER_EVIDENCE_ONLY' in str(t) for t in latest.get('audit_trail',[])))
        failed=item.get('workflow_status')=='FAILED'
        if evaluated and not document_only and company_snapshot and (cid in PEOPLE_CONTROLS | set(CONTROL_TO_NODE) or any(e.get('snapshot_hash') for e in used)):
            stale = stale or not any(e.get('snapshot_hash') for e in used) or any(e.get('snapshot_hash') and e['snapshot_hash'] != company_snapshot['snapshot_hash'] for e in used)
        records.append({**item, 'collector_supported': (bool(node) or cid in PEOPLE_CONTROLS) and (company_snapshot or {}).get('synthetic') is not False,
            'source': 'Doanh nghiệp dùng chung' if cid in PEOPLE_CONTROLS else node.get('title'),
            'criteria': criteria[cid] if cid in criteria else node.get('values', {}).get('healthy', {}),
            'evidence': evidence_by_control.get(cid, []),
            'evaluation_history': (history_by_control or {}).get(cid, []),
            'historical_conclusion': item.get('compliance_status') if evaluated else None,
            'conclusion': 'Lỗi đánh giá gần nhất' if failed else 'Cần tái đánh giá' if stale else (item.get('compliance_status') if evaluated else 'Chưa đánh giá'),
            'assessment_state': 'failed' if failed else 'stale' if stale else ('evaluated' if evaluated else 'not_evaluated')})
    payload = {'assessment_id': str(assessment_id), 'is_synthetic': (company_snapshot or {}).get('synthetic',True),
        'generated_at': datetime.now(timezone.utc).isoformat(),
        'supported_collectors': sorted(set(CONTROL_TO_NODE) | PEOPLE_CONTROLS) if (company_snapshot or {}).get('synthetic') is not False else [], 'controls': records,
        'company_snapshot_hash': company_snapshot['snapshot_hash'] if company_snapshot else None,
        'company_summary': {'employees':len(company_snapshot['people']), 'accounts':len(company_snapshot['accounts']),
                            'devices':len(company_snapshot['devices'])} if company_snapshot else None,
        'summary': dict(Counter(r['conclusion'] for r in records)),
        'limitations': ['Không suy ra tuân thủ từ việc xử lý sự cố.',
          'Chưa có SoA được phê duyệt; chưa đánh giá toàn bộ ISMS.',
          'Metadata bao gồm bằng chứng của đợt đánh giá; không xác thực nội dung tài liệu chỉ từ hash.',
          'Tiêu chí lab là chính sách dự án, không phải nguyên văn tiêu chuẩn.']}
    payload['sha256'] = hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()
    return payload
