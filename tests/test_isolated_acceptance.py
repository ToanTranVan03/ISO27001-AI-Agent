import pytest
from run_isolated_acceptance import validate_database


@pytest.mark.parametrize('name',['iso27001','postgres','iso_acceptance_wrong','iso_acceptance_123456789abc;DROP DATABASE postgres'])
def test_main_or_arbitrary_database_is_never_a_cleanup_target(name):
    with pytest.raises(ValueError):validate_database(name,'iso27001')


def test_only_generated_name_distinct_from_source_is_allowed():
    validate_database('iso_acceptance_123456789abc','iso27001')
    with pytest.raises(ValueError):validate_database('iso_acceptance_123456789abc','iso_acceptance_123456789abc')


def test_a88_baseline_is_shipped_with_source_and_hashes_match():
    from hashlib import sha256
    from run_isolated_acceptance import archived_a88_baseline
    source, raw = archived_a88_baseline()
    assert source['sha256_hash'] == sha256(raw).hexdigest()
    assert source['evidence_type'] == 'EVID_TECH_VULN_CONFIG'
    assert source['is_synthetic'] is True
    assert source['evidence_origin'] == 'CONTROL_RECORD_SYNTHETIC'
    assert b'INITIAL_CONTAINER_INVENTORY_SYNTHETIC_ADVISORY' in raw
    assert 'Historical lab input' in source['extracted_text']


def test_a88_baseline_rejects_changed_archive(monkeypatch):
    import scripts.verify_defense_archives as verification
    from run_isolated_acceptance import archived_a88_baseline
    monkeypatch.setattr(verification, 'verify_defense_archives', lambda: {'passed': False})
    with pytest.raises(ValueError, match='integrity'):
        archived_a88_baseline()


def test_resume_port_cannot_be_used_to_start_an_unrelated_trial():
    import subprocess
    import sys
    from pathlib import Path
    result = subprocess.run([sys.executable, str(Path(__file__).parents[1]/'run_isolated_acceptance.py'),
                             '--resume-port', '8002'], capture_output=True, text=True)
    assert result.returncode == 2
    assert '--resume-port requires --resume-a88-draft' in result.stderr


def test_a88_does_not_hide_other_indexed_dossier_tools(monkeypatch):
    from agent_core import react_collection as rc
    monkeypatch.setattr(rc.a88_live_reads, 'available', lambda *_: True)
    monkeypatch.setattr(rc.a819_live_reads, 'available', lambda *_: False)
    state = dict(assessment_id='lab', control_id='A.8.8',
                 stored_source_counts={'read_inventory': 1, 'read_configuration': 1},
                 react_observations=[{'tool': 'read_inventory', 'source_kind': 'stored_dossier'}])
    assert rc.remaining_tools(state) == ['read_configuration']
    state['react_observations'].append({'tool': 'read_configuration', 'source_kind': 'stored_dossier'})
    assert rc.remaining_tools(state) == list(rc.a88_live_reads.COMMANDS)


def test_failed_defense_create_keeps_log_without_publishing_current_pointer(tmp_path, monkeypatch):
    import subprocess
    import sys
    from pathlib import Path
    from scripts import defense_demo
    monkeypatch.setattr(defense_demo, 'ROOT', tmp_path)
    monkeypatch.setattr(sys, 'argv', ['defense_demo.py', '--create'])
    def failed(args, **kwargs):
        output = Path(args[args.index('--output')+1])
        output.write_text('{"passed":false}', encoding='utf8')
        raise subprocess.CalledProcessError(1, args)
    monkeypatch.setattr(subprocess, 'run', failed)
    with pytest.raises(subprocess.CalledProcessError):
        defense_demo.main()
    assert not (tmp_path/'work/defense-current/receipt.json').exists()
    failures = list((tmp_path/'work/defense-trials').glob('*/receipt.json'))
    assert len(failures) == 1 and 'false' in failures[0].read_text()


def test_demo_reopen_requires_build_and_free_port_but_not_live_model(monkeypatch):
    import socket
    from scripts import check_frontend_build, check_local_services, defense_demo
    monkeypatch.setattr(check_local_services, "main", lambda: pytest.fail("offline resume"))
    monkeypatch.setattr(check_frontend_build, "check", lambda root: {})
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        monkeypatch.setattr(defense_demo, "PORT", sock.getsockname()[1])
        with pytest.raises(defense_demo.StartupError, match="đang bận"):
            defense_demo.preflight(False)
    defense_demo.preflight(False)
    monkeypatch.setattr(check_frontend_build, "check", lambda root: (_ for _ in ()).throw(FileNotFoundError()))
    with pytest.raises(defense_demo.StartupError, match="run build"):
        defense_demo.preflight(False)


def test_demo_create_needs_exact_lab_identity(monkeypatch):
    from scripts import check_frontend_build, check_local_services, defense_demo
    from evidence_collectors import a88_live_reads as live
    monkeypatch.setattr(defense_demo, "PORT", 0)
    monkeypatch.setattr(check_frontend_build, "check", lambda root: {})
    monkeypatch.setattr(check_local_services, "main", lambda: 0)
    monkeypatch.setattr(live, "docker_read", lambda *args: "other image true")
    with pytest.raises(defense_demo.StartupError, match="tài sản"):
        defense_demo.preflight(True)
    monkeypatch.setattr(live, "docker_read", lambda *args: f"{live.ASSET} {live.IMAGE} true")
    defense_demo.preflight(True)
