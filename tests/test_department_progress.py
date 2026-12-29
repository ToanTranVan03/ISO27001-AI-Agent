from backend.remediation import dashboard


def test_department_progress_counts_actions_once_and_overdue_separately():
    actions = [
        dict(state="CLOSED", department=" IT ", due_date="2026-01-01"),
        dict(state="VERIFIED", department="IT"),
        dict(state="REWORK", department="IT", due_date="2026-01-02"),
        dict(state="AWAITING_VERIFICATION", due_date="2026-01-03"),
    ]
    record = dict(
        kind="finding",
        record_id="f",
        document=dict(control_id="A.8.8", description="lab", actions=actions),
    )
    summary = dashboard([record], [], "2026-01-03")
    rows = {d["department"]: d for d in summary["by_department"]}
    assert rows["IT"]["total"] == 3
    assert rows["IT"]["completion_percent"] == 66.67
    assert rows["IT"]["overdue"] == rows["IT"]["rework"] == summary["overdue"] == 1
    assert rows["Chưa phân bộ phận"]["awaiting_verification"] == 1
    assert sum(d["completed"] for d in rows.values()) == summary["completed"] == 2
    assert sum(d["total"] for d in rows.values()) == summary["actions"] == 4
    assert dashboard([], [], "2026-01-03")["by_department"] == []
