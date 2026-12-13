import csv
from hashlib import sha256
import io
from zipfile import ZipFile

from openpyxl import load_workbook
import pytest

from prepare_ac06_handoff import export_packet
from scripts.review_workbook import create, export_csv


def test_blank_ac06_roundtrip_never_adds_labels_or_changes_packet(tmp_path):
    packet = tmp_path / 'blind.zip'
    digest = export_packet('frontend-react/tests/ac06-answers.json', packet)
    workbook = create(packet, digest, tmp_path / 'form.xlsx')
    target = export_csv(packet, digest, workbook, tmp_path / 'returned.csv')
    with ZipFile(packet) as archive:
        original = list(csv.reader(io.StringIO(archive.read('phieu-ac06.csv').decode('utf-8-sig'))))
    assert list(csv.reader(io.StringIO(target.read_text(encoding='utf-8-sig')))) == original
    assert sha256(packet.read_bytes()).hexdigest() == digest
    with pytest.raises(FileExistsError):
        create(packet, digest, workbook)


@pytest.mark.parametrize('kind', ['id', 'formula', 'hash'])
def test_tampering_is_rejected_before_intake(tmp_path, kind):
    packet = tmp_path / 'blind.zip'
    digest = export_packet('frontend-react/tests/ac06-answers.json', packet)
    workbook = create(packet, digest, tmp_path / 'form.xlsx')
    book = load_workbook(workbook)
    if kind == 'id':
        book['Phieu']['A2'] = 'another-packet'
    elif kind == 'formula':
        book['Phieu']['G2'] = '=1+1'
    else:
        book['Thong_tin']['B1'] = 'wrong-hash'
    book.save(workbook)
    book.close()
    with pytest.raises(ValueError):
        export_csv(packet, digest, workbook, tmp_path / 'returned.csv')
    assert not (tmp_path / 'returned.csv').exists()


def test_a88_two_row_blank_form_keeps_locked_identifiers(tmp_path):
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(['run_id','packet_sha256','rubric_version','rubric_sha256','criterion',
                     'reviewer','conclusion','citations','rationale','started_at','submitted_at','seen_agent_result'])
    for criterion in ('periodic_vulnerability_scan','os_patch_verification'):
        writer.writerow(['synthetic-run','a'*64,'research-v1','b'*64,criterion,*(['']*7)])
    packet = tmp_path / 'blind.zip'
    with ZipFile(packet, 'x') as archive:
        archive.writestr('phieu-cham.csv', stream.getvalue())
    digest = sha256(packet.read_bytes()).hexdigest()
    workbook = create(packet, digest, tmp_path / 'form.xlsx')
    exported = export_csv(packet, digest, workbook, tmp_path / 'form.csv')
    assert exported.read_text(encoding='utf-8-sig').splitlines() == stream.getvalue().splitlines()
