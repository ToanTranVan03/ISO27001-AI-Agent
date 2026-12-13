import json
import subprocess
from uuid import UUID

import pytest

from compliance_ai.lab import Target, probe_hyperv

VM_ID = '00000000-0000-0000-0000-000000000001'


@pytest.mark.parametrize('variant,expected', [
    ('matching', True), ('wrong_vm', False), ('wrong_name', False),
    ('missing', False), ('other_checkpoint', False), ('malformed', False),
])
def test_checkpoint_belongs_to_exact_vm(monkeypatch, variant, expected):
    value = dict(Name='LAB-01', Id=VM_ID, State='Running',
                 Snapshots=[dict(Name='clean', Id='checkpoint-1', VMId=VM_ID)])
    if variant == 'wrong_vm':
        value['Snapshots'][0]['VMId'] = 'other-vm'
    elif variant == 'wrong_name':
        value['Name'] = 'LAB-02'
    elif variant == 'missing':
        value['Snapshots'] = []
    elif variant == 'other_checkpoint':
        value['Snapshots'][0]['Name'] = 'other'
    elif variant == 'malformed':
        value = []

    def read(command, **kwargs):
        assert 'Get-VMSnapshot' in command[-1]
        assert all(word not in command[-1] for word in ('Set-VM', 'Restore-', 'Checkpoint-VM'))
        return subprocess.CompletedProcess(command, 0, json.dumps(value), '')

    monkeypatch.setattr(subprocess, 'run', read)
    result = probe_hyperv(Target(id='lab-01', hostname='LAB-01', snapshot='clean',
                                 provider='hyperv', vm_id=UUID(VM_ID)))
    assert result['snapshot_verified'] is expected
    assert bool(result['error']) is not expected


def test_hyperv_timeout_stays_blocked(monkeypatch):
    def timeout(command, **kwargs):
        raise subprocess.TimeoutExpired(command, 15)
    monkeypatch.setattr(subprocess, 'run', timeout)
    result = probe_hyperv(Target(id='lab-01', hostname='LAB-01', snapshot='clean', provider='hyperv'))
    assert not result['snapshot_verified'] and not result['vm_running'] and result['error']
