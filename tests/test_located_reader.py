from io import BytesIO
import json
import pytest
from evidence_collectors.located_reader import read_locations


def test_csv_multiline_coordinates_and_wrong_width():
    r=read_locations('a.csv',b'id,answer\nNV001,"line1\nline2"\n')
    assert r['entries'][-1]['location']==dict(line_end=3,column=2)
    with pytest.raises(ValueError):read_locations('a.csv',b'a,b\n1,2,3')


def test_json_pointer_and_duplicate_keys():
    r=read_locations('a.json',b'{"a/b":[1]}')
    assert r['entries'][0]['location']['json_pointer']=='/a~1b/0'
    with pytest.raises(ValueError):read_locations('a.json',b'{"a":1,"a":2}')


def test_xlsx_formula_is_inert_and_cell_is_retained():
    from openpyxl import Workbook
    book=Workbook();book.active.title='Training';book.active['B3']='=1+1'
    buf=BytesIO();book.save(buf)
    row=read_locations('a.xlsx',buf.getvalue())['entries'][0]
    assert row['value']=='=1+1' and row['location']['cell']=='B3'
    assert row['location']['formula_not_executed']


def test_training_summary_50_vs_47_identifies_missing_people():
    from test_control_matrix import fixture,source,NOW
    from agent_core.control_matrix import evaluate
    p=fixture('A.6.3');people=[f'NV{i:03}' for i in range(1,51)]
    p['facts'].update(required_learner_ids=people,completed_learner_ids=people[:47])
    result=evaluate('A.6.3',[source(p)],'test-campaign',now=NOW)
    assert result['criteria'][0]['observations'][0]['problematic_ids']==['NV048','NV049','NV050']
    assert result['conclusion']=='Partially Compliant'
