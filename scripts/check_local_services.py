"""Read-only checks for the configured local React/FastAPI demo, without exposing secrets."""
import json
import os
import sys
from pathlib import Path

import psycopg
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    load_dotenv(ROOT / '.env')
    checks = {}
    dsn = os.getenv('DATABASE_URL', '')
    if not dsn:
        checks['database'] = 'BLOCKED: configure local DATABASE_URL using README'
    else:
        try:
            with psycopg.connect(dsn, connect_timeout=3) as con:
                ready = con.execute('SELECT 1').fetchone() == (1,)
                checks['database'] = 'READY' if ready else 'BLOCKED'
        except (psycopg.Error, ValueError):
            checks['database'] = ('BLOCKED: configured PostgreSQL is unavailable; '
                                  'credentials not printed')
    try:
        response = requests.get('http://127.0.0.1:11434/api/tags', timeout=3)
        response.raise_for_status()
        models = {m['name'] for m in response.json()['models']}
        checks['qwen2.5:7b'] = 'READY' if 'qwen2.5:7b' in models else 'BLOCKED: model missing'
    except (requests.RequestException, ValueError, KeyError):
        checks['qwen2.5:7b'] = 'BLOCKED: local Ollama unavailable'
    print(json.dumps({'read_only': True, 'checks': checks}))
    return 0 if all(value == 'READY' for value in checks.values()) else 2


if __name__ == '__main__':
    sys.exit(main())
