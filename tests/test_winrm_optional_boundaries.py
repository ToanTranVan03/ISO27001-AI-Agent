from pydantic import ValidationError
import pytest
from compliance_ai import lab


def target():
    return lab.Target(id='lab-01', hostname='LAB-WIN11-01', snapshot='not-proven',
                      provider='winrm_only', winrm_host='192.168.1.100')


def test_missing_optional_library_is_blocked(monkeypatch):
    monkeypatch.setenv('LAB_WINRM_USER', 'synthetic-user')
    monkeypatch.setenv('LAB_WINRM_PASSWORD', 'synthetic-secret')
    def missing(_name):
        raise ImportError('not installed')
    monkeypatch.setattr(lab.importlib, 'import_module', missing)
    result = lab.probe_winrm_screenlock(target(), tcp_check=lambda *_: True)
    assert result['connected'] is False
    assert 'pywinrm' in result['error']


def test_snapshot_name_does_not_prove_snapshot(monkeypatch):
    monkeypatch.setattr(lab, 'probe_winrm_screenlock', lambda *a, **kw: {'connected': True})
    result = lab.evaluate_target_preflight(target(), dry_run=False)
    assert result['ready'] is False
    assert result['hypervisor']['snapshot_verified'] is False


def test_public_hostname_cannot_bypass_private_ip_validation():
    with pytest.raises(ValidationError):
        lab.Target(id='lab-01', hostname='LAB-WIN11-01', snapshot='clean', winrm_host='example.com')


def test_no_vmware_installed_is_supported(monkeypatch):
    monkeypatch.setattr(lab, 'DEFAULT_VMRUN_PATHS', ())
    monkeypatch.setattr(lab.shutil, 'which', lambda *_: None)
    assert lab.locate_vmrun() is None
