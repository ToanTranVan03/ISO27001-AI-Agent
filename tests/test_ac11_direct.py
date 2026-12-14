"""Simulated I/O only. No guest, credential or operational DB involved."""
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from uuid import uuid4
import hashlib
import json
import subprocess

import pytest
from backend import ac11_api as api
from compliance_ai import ac11_direct as mod
from compliance_ai.ac11_transports import Registry


@pytest.fixture
def target():
    return mod.Target(binding=api.fixture(uuid4()).binding, computer="LAB-CLIENT",
        vm_name="AC11-LAB",user="ac11_test",valid_until=datetime.now(UTC)+timedelta(hours=1),
        disposable=True,recovery_authorized=True,
        script_sha256=hashlib.sha256(mod.SCRIPT.read_bytes()).hexdigest())


@pytest.mark.parametrize("invalid", [
    {"valid_until":datetime(2020,1,1,tzinfo=UTC)}, {"script_sha256":"0"*64},
    {"disposable":False},{"recovery_authorized":False}
])
def test_direct_refuses_invalid_grant(target,invalid):
    with pytest.raises(ValueError):
        target.model_copy(update=invalid).check()


def test_disabled_without_server_grant(monkeypatch):
    monkeypatch.setenv("ISO_AC11_TRANSPORT",mod.DRIVER)
    monkeypatch.delenv("LAB_ENABLED",raising=False)
    assert not api.get_registry().available(mod.DRIVER)


@pytest.fixture
def simulated_io(target,monkeypatch):
    events=[]
    state={"seconds":900,"override":{}}
    monkeypatch.setenv("SystemRoot","synthetic")
    monkeypatch.setattr(mod,"configured",lambda:target)
    def fake(argv,**kwargs):
        assert argv[-1]==str(mod.SCRIPT) and "-File" in argv and "shell" not in kwargs
        data=json.loads(kwargs["input"])
        op=data["op"]
        events.append(op)
        b=target.binding
        row=dict(vm=str(b.vm_id),checkpoint=str(b.checkpoint_id),op=op,
                 sid=b.user_sid,profile=b.profile_id,computer=target.computer,
                 user=target.user,seconds=state["seconds"])
        if op=="apply":state["seconds"]=300
        if op=="restore":state["seconds"]=900
        return SimpleNamespace(stdout=json.dumps(row|state["override"]).encode())
    monkeypatch.setattr(subprocess,"run",fake)
    return events,state


@pytest.mark.parametrize("key",["vm","checkpoint","computer","sid","profile","user","op","seconds"])
def test_direct_rejects_mismatched_receipt(target,simulated_io,key):
    simulated_io[1]["override"]={key:"wrong"}
    with pytest.raises(ConnectionError):
        mod.DirectPort(target,{}).read_screen_lock(target.binding)


def test_direct_contract_with_simulated_process(target,simulated_io):
    from compliance_ai import ac11 as engine
    events,state=simulated_io
    reg=Registry(target)
    def open_session(snapshot=None):
        return reg.resolve(mod.DRIVER,target.binding,None,target.script_sha256,snapshot)
    operator,approver=uuid4(),uuid4()
    session=open_session()
    doc=engine.propose(target.binding,uuid4(),operator,300,"research-screen-lock-v1",
                       target.script_sha256,session.transport)
    assert events==["read"]
    with pytest.raises(ValueError):
        engine.execute(doc,operator,session.transport)
    engine.approve(doc,approver,"consultant","Simulated approval only")
    engine.execute(doc,operator,session.transport)
    engine.execute(doc,operator,session.transport)
    assert events.count("preview")==events.count("apply")==1
    assert events.index("preview")<events.index("apply")
    assert doc["state"]=="WAITING_VERIFICATION"
    session=open_session(session.snapshot())
    engine.measure(doc,operator,session.transport)
    assert doc["state"]=="AWAITING_VERIFICATION"
    engine.verify(doc,uuid4(),"verifier","Check synthetic receipt only")
    session=open_session(session.snapshot())
    engine.recover(doc,approver,session.transport)
    assert doc["state"]=="ROLLED_BACK"
    assert events[-2:]==["restore","read"]
    assert [x["payload"]["seconds"] for x in doc["evidence"]]==[900,300,900]
    assert state["seconds"]==900
