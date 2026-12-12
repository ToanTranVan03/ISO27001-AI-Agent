from scripts.source_validation_metrics import metrics


def test_empty_scope_does_not_invent_zero_accuracy():
    assert metrics([])["agreement"] is None
    assert metrics([])["per_state"]["Compliant"]["false_positive_rate"] is None


def test_missing_and_false_pass_have_separate_denominators():
    result = metrics(
        [
            dict(expected="Insufficient Evidence", actual="Insufficient Evidence"),
            dict(expected="Insufficient Evidence", actual="Compliant"),
        ]
    )
    assert result["false_compliant"] == 1 and result["matched"] == 1
    assert result["per_state"]["Insufficient Evidence"]["recall"] == 0.5
    assert result["per_state"]["Compliant"]["recall"] is None
    assert result["per_state"]["Compliant"]["false_positive_rate"] == 0.5
