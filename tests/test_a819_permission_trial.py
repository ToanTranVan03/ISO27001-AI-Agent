import pytest

from lab_a8.verify_a819 import package_check, permission_check


@pytest.mark.parametrize(("change", "expected"), [
    ({}, True),
    ({"approved_version": "other-version"}, False),
    ({"approved_version": None}, None),
    ({"expires_at": "2026-12-01T08:00:00+00:00"}, None),
    ({"expires_at": "2026-12-01T08:00:00.000001+00:00"}, True),
    ({"effective_at": "2026-12-01T08:00:00+00:00"}, True),
    ({"expires_at": "2026-12-02T00:00:00"}, None),
    ({"effective_at": "2026-12-01T09:00:00+00:00"}, None),
    ({"asset_id": "other-asset"}, None),
    ({"package": "other-package"}, None),
])
def test_package_needs_matching_current_catalog(change, expected):
    catalog = {
        "asset_id": "lab", "package": "base-files", "approved_version": "12",
        "effective_at": "2026-12-01T00:00:00+00:00", "expires_at": "2026-12-02T00:00:00+00:00",
        **change,
    }
    measurement = {
        "asset_id": "lab", "package": "base-files", "raw": "base-files\tinstalled\t12",
        "finished_at": "2026-12-01T08:00:00+00:00",
    }
    assert package_check(catalog, measurement)[0] is expected


@pytest.mark.parametrize(("admin_rc", "worker_rc", "worker_uid", "stderr", "expected"), [
    (0, 1, "1000", "", True),
    (0, 0, "1000", "", False),
    (1, 1, "1000", "", None),
    (0, 127, "1000", "", None),
    (0, 1, "1001", "", None),
    (0, 1, "1000", "Docker exec failed", None),
])
def test_permission_distinguishes_denial_from_an_invalid_probe(admin_rc, worker_rc, worker_uid, stderr, expected):
    probes = [
        dict(account="labadmin", uid="1001", test_w_rc=admin_rc, stderr=""),
        dict(account="labworker", uid=worker_uid, test_w_rc=worker_rc, stderr=stderr),
    ]
    assert permission_check(probes)[0] is expected
