"""Reject a frontend bundle built from different source files; no database access."""
import argparse
import json
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(root: Path = ROOT) -> dict:
    frontend = root / 'frontend-react'
    manifest = json.loads((frontend / 'dist/source-manifest.json').read_text(encoding='utf8'))
    paths = list((frontend / 'src').rglob('*')) + [frontend / name for name in (
        'index.html', 'package.json', 'package-lock.json', 'vite.config.js')]
    actual = {p.relative_to(frontend).as_posix(): sha256(p.read_bytes()).hexdigest()
              for p in paths if p.is_file()}
    if manifest.get('version') != 1 or actual != manifest.get('files'):
        raise ValueError('Frontend source changed: run npm.cmd --prefix frontend-react run build')
    if not (frontend / 'dist/index.html').is_file():
        raise ValueError('Frontend index is missing: run npm.cmd --prefix frontend-react run build')
    return {'matched': True, 'source_files': len(actual)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    print(json.dumps(check()))


if __name__ == '__main__':
    main()
