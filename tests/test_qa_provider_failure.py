import socket
from urllib.parse import urlparse

import pytest

from run_isolated_acceptance import qa_provider_failure_host


def test_fault_injection_is_opt_in_and_does_not_accept_arbitrary_targets():
    assert qa_provider_failure_host(None) is None
    assert qa_provider_failure_host('') is None
    for mode in ('http://example.org', 'production', 'timeout'):
        with pytest.raises(ValueError):
            qa_provider_failure_host(mode)


def test_connection_fault_uses_a_closed_loopback_port():
    target = urlparse(qa_provider_failure_host('connection'))
    assert target.scheme == 'http'
    assert target.hostname == '127.0.0.1'
    with socket.socket() as probe:
        probe.settimeout(1)
        assert probe.connect_ex((target.hostname, target.port)) != 0
