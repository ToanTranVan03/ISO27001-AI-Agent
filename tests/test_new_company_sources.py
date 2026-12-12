"""Frozen design labels for new organizations; never sent to the selector."""
import csv,json,random
from io import StringIO,BytesIO
import pytest
from openpyxl import Workbook
from agent_core.training_sources import evaluate
from evidence_collectors.source_intake import prepare,controls
from scripts.training_source_fixtures import AID

CASES={'complete':'Compliant','violation':'Partially Compliant','missing':'Insufficient Evidence','duplicate':'Insufficient Evidence','expired':'Insufficient Evidence','wrong_person':'Insufficient Evidence','wrong_period':'Insufficient Evidence','overclaim':'Insufficient Evidence','conflicting':'Insufficient Evidence','repair_still_failed':'Partially Compliant'}


from scripts.new_company_source_fixtures import dataset


@pytest.mark.parametrize('value',['03/04/2026 10:00:00+07:00','2026/12/12 10:00:00'])
def test_ambiguous_or_timezone_free_dates_are_not_guessed(value):
    from agent_core.training_sources import instant
    with pytest.raises(ValueError):instant(value)


@pytest.mark.parametrize('size',[17,29,43])
@pytest.mark.parametrize('case,expected',CASES.items())
def test_unseen_company_columns_dates_and_positions(size,case,expected):
    result=evaluate(dataset(size,case),AID)
    assert result is not None and result['total_subjects']==size
    assert result['conclusion']==expected
