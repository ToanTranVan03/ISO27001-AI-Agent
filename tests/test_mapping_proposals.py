import json

from evidence_collectors.located_reader import read_locations
from evidence_collectors.mapping_proposals import propose


class Model:
    def __init__(self, reply):
        self.reply = reply
        self.messages = None

    def chat(self, **kwargs):
        self.messages = kwargs["messages"]
        return {"message": {"content": json.dumps(self.reply)}}


def wrapper():
    return {
        "original_sha256": "a" * 64,
        "source_locations": read_locations(
            "roster.csv", b"code,system_id,period\nSENSITIVE-PRIVATE-ROW,ORG,2026-12\n"
        ),
    }


def test_only_headers_reach_model_and_proposal_still_requires_confirmation():
    model = Model({"tables": [{"scope": "csv", "header_row": 1, "columns": {"1": "employee_id"}}]})
    result = propose(wrapper(), "A.6.3", client=model)
    assert "SENSITIVE-PRIVATE-ROW" not in json.dumps(model.messages)
    assert result["valid"] and result["confirmation_required"]
    assert result["compliance_decision"] is False


def test_invalid_model_field_is_retained_but_never_applied():
    model = Model(
        {"tables": [{"scope": "csv", "header_row": 1, "columns": {"1": "execute_shell"}}]}
    )
    result = propose(wrapper(), "A.6.3", client=model)
    assert not result["valid"] and result["spec"] is None
    assert "execute_shell" in result["raw_proposal"]
    assert len(result["response_sha256"]) == 64


def test_model_cannot_relabel_a_row_it_has_not_received():
    model = Model({"tables": [{"scope": "csv", "header_row": 2, "columns": {"1": "employee_id"}}]})
    result = propose(wrapper(), "A.6.3", client=model)
    assert result["spec"] is None and not result["valid"]
