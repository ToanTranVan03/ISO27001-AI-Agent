import csv,io,json,zipfile
from pathlib import Path
from prepare_ac06_handoff import export_packet

def test_packet_excludes_oracle_and_predictions(tmp_path):
    path=tmp_path/'blind.zip';digest=export_packet('frontend-react/tests/ac06-answers.json',path)
    assert len(digest)==64
    with zipfile.ZipFile(path) as z:
        cases=json.loads(z.read('cases.json'));assert len(cases)==9
        assert all(set(c)=={'case_id','question','answer'} for c in cases)
        labels=list(csv.DictReader(io.StringIO(z.read('phieu-ac06.csv').decode('utf-8-sig'))))
        assert len(labels)==27
        assert all(not r['label'] and not r['reviewer'] for r in labels)
        assert not any(n for n in z.namelist() if 'result' in n or 'expected' in n or 'trace' in n)

def test_export_never_overwrites_original(tmp_path):
    import pytest
    path=tmp_path/'original.zip';path.write_bytes(b'original')
    with pytest.raises(FileExistsError):export_packet('frontend-react/tests/ac06-answers.json',path)
    assert path.read_bytes()==b'original'
