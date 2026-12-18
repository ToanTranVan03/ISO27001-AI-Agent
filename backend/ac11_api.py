"""Campaign-scoped AC11 registry integration; Hyper-V requires an explicit server grant."""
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
from compliance_ai.ac11_transports import Registry
from compliance_ai.ac11_direct import DRIVER, SCRIPT as DIRECT_SCRIPT, configured
from compliance_ai.ac11_vmware_winrm import (
    DRIVER as VMWARE_WINRM_DRIVER,
    SCRIPT as VMWARE_SCRIPT,
    configured_vmware_winrm,
)

REAL_DRIVERS = (DRIVER, VMWARE_WINRM_DRIVER)

router = APIRouter(prefix='/api/assessments/{assessment_id}/ac11', tags=['AC11 controlled lab'])
SCRIPT = Path(__file__).resolve().parents[1] / 'lab/Set-ScreenLockTimeout.ps1'
TRANSPORTS = Registry()


def active_target(registry, name):
    if name == DRIVER:
        return registry.target
    if name == VMWARE_WINRM_DRIVER:
        return registry.vmware_target
    return None


def get_registry():
    selected = os.getenv('ISO_AC11_TRANSPORT')
    if selected == DRIVER:
        try:
            return Registry(configured())
        except (OSError, ValueError, KeyError):
            return Registry()
    if selected == VMWARE_WINRM_DRIVER:
        try:
            return Registry(vmware_target=configured_vmware_winrm())
        except (OSError, ValueError, KeyError):
            return Registry()
    return TRANSPORTS


def script_hash():
    selected = os.getenv('ISO_AC11_TRANSPORT')
    if selected == DRIVER:
        path = DIRECT_SCRIPT
    elif selected == VMWARE_WINRM_DRIVER:
        path = VMWARE_SCRIPT
    else:
        path = SCRIPT
    return hashlib.sha256(path.read_bytes()).hexdigest()


def transport_status(aid, registry):
    name = os.getenv('ISO_AC11_TRANSPORT', 'BLOCKED')
    allowed = {item.strip() for item in os.getenv('ISO_AC11_TEST_ASSESSMENTS',
        os.getenv('ISO_AC11_MOCK_ASSESSMENTS', '')).split(',') if item.strip()}
    reasons = []
    if name in REAL_DRIVERS:
        target = active_target(registry, name)
        if not target or target.binding.assessment_id != aid:
            label = 'Hyper-V' if name == DRIVER else 'VMware Workstation/WinRM'
            reasons.append(f'Thiếu cấu hình đợt {label}, quyền, thời hạn hoặc script hợp lệ.')
        else:
            with get_connection() as con:
                row = con.execute("SELECT client_id FROM consulting_campaigns WHERE assessment_id=%s AND current_database() LIKE 'ac11lab%%' AND to_regclass('public.ac11_trials') IS NOT NULL", (aid,)).fetchone()
                if not row or str(row[0]) != str(target.binding.company_id):
                    reasons.append('Cần đúng doanh nghiệp, DB riêng có tiền tố ac11lab và bảng ac11_trials.')
    elif str(aid) not in allowed: reasons.append('Đợt chưa có trong allowlist transport thử phía server.')
    if not registry.available(name): reasons.append('Transport chưa đăng ký; không có kết nối Windows thật, không fallback.')
    if name == 'WINDOWS_PORT_TEST' and not (os.getenv('ISO_AC11_DISPOSABLE') == '1'
            and os.getenv('ISO_ISOLATED_TEST') == '1'):
        reasons.append('WindowsPort thử chỉ chạy trên DB cô lập qua runner AC11.')
    return name, reasons


