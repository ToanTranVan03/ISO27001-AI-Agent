from datetime import datetime

import pytest

from agent_core.asset_receipts import resolve_returns

AT = datetime.fromisoformat('2026-12-12T00:00:00+07:00')


def receipt(identifier='R1', **extra):
    return dict(receipt_id=identifier, employee_id='NV-TEST', asset_id='LAP-1',
                return_status='returned', observed_at='2026-12-01T00:00:00+07:00', **extra)


@pytest.mark.parametrize('reverse', [False, True])
def test_unresolved_conflict_is_not_resolved_by_input_order(reverse):
    a = receipt()
    b = receipt('R2') | {'return_status': 'not_returned'}
    with pytest.raises(ValueError, match='mâu thuẫn'):
        resolve_returns([b, a] if reverse else [a, b], {'LAP-1'}, AT)


def test_duplicate_identical_receipt_does_not_add_an_asset():
    assert resolve_returns([receipt(), receipt()], {'LAP-1'}, AT)[0]
    with pytest.raises(ValueError, match='Thiếu'):
        resolve_returns([receipt(), receipt()], {'LAP-1', 'LAP-2'}, AT)


def test_same_identifier_with_different_content_is_unknown():
    with pytest.raises(ValueError, match='Cùng mã'):
        resolve_returns([receipt(), receipt() | {'return_status': 'not_returned'}], {'LAP-1'}, AT)


def test_missing_future_expired_and_wrong_asset_do_not_pass():
    for change in [{'observed_at': ''}, {'observed_at': '2027-01-01T00:00:00+07:00'},
                   {'expires_at': AT.isoformat()}, {'asset_id': 'OTHER'}]:
        with pytest.raises(ValueError):
            resolve_returns([receipt() | change], {'LAP-1'}, AT)


def test_explicit_linked_later_replacement_and_multiple_assets():
    old = receipt() | {'return_status': 'not_returned'}
    new = receipt('R2') | {'observed_at': '2026-12-02T00:00:00+07:00',
                           'supersedes_receipt_id': 'R1', 'supersession_reference': 'CHANGE-1',
                           'supersession_approved_by': 'REVIEWER-TEST'}
    second = receipt('R3') | {'asset_id': 'LAP-2'}
    assert resolve_returns([new, second, old], {'LAP-1', 'LAP-2'}, AT)[0]
    with pytest.raises(ValueError, match='căn cứ'):
        resolve_returns([old, new | {'supersession_reference': ''}], {'LAP-1'}, AT)
    assert not resolve_returns([new, second | {'return_status': 'not_returned'}, old], {'LAP-1', 'LAP-2'}, AT)[0]
