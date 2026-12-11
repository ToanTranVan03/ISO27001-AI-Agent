import json
from pathlib import Path
import shutil
from scripts.verify_defense_archives import DEFENSE_DIR, OFFLINE_PAGES, verify_defense_archives


def test_all_pages_and_nine_original_payloads_match_manifest():
    report = verify_defense_archives()
    assert report['passed']
    assert report['pages_checked'] == 5
    assert sum(p['embedded_artifacts_verified'] for p in report['pages']) == 9


def copy_archive(tmp_path):
    for name in (*OFFLINE_PAGES, 'archive-integrity.json'):
        shutil.copyfile(DEFENSE_DIR / name, tmp_path / name)


def test_changed_page_is_rejected(tmp_path: Path):
    copy_archive(tmp_path)
    with (tmp_path / 'start.html').open('a', encoding='utf8') as f:
        f.write('altered')
    result = verify_defense_archives(tmp_path)
    assert not result['passed']
    assert any('start.html' in e for e in result['errors'])


def test_missing_page_is_rejected(tmp_path: Path):
    copy_archive(tmp_path)
    (tmp_path / 'ac06-c06-archive.html').unlink()
    assert not verify_defense_archives(tmp_path)['passed']


def test_missing_manifest_is_rejected(tmp_path: Path):
    result = verify_defense_archives(tmp_path)
    assert not result['passed']
    assert 'manifest' in result['errors'][0]