def require_transport(aid, registry):
    name, reasons = transport_status(aid, registry)
    if reasons: raise HTTPException(409, 'BLOCKED: '+' '.join(reasons))
    return name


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
        checkpoint_id=uuid5(aid, 'mock-checkpoint'), user_sid='S-1-5-21-10-20-30-1001',
        profile_id='lab-profile-1001')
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
def board(assessment_id: UUID, user=Depends(require_user), registry=Depends(get_registry)):
    require_campaign(assessment_id, user)
    role = membership(assessment_id, user)
    name, reasons = transport_status(assessment_id, registry)
    if reasons:
        with get_connection() as con:
            table = con.execute("SELECT to_regclass('public.ac11_trials')").fetchone()
            rows = con.execute('SELECT document FROM ac11_trials WHERE assessment_id=%s',
                               (assessment_id,)).fetchall() if table and table[0] else []
        return {**engine.unavailable(), 'records': [row[0] for row in rows if role!='operator'
                or row[0]['plan']['operator']==str(user['user_id'])], 'role': role, 'user_id': str(user['user_id']),
                'transport_id': name, 'reasons': reasons,
                'next_step': 'Dùng runner AC11 với DB thử; VM thật cần chủ lab cấp đích/quyền/phê duyệt và port được nghiệm thu.'}
    with get_connection() as con:
        rows = con.execute('SELECT document FROM ac11_trials WHERE assessment_id=%s ORDER BY id',
                           (assessment_id,)).fetchall()
        members = con.execute('''SELECT m.user_id,u.display_name,COALESCE(r.role,
            CASE WHEN u.role='admin' THEN 'consultant' ELSE 'operator' END)
            FROM assessment_members m JOIN team_users u ON u.user_id=m.user_id
            LEFT JOIN remediation_roles r ON r.assessment_id=m.assessment_id AND r.user_id=m.user_id
            WHERE m.assessment_id=%s''', (assessment_id,)).fetchall()
    target = active_target(registry, name)
    is_real = name in REAL_DRIVERS and target is not None
    return {'state': name if is_real else 'MOCK_TEST_ONLY', 'transport_id': name,
            'transport_config_sha256': registry.config_hash(name,target.binding if is_real else fixture(assessment_id).binding,script_hash()),
            'actual_lab_execution': False, 'ac11_status': 'BLOCKED',
            'records': [row[0] for row in rows if role != 'operator'
                        or row[0]['plan']['operator'] == str(user['user_id'])],
            'role': role, 'user_id': str(user['user_id']),
            'members': [dict(user_id=str(row[0]), name=row[1], role=row[2]) for row in members],
            'reasons': ['VM lab thật. Phục hồi sẽ hoàn nguyên toàn bộ VM về checkpoint đã duyệt.'] if is_real else ['Dữ liệu thử/transport giả, không kết nối Windows; không tính là ca LAB thật.']}


@router.post('/plans', status_code=201)
def proposal(assessment_id: UUID, req: Proposal, user=Depends(require_user), registry=Depends(get_registry)):
    require_campaign(assessment_id, user)
    name = require_transport(assessment_id, registry)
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
        target = active_target(registry, name)
        if name in REAL_DRIVERS:
            require_lab_role(con,assessment_id,user['user_id'],'consultant')
        before = None if name in REAL_DRIVERS else fixture(assessment_id)
        binding = target.binding if name in REAL_DRIVERS and target is not None else before.binding
        try:
            session = registry.resolve(name, binding, before, script_hash())
            doc = engine.propose(binding, UUID(str(user['user_id'])), req.operator,
                                 req.target_seconds, 'research-screen-lock-v1', script_hash(),
                                 session.transport)
        except (ConnectionError,TimeoutError) as exc:
            raise HTTPException(409,"Không đọc được VM. Kiểm tra đích, tài khoản và checkpoint.") from exc
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        doc['transport_id'] = name
        doc['transport_config_sha256'] = registry.config_hash(name, binding, script_hash())
        capture_session(doc, session)
        con.execute('INSERT INTO ac11_trials VALUES(%s,%s,%s,%s)',
                    (assessment_id, doc['id'], req.request_key, Jsonb(doc)))
    return doc


