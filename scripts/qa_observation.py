"""Request coverage metadata for the opt-in disposable acceptance server only."""
import json
import os
import re
from datetime import UTC, datetime
from pathlib import Path


def install_observer(app, directory: Path) -> None:
    if os.environ.get('ISO_ISOLATED_TEST') != '1' or not re.fullmatch(
        r'iso_acceptance_[a-f0-9]{12}', os.environ.get('ISO_ISOLATED_DBNAME', '')
    ):
        raise ValueError('QA observation requires the disposable acceptance server')
    path = directory / 'qa-requests.jsonl'

    @app.middleware('http')
    async def observe(request, call_next):
        from backend import teamwork
        from backend.database import get_connection

        actor = None
        scoped_role = None
        observation_error = None
        authorization = request.headers.get('authorization', '')
        try:
            if authorization.startswith('Bearer '):
                actor = teamwork.get_user_from_token(authorization[7:])
            match = re.search(r'/assessments/([a-f0-9-]{36})(?:/|$)', request.url.path)
            if actor and match:
                with get_connection() as con:
                    row = con.execute(
                        'SELECT role FROM remediation_roles WHERE assessment_id=%s AND user_id=%s',
                        (match.group(1), actor['user_id']),
                    ).fetchone()
                    scoped_role = row[0] if row else None
        except Exception as exc:
            # Metadata failure must neither authorize nor alter the real request.
            observation_error = type(exc).__name__
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            return response
        finally:
            endpoint = getattr(request.scope.get('route'), 'endpoint', None)
            route = getattr(request.scope.get('route'), 'path', 'UNMATCHED')
            record = {
                'at': datetime.now(UTC).isoformat(), 'method': request.method,
                'declared_route': route,
                'handler': f'{endpoint.__module__}.{endpoint.__name__}' if endpoint else None,
                'status': status, 'actor_id': actor['user_id'] if actor else None,
                'global_role': actor['role'] if actor else None, 'scope_role': scoped_role,
                'observation_error': observation_error,
                'scope': 'Transport/role observation; business assertions are in the tests',
            }
            with path.open('a', encoding='utf-8') as stream:
                stream.write(json.dumps(record, ensure_ascii=False) + '\n')
