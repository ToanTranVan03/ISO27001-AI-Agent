import json
from backend import database
from agent_core import react_collection


def test_source_index_derives_scoped_routing_without_exposing_document_content(monkeypatch):
    calls=[]
    class Connection:
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def cursor(self):return self
        def execute(self,query,args):calls.append((query,args))
        def fetchall(self):return [('INCIDENT_REPORT','upload-source://A.6.8/a.csv',''),('POLICY','upload-source://A.6.8/form.docx','')]
    monkeypatch.setattr(database,'get_connection',lambda:Connection())
    assert database.evidence_source_index('A.6.8','trial-assessment')=={
        'read_configuration':2, 'read_inventory':0, 'read_probe_receipts':0}
    assert calls[0][1]==('trial-assessment','A.6.8') and 'is_sample=FALSE' in calls[0][0]


def test_qwen_sees_tool_source_counts_without_receiving_an_answer(monkeypatch):
    seen=[]
    class Client:
        def __init__(self,**kwargs):pass
        def chat(self,**kwargs):
            seen.append(kwargs);return {'message':{'content':'{"tool":"read_configuration","reason":"Read submitted documents"}'}}
    monkeypatch.setattr(react_collection.ollama,'Client',Client)
    state=dict(control_id='A.6.8',objective='Assess evidence',stored_source_counts={'read_configuration':4})
    assert react_collection.select_tool(state,['read_configuration','read_inventory'],5).tool=='read_configuration'
    content=json.loads(seen[0]['messages'][-1]['content'])
    assert content['stored_source_counts']==state['stored_source_counts']
    assert 'expected' not in content and 'ground_truth' not in content and 'facts' not in content