def load(con, aid, identifier):
    table=con.execute("SELECT to_regclass('public.ac11_trials')").fetchone()
    if not table or not table[0]:raise HTTPException(404,'Chưa có hồ sơ AC11 trong đợt.')
    row = con.execute('SELECT document FROM ac11_trials WHERE assessment_id=%s AND id=%s FOR UPDATE',
                      (aid, identifier)).fetchone()
    if not row:
        raise HTTPException(404, 'Không có kế hoạch trong đợt được xem.')
    return row[0]


def save(con, aid, doc):
    con.execute('UPDATE ac11_trials SET document=%s WHERE assessment_id=%s AND id=%s',
                (Jsonb(doc), aid, doc['id']))


def require_lab_role(con, aid, actor, role):
    if not con.execute('''SELECT 1 FROM remediation_roles r JOIN assessment_members m
        ON m.assessment_id=r.assessment_id AND m.user_id=r.user_id
        WHERE r.assessment_id=%s AND r.user_id=%s AND r.role=%s''',(aid,actor,role)).fetchone():
        raise HTTPException(403,'Cần thành viên có vai trò lab đã đăng ký trong đợt.')


def capture_session(doc, session):
    doc['transport_snapshot'] = session.snapshot()
    if doc.get('is_synthetic'):
        doc['mock_current'] = doc['transport_snapshot']['current']  # Readable legacy test artifact.
    doc.setdefault('transport_trace', []).extend(session.audit())


def resolve_session(registry, name, assessment_id, doc, plan):
    target = active_target(registry, name)
    binding = target.binding if name in REAL_DRIVERS and target is not None else fixture(assessment_id).binding
    registered = doc.get('transport_id', 'MOCK_TEST_ONLY')
    if registered == 'MOCK_TEST_ONLY' and not doc.get('transport_id'):
        binding = binding.model_copy(update={'profile_id': None}) if not plan.binding.profile_id else binding
    if plan.binding != binding or registered != name:
        raise ValueError('Định danh hoặc transport phía server đã đổi; không đổi adapter của kế hoạch cũ.')
    config_hash = registry.config_hash(name, binding, script_hash())
    if doc.get('transport_config_sha256', config_hash if not doc.get('transport_id') else None) != config_hash:
        raise ValueError('Cấu hình transport đã đổi; phải rà kế hoạch mới.')
    return registry.resolve(name, binding, plan.before, script_hash(),
        doc.get('transport_snapshot') or {'current': doc['mock_current']})


