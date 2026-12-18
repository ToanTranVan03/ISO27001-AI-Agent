"""Verify existing exported GitHub snapshots, not their ISO conclusions."""
from hashlib import sha256
from pathlib import Path
import json
import sys
from openpyxl import load_workbook
from pypdf import PdfReader


def check(path):
    path=Path(path);report=json.loads(path.read_text(encoding='utf8'))
    pdf=''.join(p.extract_text() for p in PdfReader(path.with_suffix('.pdf')).pages)
    pdf=''.join(pdf.split())
    excel=''.join(str(c.value or '') for s in load_workbook(path.with_suffix('.xlsx')) for row in s for c in row)
    excel=''.join(excel.split());checked=0
    for event in report['audit_trail']:
        if not event.startswith('REACT OBSERVE '):continue
        for source in json.loads(event[14:]).get('sources',[]):
            if source.get('evidence_type')!='READONLY_GITHUB':continue
            assert sha256(source['content'].encode()).hexdigest()==source['sha256_hash']
            assert source['evidence_id'] in pdf and source['evidence_id'] in excel
            assert source['sha256_hash'] in pdf and source['sha256_hash'] in excel
            data=json.loads(source['content'])
            for response in data['responses']:
                original=Path(response.get('artifact_root','.'))/response['original_artifact']
                root=Path(__file__).resolve().parents[1]
                original=(root/original).resolve()
                assert original.is_relative_to(root/'work')
                assert sha256(original.read_bytes()).hexdigest()==response['sha256']
            checked+=1
    return dict(report=str(path),snapshot_hashes=checked,original_hashes_verified=True if checked else None,pdf_excel_source_ids_match=True if checked else None)


if __name__=='__main__':
    print(json.dumps([check(p) for p in sys.argv[1:]],ensure_ascii=False))
