"""Campaign-scoped AC11 workbench in the main application; mock transport only."""
from datetime import UTC, datetime
import hashlib
from pathlib import Path
import os
from uuid import UUID, uuid5

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from psycopg.types.json import Jsonb
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

from backend.database import get_connection
from backend.team_api import require_user, require_campaign
from backend.remediation_api import membership
from compliance_ai import ac11 as engine

router = APIRouter(prefix='/api/assessments/{assessment_id}/ac11', tags=['AC11 controlled lab'])
SCRIPT = Path(__file__).resolve().parents[1] / 'lab/Set-ScreenLockTimeout.ps1'


def script_hash():
    return hashlib.sha256(SCRIPT.read_bytes()).hexdigest()


def mock_enabled(aid):
    return os.getenv('ISO_AC11_TRANSPORT') == 'MOCK_TEST_ONLY' and str(aid) in {
        item.strip() for item in os.getenv('ISO_AC11_MOCK_ASSESSMENTS', '').split(',') if item.strip()}


def require_mock(aid):
    if not mock_enabled(aid):
        raise HTTPException(409, 'BLOCKED: chưa bật transport thử và allowlist đợt riêng; không có thực thi VM thật.')


def initialize():
    """Explicit, additive schema setup. Does not modify any existing remediation record."""
    with get_connection() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS ac11_trials (
            assessment_id UUID NOT NULL REFERENCES assessment_campaigns(assessment_id),
            id UUID NOT NULL, request_key TEXT NOT NULL, document JSONB NOT NULL,
            PRIMARY KEY (assessment_id,id), UNIQUE(assessment_id,request_key))''')


def fixture(aid):
    binding = engine.Binding(company_id=aid, assessment_id=aid,
        asset_id=uuid5(aid, 'mock-windows-client'), vm_id=uuid5(aid, 'mock-vm'),
        checkpoint_id=uuid5(aid, 'mock-checkpoint'), user_sid='S-1-5-21-10-20-30-1001')
    return engine.Observation(binding=binding, observed_at=datetime.now(UTC), seconds=900,
                              checkpoint_valid=True, source='MOCK_TEST_ONLY', revision=1)


class Input(BaseModel):
    model_config = ConfigDict(extra='forbid')


class Proposal(Input):
    operator: UUID
    target_seconds: Literal[300] = 300
    request_key: str = Field(pattern=r'^[A-Za-z0-9-]{8,80}$')


class Command(Input):
    expected_version: int = Field(ge=1)
    plan_hash: str = Field(pattern=r'^[a-f0-9]{64}$')
    note: str = Field(default='', max_length=2000)


@router.get('')
def board(assessment_id: UUID, user=Depends(require_user)):
    require_campaign(assessment_id, user)
    role = membership(assessment_id, user)
    if not mock_enabled(assessment_id):
        return {**engine.unavailable(), 'records': [], 'role': role, 'user_id': str(user['user_id'])}
    with get_connection() as con:
        rows = con.execute('SELECT document FROM ac11_trials WHERE assessment_id=%s ORDER BY id',
                           (assessment_id,)).fetchall()
        members = con.execute('''SELECT m.user_id,u.display_name,COALESCE(r.role,
            CASE WHEN u.role='admin' THEN 'consultant' ELSE 'operator' END)
            FROM assessment_members m JOIN team_users u ON u.user_id=m.user_id
            LEFT JOIN remediation_roles r ON r.assessment_id=m.assessment_id AND r.user_id=m.user_id
            WHERE m.assessment_id=%s''', (assessment_id,)).fetchall()
    return {'state': 'MOCK_TEST_ONLY', 'actual_lab_execution': False, 'ac11_status': 'BLOCKED',
            'records': [row[0] for row in rows if role != 'operator'
                        or row[0]['plan']['operator'] == str(user['user_id'])],
            'role': role, 'user_id': str(user['user_id']),
            'members': [dict(user_id=str(row[0]), name=row[1], role=row[2]) for row in members],
            'reasons': ['Dữ liệu thử/transport giả, không kết nối Windows; không tính là ca LAB thật.']}


@router.post('/plans', status_code=201)
def proposal(assessment_id: UUID, req: Proposal, user=Depends(require_user)):
    require_campaign(assessment_id, user)
    require_mock(assessment_id)
    if membership(assessment_id, user) != 'consultant':
        raise HTTPException(403, 'Chỉ tư vấn đề xuất kế hoạch.')
    with get_connection() as con:
        con.execute('SELECT pg_advisory_xact_lock(hashtext(%s))', (f'ac11-create:{assessment_id}',))
        prior = con.execute('SELECT document FROM ac11_trials WHERE assessment_id=%s AND request_key=%s',
                            (assessment_id, req.request_key)).fetchone()
        if prior:
            old = prior[0]
            if old['plan']['operator'] != str(req.operator) or old['plan']['target_seconds'] != req.target_seconds:
                raise HTTPException(409, 'Khóa yêu cầu đã dùng cho kế hoạch khác.')
            return old
        member = con.execute('''SELECT 1 FROM remediation_roles WHERE assessment_id=%s
            AND user_id=%s AND role='operator' ''', (assessment_id, req.operator)).fetchone()
        if not member:
            raise HTTPException(422, 'Chọn người thực hiện thuộc đúng đợt và vai trò operator.')
        before = fixture(assessment_id)
        try:
            doc = engine.propose(before.binding, UUID(str(user['user_id'])), req.operator,
                                 req.target_seconds, 'research-screen-lock-v1', script_hash(),
                                 engine.MockTransport(before))
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        doc['mock_current'] = before.model_dump(mode='json')
        con.execute('INSERT INTO ac11_trials VALUES(%s,%s,%s,%s)',
                    (assessment_id, doc['id'], req.request_key, Jsonb(doc)))
    return doc


def load(con, aid, identifier):
    row = con.execute('SELECT document FROM ac11_trials WHERE assessment_id=%s AND id=%s FOR UPDATE',
                      (aid, identifier)).fetchone()
    if not row:
        raise HTTPException(404, 'Không có kế hoạch trong đợt được xem.')
    return row[0]


def save(con, aid, doc):
    con.execute('UPDATE ac11_trials SET document=%s WHERE assessment_id=%s AND id=%s',
                (Jsonb(doc), aid, doc['id']))


@router.post('/plans/{identifier}/{command}')
def transition(assessment_id: UUID, identifier: UUID,
               command: Literal['approve','execute','measure','verify','recover'],
               req: Command, user=Depends(require_user)):
    require_campaign(assessment_id, user)
    require_mock(assessment_id)
    role = membership(assessment_id, user)
    actor = UUID(str(user['user_id']))
    with get_connection() as con:
        lock_key = f'ac11:{assessment_id}:{identifier}'
        # Session lock survives the durable dispatch intent commit; only one caller dispatches.
        con.execute('SELECT pg_advisory_lock(hashtext(%s))', (lock_key,))
        try:
            doc = load(con, assessment_id, identifier)
            try:
                plan = engine.guard(doc, assessment_id, assessment_id, script_hash())
                if req.plan_hash != doc['plan_hash']:
                    raise ValueError('Hash kế hoạch đã đổi; tải lại.')
                if command in ('execute','measure') and (actor != plan.operator or role != 'operator'):
                    raise HTTPException(403, 'Chỉ người thực hiện được giao đúng vai trò.')
                if command == 'recover' and str(actor) != (doc.get('approval') or {}).get('actor'):
                    raise HTTPException(403, 'Chỉ người đã duyệt phạm vi phục hồi.')
                if command == 'execute' and doc.get('execution'):
                    return doc
                if command == 'recover' and doc.get('recovery_result'):
                    return doc
                if req.expected_version != doc['version']:
                    raise ValueError('Hồ sơ đã đổi; tải lại trước khi thao tác.')
                transport = engine.MockTransport(engine.Observation.model_validate(doc['mock_current']))
                if command in ('execute','recover'):
                    claim = command + '_claimed'
                    if doc.get(claim):
                        doc['state'] = 'UNKNOWN_OUTCOME'
                        if command == 'execute':
                            doc['execution'] = dict(status='UNKNOWN_OUTCOME',
                                finished_at=datetime.now(UTC).isoformat(),tool=plan.tool,operator=str(actor))
                        engine._event(doc, actor, 'INTERRUPTED', 'Có ý định thực thi đã lưu; đọc lại, không tự chạy lặp.')
                        save(con, assessment_id, doc)
                        return doc
                    # Validate role/state before persisting intent; no real dispatcher is registered.
                    if command == 'execute' and (doc['state'] != 'APPROVED' or not doc.get('approval')):
                        raise ValueError('Chưa có phê duyệt; không thực thi.')
                    if command == 'recover' and doc['state'] not in ('VERIFIED','REWORK','FAILED','UNKNOWN_OUTCOME','AWAITING_VERIFICATION'):
                        raise ValueError('Chưa có thực thi đủ điều kiện phục hồi.')
                    doc[claim] = True
                    save(con, assessment_id, doc)
                    con.commit()
                if command == 'approve': engine.approve(doc, actor, role, req.note)
                elif command == 'execute': engine.execute(doc, actor, transport)
                elif command == 'measure': engine.measure(doc, actor, transport)
                elif command == 'verify': engine.verify(doc, actor, role, req.note)
                else: engine.recover(doc, actor, transport)
                doc['mock_current'] = transport.current.model_dump(mode='json')
                save(con, assessment_id, doc)
            except ValueError as exc:
                raise HTTPException(409, str(exc)) from exc
            return doc
        finally:
            con.execute('SELECT pg_advisory_unlock(hashtext(%s))', (lock_key,))


@router.get('/plans/{identifier}/report.{extension}')
def export(assessment_id: UUID, identifier: UUID, extension: Literal['json','pdf','xlsx'],
           user=Depends(require_user)):
    require_campaign(assessment_id, user)
    require_mock(assessment_id)
    with get_connection() as con:
        doc = load(con, assessment_id, identifier)
    if membership(assessment_id, user) == 'operator' and doc['plan']['operator'] != str(user['user_id']):
        raise HTTPException(403, 'Người thực hiện chỉ tải hồ sơ được giao.')
    from backend.ac11_export import render
    content, mime = render(doc, extension)
    return Response(content, media_type=mime,
                    headers={'Content-Disposition': f'attachment; filename="ac11-{identifier}.{extension}"'})
