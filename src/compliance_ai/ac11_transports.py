"""Server-owned transport registry. No request-selected drivers or dynamic imports."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from compliance_ai.ac11 import Binding, MockTransport, Observation, Transport, digest
from compliance_ai.ac11_direct import DRIVER, DirectPort, Target
from compliance_ai.ac11_vmware_winrm import DRIVER as VMWARE_WINRM_DRIVER
from compliance_ai.ac11_vmware_winrm import VmwareWinrmPort, VmwareWinrmTarget
from compliance_ai.ac11_windows import WindowsTransport


@dataclass
class Session:
    transport: Transport
    snapshot: Callable[[], dict[str, Any]]
    audit: Callable[[], list[dict[str, Any]]]


Factory = Callable[[Binding, Observation, str, dict[str, Any]], Session]


def mock_factory(
    binding: Binding, initial: Observation, script_hash: str, snapshot: dict[str, Any]
) -> Session:
    current = Observation.model_validate(snapshot.get("current", initial.model_dump(mode="json")))
    transport = MockTransport(current)
    return Session(
        transport,
        lambda: {"current": transport.current.model_dump(mode="json")},
        lambda: [{"operation": op, "adapter": "MockTransport"} for op in transport.calls],
    )


class Registry:
    def __init__(
        self,
        target: Target | None = None,
        vmware_target: VmwareWinrmTarget | None = None,
    ) -> None:
        self.target = target
        self.vmware_target = vmware_target
        self._factories: dict[str, Factory] = {"MOCK_TEST_ONLY": mock_factory}

    def register_windows_test_port(self, factory: Factory, *, isolated: bool = False) -> None:
        if not isolated:
            raise ValueError("Chỉ được tiêm WindowsPort thử trong môi trường kiểm thử cô lập.")
        if "WINDOWS_PORT_TEST" in self._factories:
            raise ValueError("Transport đã đăng ký; không thay factory đang dùng.")
        self._factories["WINDOWS_PORT_TEST"] = factory

    def available(self, name: str) -> bool:
        return (
            name in self._factories
            or (name == DRIVER and self.target is not None)
            or (name == VMWARE_WINRM_DRIVER and self.vmware_target is not None)
        )

    def resolve(
        self,
        name: str,
        binding: Binding,
        initial: Observation | None,
        script_hash: str,
        snapshot: dict[str, Any] | None = None,
    ) -> Session:
        if name == DRIVER and self.target:
            self.target.check()
            if binding != self.target.binding or script_hash != self.target.script_sha256:
                raise ValueError("Sai đích hoặc hash Hyper-V.")
            port = DirectPort(self.target, snapshot or {})
            driver = WindowsTransport(binding, script_hash, port=port, enabled=True)
            return Session(driver, port.snapshot, lambda: list(driver.events))
        if name == VMWARE_WINRM_DRIVER and self.vmware_target:
            self.vmware_target.check()
            if (
                binding != self.vmware_target.binding
                or script_hash != self.vmware_target.script_sha256
            ):
                raise ValueError("Sai đích hoặc hash VMware/WinRM.")
            vm_port = VmwareWinrmPort(self.vmware_target, snapshot or {})
            vm_driver = WindowsTransport(binding, script_hash, port=vm_port, enabled=True)
            return Session(vm_driver, vm_port.snapshot, lambda: list(vm_driver.events))
        if initial is None:
            raise ValueError("Thiếu nguồn thử.")
        factory = self._factories.get(name)
        if factory is None:
            raise ValueError("BLOCKED: transport chưa đăng ký; không fallback sang mock.")
        if name == "WINDOWS_PORT_TEST" and not binding.profile_id:
            raise ValueError("Thiếu profile được allowlist cùng user SID.")
        session = factory(binding, initial, script_hash, snapshot or {})
        if name == "WINDOWS_PORT_TEST" and (
            not isinstance(session.transport, WindowsTransport)
            or not session.transport.enabled
            or session.transport.port is None
        ):
            raise ValueError(
                "Chưa có WindowsTransport/port được tiêm hợp lệ; không dùng Mock thay thế."
            )
        if session.transport.provenance != "MOCK_TEST_ONLY":
            raise ValueError("Port kiểm thử không được khai nguồn WINRM hoặc thực thi VM thật.")
        return session

    def config_hash(self, name: str, binding: Binding, script_hash: str) -> str:
        target_extra: dict[str, Any] = {}
        if name == DRIVER and self.target is not None:
            target_extra = {"target": digest(self.target)}
        elif name == VMWARE_WINRM_DRIVER and self.vmware_target is not None:
            target_extra = {"target": digest(self.vmware_target)}
        return digest(
            {
                **target_extra,
                "transport_id": name,
                "binding": binding.model_dump(mode="json"),
                "script_sha256": script_hash,
                "policy_version": "research-screen-lock-v1",
            }
        )
