#!/usr/bin/env python3
"""Static contracts for the gated Winnux Plasma Wayland session smoke."""

from __future__ import annotations

import importlib.util
import stat
import tempfile
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SYSTEMD_DIRECTORY = REPOSITORY_ROOT / "images/base/files/usr/lib/systemd/system"
LIBEXEC_DIRECTORY = REPOSITORY_ROOT / "images/base/files/usr/libexec"
PREPARE_SERVICE = SYSTEMD_DIRECTORY / "winnux-plasma-session-smoke-prepare.service"
SESSION_SERVICE = SYSTEMD_DIRECTORY / "winnux-plasma-session-smoke.service"
PREPARE_SCRIPT = LIBEXEC_DIRECTORY / "winnux-plasma-session-smoke-prepare"
SESSION_SCRIPT = LIBEXEC_DIRECTORY / "winnux-plasma-session-smoke"
CONTAINERFILE = REPOSITORY_ROOT / "images/base/Containerfile"
SESSION_HARNESS = REPOSITORY_ROOT / "scripts/run_qemu_plasma_session_smoke.py"
GREETER_HARNESS = REPOSITORY_ROOT / "scripts/run_qemu_graphical_smoke.py"
HEADLESS_HARNESS = REPOSITORY_ROOT / "scripts/run_qemu_uefi_smoke.py"
CMAKE_LISTS = REPOSITORY_ROOT / "CMakeLists.txt"


def load_module(path: Path, name: str):
    specification = importlib.util.spec_from_file_location(name, path)
    if specification is None or specification.loader is None:
        raise AssertionError(f"could not load module from {path}")
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


class PlasmaSessionSmokeDefinitionTest(unittest.TestCase):
    def test_services_and_scripts_are_kernel_argument_gated(self) -> None:
        prepare_service = PREPARE_SERVICE.read_text(encoding="utf-8")
        session_service = SESSION_SERVICE.read_text(encoding="utf-8")
        prepare_script = PREPARE_SCRIPT.read_text(encoding="utf-8")
        session_script = SESSION_SCRIPT.read_text(encoding="utf-8")

        for service in (prepare_service, session_service):
            self.assertIn(
                "ConditionKernelCommandLine=winnux.plasma-session-smoke=1",
                service,
            )
            self.assertIn("WantedBy=graphical.target", service)

        self.assertIn("Before=plasmalogin.service display-manager.service", prepare_service)
        self.assertIn("Requires=winnux-plasma-session-smoke-prepare.service", session_service)
        self.assertIn("set -euo pipefail", prepare_script)
        self.assertIn("set -euo pipefail", session_script)

    def test_normal_image_contains_no_smoke_user_or_autologin_config(self) -> None:
        containerfile = CONTAINERFILE.read_text(encoding="utf-8")
        prepare_script = PREPARE_SCRIPT.read_text(encoding="utf-8")

        self.assertIn("useradd --create-home", prepare_script)
        self.assertIn("Session=plasma.desktop", prepare_script)
        self.assertIn("reserved smoke user must not exist in the image", containerfile)
        self.assertIn(
            "test ! -e /etc/plasmalogin.conf.d/"
            "90-winnux-plasma-session-smoke.conf",
            containerfile,
        )
        self.assertNotIn("RUN useradd", containerfile)

    def test_session_probe_requires_user_wayland_shell_and_compositor(self) -> None:
        session_script = SESSION_SCRIPT.read_text(encoding="utf-8")
        self.assertIn("WINNUX_PLASMA_SESSION_USER_OK", session_script)
        self.assertIn("WINNUX_PLASMA_SESSION_WAYLAND_OK", session_script)
        self.assertIn("WINNUX_PLASMA_SESSION_SHELL_OK", session_script)
        self.assertIn("property=Type", session_script)
        self.assertIn("plasmashell", session_script)
        self.assertIn("kwin_wayland", session_script)
        self.assertIn("systemctl --no-block poweroff", session_script)

    def test_smoke_profiles_remain_separate(self) -> None:
        session = SESSION_HARNESS.read_text(encoding="utf-8")
        greeter = GREETER_HARNESS.read_text(encoding="utf-8")
        headless = HEADLESS_HARNESS.read_text(encoding="utf-8")
        self.assertIn("winnux.plasma-session-smoke=1", session)
        self.assertNotIn("winnux.graphical-smoke=1", session)
        self.assertNotIn("winnux.qemu-smoke=1", session)
        self.assertNotIn("winnux.plasma-session-smoke=1", greeter)
        self.assertNotIn("winnux.plasma-session-smoke=1", headless)

    def test_harness_requires_kvm_and_disables_network(self) -> None:
        harness = load_module(SESSION_HARNESS, "run_qemu_plasma_session_smoke")
        with tempfile.TemporaryDirectory() as temporary_directory:
            runtime = Path(temporary_directory)
            qemu = runtime / "qemu-system-x86_64"
            firmware_code = runtime / "OVMF_CODE.fd"
            firmware_vars = runtime / "OVMF_VARS.fd"
            disk_image = runtime / "winnux.qcow2"
            serial_log = runtime / "serial.log"
            for path in (qemu, firmware_code, firmware_vars, disk_image, serial_log):
                path.write_bytes(b"test")
            qemu.chmod(qemu.stat().st_mode | stat.S_IXUSR)

            command = harness.build_qemu_command(
                qemu_binary=qemu,
                firmware_code=firmware_code,
                firmware_vars=firmware_vars,
                disk_image=disk_image,
                serial_log=serial_log,
            )

        self.assertIn("q35,accel=kvm", command)
        self.assertEqual(command[command.index("-nic") + 1], "none")
        self.assertEqual(command[command.index("-display") + 1], "none")
        self.assertIn("-no-reboot", command)

        disk_command = harness.build_disk_command(
            bcvk_binary=Path("/usr/bin/true"),
            image_reference="localhost/winnux-base:0.1-dev",
            target_disk=Path("/tmp/winnux.qcow2"),
            log_directory=Path("/tmp/logs"),
        )
        self.assertIn("--karg=winnux.plasma-session-smoke=1", disk_command)
        self.assertIn("--disk-size=20G", disk_command)

    def test_serial_evidence_requires_ordered_session_markers(self) -> None:
        harness = load_module(SESSION_HARNESS, "plasma_session_markers")
        with tempfile.TemporaryDirectory() as temporary_directory:
            serial = Path(temporary_directory) / "serial.log"
            serial.write_bytes(
                harness.MARKER_USER_SESSION
                + b"\n"
                + harness.MARKER_WAYLAND_SESSION
                + b"\n"
                + harness.MARKER_PLASMASHELL
                + b"\n"
                + harness.SYSTEMD_POWEROFF_MARKER
                + b"\n"
                + harness.ACPI_S5_MARKER
                + b"\n"
            )
            harness.require_serial_evidence(serial)

            incomplete = Path(temporary_directory) / "incomplete.log"
            incomplete.write_bytes(harness.MARKER_USER_SESSION + b"\n")
            with self.assertRaisesRegex(harness.PlasmaSessionSmokeError, "missing"):
                harness.require_serial_evidence(incomplete)

    def test_contract_is_registered_with_ctest(self) -> None:
        cmake = CMAKE_LISTS.read_text(encoding="utf-8")
        self.assertIn("winnux-boot.plasma-session-smoke-contract", cmake)
        self.assertIn("tests/boot/test_plasma_session_smoke_definition.py", cmake)


if __name__ == "__main__":
    unittest.main()
