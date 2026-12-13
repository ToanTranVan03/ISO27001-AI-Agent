from datetime import UTC,datetime
from uuid import uuid4

import pytest

from compliance_ai import ac11 as core
from compliance_ai.ac11_transports import Registry
from scripts.ac11_trial import trial_factory


def test_registration_is_explicit_and_no_fallback():
    registry=Registry()
    assert not registry.available('WINDOWS_PORT_TEST')
    with pytest.raises(ValueError):registry.register_windows_test_port(trial_factory)
    registry.register_windows_test_port(trial_factory,isolated=True)
    with pytest.raises(ValueError):registry.register_windows_test_port(trial_factory,isolated=True)


def test_legacy_plan_and_source_hash_preserved_without_profile():
    binding=core.Binding(company_id=uuid4(),assessment_id=uuid4(),asset_id=uuid4(),
        vm_id=uuid4(),checkpoint_id=uuid4(),user_sid='S-1-5-21-1-2-3-1001')
    assert 'profile_id' not in binding.model_dump(mode='json')
    before=core.Observation(binding=binding,observed_at=datetime.now(UTC),seconds=900,
                            checkpoint_valid=True,source='MOCK_TEST_ONLY',revision=1)
    doc=core.propose(binding,uuid4(),uuid4(),300,'legacy-v1','a'*64,core.MockTransport(before))
    # Canonical hash of the raw old shape equals the parsed model, without rewriting it.
    assert core.digest(doc['plan'])==core.digest(core.Plan.model_validate(doc['plan']))
    assert core.digest(doc['evidence'][0]['payload'])==doc['evidence'][0]['sha256']
    registry=Registry();registry.register_windows_test_port(trial_factory,isolated=True)
    with pytest.raises(ValueError):registry.resolve('WINDOWS_PORT_TEST',binding,before,'a'*64)
    with pytest.raises(ValueError):registry.resolve('WINRM',binding,before,'a'*64)


def test_windows_registration_cannot_return_a_mock_adapter():
    from backend.ac11_api import fixture
    from compliance_ai.ac11_transports import Session
    before=fixture(uuid4())
    def wrong(binding,initial,script_hash,snapshot):
        return Session(core.MockTransport(initial),lambda:{},lambda:[])
    registry=Registry();registry.register_windows_test_port(wrong,isolated=True)
    with pytest.raises(ValueError):
        registry.resolve('WINDOWS_PORT_TEST',before.binding,before,'a'*64)
