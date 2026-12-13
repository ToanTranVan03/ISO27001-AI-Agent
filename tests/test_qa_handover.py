import csv
import shutil

import pytest

from scripts.verify_qa_handover import ROOT, verify


def test_public_qa_matrices_are_consistent_without_private_artifacts():
    assert verify(ROOT / 'docs/qa-pre-defense-final')['controls'] == 56


def test_handover_rejects_duplicated_control(tmp_path):
    source = ROOT / 'docs/qa-pre-defense-final'
    shutil.copytree(source, tmp_path / 'qa')
    path = tmp_path / 'qa/56-control-matrix.csv'
    with path.open(encoding='utf-8-sig', newline='') as handle:
        rows = list(csv.DictReader(handle))
    rows[1]['control'] = rows[0]['control']
    with path.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    with pytest.raises(AssertionError):
        verify(tmp_path / 'qa')


def test_handover_requires_its_public_csv_files(tmp_path):
    shutil.copytree(ROOT / 'docs/qa-pre-defense-final', tmp_path / 'qa')
    (tmp_path / 'qa/56-control-matrix.csv').unlink()
    with pytest.raises(FileNotFoundError):
        verify(tmp_path / 'qa')