@router.post('/plans/{identifier}/{command}')
def transition(assessment_id: UUID, identifier: UUID,
               command: Literal['approve','execute','measure','verify','recover'],
               req: Command, user=Depends(require_user), registry=Depends(get_registry)):
    require_campaign(assessment_id, user)
    name = require_transport(assessment_id, registry)
    role = membership(assessment_id, user)
    actor = UUID(str(user['user_id']))
    with get_connection() as con:
        lock_key = f'ac11:{assessment_id}:{identifier}'
        # Session lock survives the durable dispatch intent commit; only one caller dispatches.
        con.execute('SELECT pg_advisory_lock(hashtext(%s))', (lock_key,))
        try:
            doc = load(con, assessment_id, identifier)
            try:
                target = active_target(registry, name)
                plan = engine.guard(doc, target.binding.company_id if name in REAL_DRIVERS and target is not None else assessment_id, assessment_id, script_hash())
                if req.plan_hash != doc['plan_hash']:
                    raise ValueError('Hash kế hoạch đã đổi; tải lại.')
                if command in ('execute','measure') and (actor != plan.operator or role != 'operator'):
                    raise HTTPException(403, 'Chỉ người thực hiện được giao đúng vai trò.')
                if name in REAL_DRIVERS:
                    require_lab_role(con,assessment_id,actor,role)
                    if doc.get('is_synthetic') is not False or doc.get('transport') != name or plan.before.source != name:
                        raise ValueError('Không chuyển bản thử thành hồ sơ VM.')
                    if command in ('execute','recover'):
                        reviewer=(doc.get('approval') or {}).get('actor')
                        if not reviewer:
                            raise HTTPException(409,'Thiếu phê duyệt.')
                        require_lab_role(con,assessment_id,reviewer,'consultant')
                    if command == 'recover' and (role != 'consultant' or not (doc.get('measurement') or {}).get('met')):
                        raise HTTPException(409,'Cần người duyệt và phép đo mới đạt trước phục hồi.')
                if command == 'recover' and str(actor) != (doc.get('approval') or {}).get('actor'):
                    raise HTTPException(403, 'Chỉ người đã duyệt phạm vi phục hồi.')
                if command == 'execute' and doc.get('execution'):
                    return doc
                if command == 'recover' and doc.get('recovery_result'):
                    return doc
                if req.expected_version != doc['version']:
                    raise ValueError('Hồ sơ đã đổi; tải lại trước khi thao tác.')
                session = resolve_session(registry, name, assessment_id, doc, plan)
                transport = session.transport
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
                    # Validate the state before persisting an at-most-once intent.
                    if name in REAL_DRIVERS:
                        approval = doc.get('approval') or {}
                        if (approval.get('plan_hash') != doc['plan_hash']
                            or approval.get('expires_at') != plan.expires_at.isoformat()
                            or approval.get('scope') != 'apply_and_restore_exact_checkpoint'
                            or approval.get('actor') in (str(plan.operator), str(plan.requested_by))):
                            raise ValueError('Phê duyệt không khớp phạm vi hoặc thời hạn.')
                    if command == 'execute' and (doc['state'] != 'APPROVED' or not doc.get('approval')):
                        raise ValueError('Chưa có phê duyệt; không thực thi.')
                    if command == 'recover' and doc['state'] not in ('VERIFIED','REWORK','FAILED','UNKNOWN_OUTCOME','AWAITING_VERIFICATION'):
                        raise ValueError('Chưa có thực thi đủ điều kiện phục hồi.')
                    doc[claim] = True
                    save(con, assessment_id, doc)
                    con.commit()
                    if name in REAL_DRIVERS:
                        con.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(str(plan.binding.vm_id),))
                        engine.guard(doc,plan.binding.company_id,assessment_id,script_hash())
                        require_lab_role(con,assessment_id,actor,role)
                        require_lab_role(con,assessment_id,approval['actor'],'consultant')
                if command == 'approve': engine.approve(doc, actor, role, req.note)
                elif command == 'execute': engine.execute(doc, actor, transport)
                elif command == 'measure': engine.measure(doc, actor, transport)
                elif command == 'verify': engine.verify(doc, actor, role, req.note)
                else: engine.recover(doc, actor, transport)
                capture_session(doc, session)
                save(con, assessment_id, doc)
            except ValueError as exc:
                raise HTTPException(409, str(exc)) from exc
            return doc
        finally:
            con.execute('SELECT pg_advisory_unlock(hashtext(%s))', (lock_key,))


@router.get('/plans/{identifier}/report.{extension}')
def export(assessment_id: UUID, identifier: UUID, extension: Literal['json','pdf','xlsx'],
           user=Depends(require_user), registry=Depends(get_registry)):
    require_campaign(assessment_id, user)
    # Historical exports remain readable even when a driver is disabled/unregistered.
    with get_connection() as con:
        doc = load(con, assessment_id, identifier)
    if membership(assessment_id, user) == 'operator' and doc['plan']['operator'] != str(user['user_id']):
        raise HTTPException(403, 'Người thực hiện chỉ tải hồ sơ được giao.')
    from backend.ac11_export import render
    content, mime = render(doc, extension)
    return Response(content, media_type=mime,
                    headers={'Content-Disposition': f'attachment; filename="ac11-{identifier}.{extension}"'})
