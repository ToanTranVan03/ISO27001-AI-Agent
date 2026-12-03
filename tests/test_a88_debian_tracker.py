import pytest

from evidence_collectors import a88_debian_tracker as tracker


def test_source_package_and_version_drive_comparison():
    mapping = tracker.read_source_map(
        b"lib-demo\t1:1.0-2+b1\tamd64\tdemo\t1:1.0-2\tinstalled\n"
        b"lib-fixed\t1.2-1\tamd64\tfixed\t1.2-1\tinstalled\n"
        b"lib-absent\t1.0\tamd64\tabsent\t1.0\tinstalled\n"
    )
    feed = {
        "demo": {"CVE-2099-9001": {"releases": {
            "bookworm": {"status": "resolved", "fixed_version": "1:1.0-2+b1"},
            "trixie": {"status": "resolved", "fixed_version": "0"},
        }}},
        "fixed": {"CVE-2099-9002": {"releases": {
            "bookworm": {"status": "resolved", "fixed_version": "1.2-1"},
        }}},
    }
    rows = tracker.compare_inventory(
        ["lib-demo\t1:1.0-2+b1", "lib-fixed\t1.2-1", "lib-absent\t1.0"],
        mapping, feed, "bookworm",
    )
    assert [row["status"] for row in rows] == [tracker.APPLIES, tracker.NO_MATCH, tracker.NO_MATCH]
    assert rows[0]["source_version"] == "1:1.0-2"
    assert rows[0]["applicable"][0]["cve"] == "CVE-2099-9001"
    assert "Không thấy gói nguồn" in rows[2]["reason"]


def test_other_release_and_missing_fields_are_not_compared():
    feed = {
        "other": {"CVE-2099-9003": {"releases": {
            "trixie": {"status": "resolved", "fixed_version": "9"},
        }}},
        "demo": {"CVE-2099-9004": {"releases": {
            "bookworm": {"status": "undetermined"},
        }}},
    }
    rows = tracker.compare_inventory(
        ["other\t1", "old\t1", "missing"],
        tracker.read_source_map(
            b"other\t1\tamd64\tother\t1\tinstalled\n"
            b"old\t2\tamd64\tdemo\t2\tinstalled\n"
        ),
        feed, "bookworm",
    )
    assert all(row["status"] == tracker.UNKNOWN for row in rows)
    assert "đúng bản phát hành" in rows[0]["reason"]
    assert "ánh xạ duy nhất" in rows[1]["reason"]
    assert "thiếu tên hoặc phiên bản" in rows[2]["reason"]
    with pytest.raises(ValueError, match="bullseye"):
        tracker.compare_inventory(["other\t1"], {}, feed, "bullseye")


def test_ambiguous_architecture_or_uninstalled_package_cannot_enrich_saved_row():
    feed = {"demo": {"CVE-2099-9005": {"releases": {
        "bookworm": {"status": "resolved", "fixed_version": "3"},
    }}}}
    mapping = tracker.read_source_map(
        b"multi\t1\tamd64\tdemo\t1\tinstalled\n"
        b"multi\t1\ti386\tdemo\t1\tinstalled\n"
        b"removed\t1\tamd64\tdemo\t1\tconfig-files\n"
    )
    rows = tracker.compare_inventory(["multi\t1", "removed\t1"], mapping, feed, "bookworm")
    assert all(row["status"] == tracker.UNKNOWN for row in rows)


def test_tracker_open_and_fixed_zero_semantics():
    record = {"status": "open", "repositories": {"bookworm": "2.0"}, "urgency": "unimportant"}
    assert tracker.issue_result("2.0", record)[0] == tracker.APPLIES
    assert tracker.issue_result("1.9", record)[0] == tracker.UNKNOWN
    assert tracker.issue_result("1.9", {"status": "resolved", "fixed_version": "0"})[0] == (
        tracker.NO_MATCH
    )
    assert tracker.issue_result("1.9", {"status": "resolved"})[0] == tracker.UNKNOWN


@pytest.mark.parametrize(
    ("left", "right", "sign"),
    [
        ("1:1.0-2", "2.5-9", 1),
        ("1.0~rc1", "1.0", -1),
        ("1.0-1+deb12u9", "1.0-1+deb12u10", -1),
        ("1.00", "1.0-0", 0),
        ("1.0+a", "1.0a", 1),
        ("1.0-2+b1", "1.0-2", 1),
    ],
)
def test_version_ordering(left, right, sign):
    order = tracker.compare_versions(left, right)
    assert (order > 0) - (order < 0) == sign
