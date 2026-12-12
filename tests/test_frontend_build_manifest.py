import json
from hashlib import sha256

import pytest

from scripts.check_frontend_build import check


def test_stale_frontend_sources_require_rebuild(tmp_path):
    frontend = tmp_path / 'frontend-react'
    (frontend / 'src').mkdir(parents=True)
    (frontend / 'dist').mkdir()
    for name in ('src/main.jsx', 'index.html', 'package.json',
                 'package-lock.json', 'vite.config.js'):
        (frontend / name).write_text('first', encoding='utf8')
    files = {p.relative_to(frontend).as_posix(): sha256(p.read_bytes()).hexdigest()
             for p in frontend.rglob('*') if p.is_file()}
    (frontend / 'dist/source-manifest.json').write_text(json.dumps({'version': 1, 'files': files}))
    (frontend / 'dist/index.html').write_text('built')
    assert check(tmp_path)['matched']
    (frontend / 'src/main.jsx').write_text('second')
    with pytest.raises(ValueError, match='source changed'):
        check(tmp_path)
