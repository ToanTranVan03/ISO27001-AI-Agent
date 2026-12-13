from datetime import UTC, datetime
from uuid import uuid4

import pytest

from compliance_ai import ac11 as core
from compliance_ai.ac11_windows import DryRun, WindowsTransport


class TestPort:
    __test__ = False
    provenance = "MOCK_TEST_ONLY"

    def __init__(self):
        binding = core.Binding(
            company_id=uuid4(),
            assessment_id=uuid4(),
            asset_id=uuid4(),
            vm_id=uuid4(),
            checkpoint_id=uuid4(),
            user_sid="S-1-5-21-1-2-3-1001",
        )
        self.mock = core.MockTransport(
            core.Observation(
                binding=binding,
                observed_at=datetime.now(UTC),
                seconds=900,
                revision=1,
                source="MOCK_TEST_ONLY",
                checkpoint_valid=True,
            )
        )
        self.preview_wrong = False
        self.drift = False

    def read_screen_lock(self, binding):
        return self.mock.read(binding)

    def what_if(self, plan):
        value = DryRun(
            binding=plan.binding,
            plan_hash=core.digest(plan),
            script_sha256=plan.script_sha256,
            what_if=True,
            changes_only_timeout=True,
            target_seconds=plan.target_seconds,
        )
        if self.drift:
            self.mock.current = self.mock.current.model_copy(update={"revision": 2, "seconds": 600})
        return value.model_copy(update={"target_seconds": 600}) if self.preview_wrong else value

    def set_timeout(self, plan):
        return self.mock.apply(plan)

    def restore_checkpoint(self, binding):
        assert binding == self.plan.binding
        return self.mock.recover(self.plan)


def test_adapter_requires_explicit_port_and_enablement():
    p = TestPort()
    b = p.mock.current.binding
    for adapter in (
        WindowsTransport(b, "a" * 64),
        WindowsTransport(b, "a" * 64, enabled=True),
        WindowsTransport(b, "a" * 64, port=p),
    ):
        with pytest.raises(PermissionError):
            adapter.read(b)
    assert p.mock.calls == []


@pytest.mark.parametrize(
    "variant", ["ok", "wrong_preview", "drift", "wrong_script", "wrong_target"]
)
def test_adapter_fixed_calls_and_dry_run_boundary(variant):
    p = TestPort()
    binding = p.mock.current.binding
    adapter = WindowsTransport(binding, "a" * 64, port=p, enabled=True)
    doc = core.propose(binding, uuid4(), uuid4(), 300, "research-v1", "a" * 64, adapter)
    plan = core.Plan.model_validate(doc["plan"])
    p.plan = plan
    if variant == "wrong_preview":
        p.preview_wrong = True
    if variant == "drift":
        p.drift = True
    if variant == "wrong_script":
        adapter.script_sha256 = "b" * 64
    if variant == "wrong_target":
        adapter.binding = binding.model_copy(update={"vm_id": uuid4()})
    if variant != "ok":
        with pytest.raises(ValueError):
            adapter.apply(plan)
        assert "apply" not in p.mock.calls
    else:
        assert adapter.apply(plan) and adapter.read(binding).seconds == 300
        assert adapter.recover(plan) and adapter.read(binding).seconds == 900
        assert adapter.provenance == "MOCK_TEST_ONLY"
