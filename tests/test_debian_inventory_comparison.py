import pytest

from agent_core.graph_builder import build_iso_agent_graph
from scripts.compare_debian_inventory import APPROVED, CASES, PACKAGE, reference_status


@pytest.mark.parametrize(("name", "approved", "expected"), CASES)
def test_reference_applies_frozen_policy(name, approved, expected):
    assert reference_status(f"{PACKAGE}\tinstalled\t{APPROVED}", approved) == expected, name


def test_reference_rejects_wrong_package_or_unavailable_inventory():
    assert reference_status(f"dpkg\tinstalled\t{APPROVED}", APPROVED) == "Insufficient Evidence"
    assert reference_status("", APPROVED) == "Insufficient Evidence"


def test_graph_requires_lab_collector_and_rubric_together():
    with pytest.raises(ValueError, match="supplied together"):
        build_iso_agent_graph(lab_collector=lambda state: state)
