#!/usr/bin/env python3
"""Static contracts for the Winnux graphical greeter QEMU smoke path."""

from __future__ import annotations

import importlib.util
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SYSTEMD_DIRECTORY = REPOSITORY_ROOT / "images/base/files/usr/lib/systemd/system"
GRAPHICAL_SERVICE = SYSTEMD_DIRECTORY / "winnux-graphical-smoke.service"
GRAPHICAL_SCRIPT = (
    REPOSITORY_ROOT / "images/base/files/usr/libexec/winnux-graphical-smoke"
)
SMOKE_SERVICE = SYSTEMD_DIRECTORY / "winnux-qemu-smoke.service"
CONTAINERFILE = REPOSITORY_ROOT / "images/base/Containerfile"
HEADLESS_HARNESS = REPOSITORY_ROOT / "scripts/run_qemu_uefi_smoke.py"
GRAPHICAL_HARNESS = REPOSITORY_ROOT / "scripts/run_qemu_graphical_smoke.py"
CMAKE_LISTS = REPOSITORY_ROOT / "CMakeLists.txt"


def load_module(path: Path, name: str):
    specification = importlib.util.spec_from_file_location(name, path)
    if specification is None or specification.loader is None:
        raise AssertionError(f"could not load module from {path}")
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


class GraphicalSmokeDefinitionTest(unittest.TestCase):
    def test_graphical_smoke_is_kernel_argument_gated(self) -> None:
        self.assertTrue(GRAPHICAL_SERVICE.is_file())
        self.assertTrue(GRAPHICAL_SCRIPT.is_file())
        service = GRAPHICAL_SERVICE.read_text(encoding="utf-8")
        script = GRAPHICAL_SCRIPT.read_text(encoding="utf-8")
        containerfile = CONTAINERFILE.read_text(encoding="utf-8")

        self.assertIn("ConditionKernelCommandLine=winnux.graphical-smoke=1", service)
        self.assertIn("After=graphical.target display-manager.service", service)
        self.assertIn("WantedBy=graphical.target", service)
        self.assertIn("ExecStart=/usr/libexec/winnux-graphical-smoke", service)
        self.assertIn("WINNUX_GRAPHICAL_GREETER_OK", script)
        self.assertIn("WINNUX_GRAPHICAL_SESSION_FILE_OK", script)
        self.assertIn("WINNUX_GRAPHICAL_DISPLAY_MANAGER_OK", script)
        self.assertIn("WINNUX_DESKTOP_SESSION_OK", script)
        self.assertIn("WINNUX_WELCOME_INSTALLED_OK", script)
        self.assertIn("plasmashell", script)
        self.assertIn("systemctl --no-block poweroff", script)
        self.assertIn("set -eu", script)

        self.assertIn(
            "COPY images/base/files/usr/libexec/winnux-graphical-smoke "
            "/usr/libexec/winnux-graphical-smoke",
            containerfile,
        )
        self.assertIn(
            "COPY images/base/files/usr/lib/systemd/system/"
            "winnux-graphical-smoke.service "
            "/usr/lib/systemd/system/winnux-graphical-smoke.service",
            containerfile,
        )
        self.assertIn("systemctl enable winnux-graphical-smoke.service", containerfile)
        self.assertNotIn("systemctl start winnux-graphical-smoke", containerfile)

    def test_headless_and_graphical_smoke_remain_separate(self) -> None:
        headless = SMOKE_SERVICE.read_text(encoding="utf-8")
        graphical = GRAPHICAL_SERVICE.read_text(encoding="utf-8")
        self.assertIn("winnux.qemu-smoke=1", headless)
        self.assertIn("winnux.graphical-smoke=1", graphical)
        self.assertNotIn("winnux.graphical-smoke=1", headless)
        self.assertNotIn("winnux.qemu-smoke=1", graphical)

    def test_graphical_harness_requires_kvm_no_network_and_virtio_gpu(self) -> None:
        harness = load_module(GRAPHICAL_HARNESS, "run_qemu_graphical_smoke")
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
        self.assertIn("VGA", command)
        self.assertEqual(command[command.index("-display") + 1], "none")
        self.assertIn("-no-reboot", command)

        disk_command = harness.build_disk_command(
            bcvk_binary=Path("/usr/bin/true"),
            image_reference="localhost/winnux-base:0.1-dev",
            target_disk=Path("/tmp/winnux.qcow2"),
            log_directory=Path("/tmp/logs"),
        )
        self.assertIn("--disk-size=20G", disk_command)
        self.assertIn("--karg=winnux.graphical-smoke=1", disk_command)
        self.assertNotIn("systemd.unit=winnux-qemu-smoke.target", " ".join(disk_command))

    def test_graphical_harness_rejects_unknown_image_reference(self) -> None:
        harness = load_module(GRAPHICAL_HARNESS, "run_qemu_graphical_smoke_reject")
        with self.assertRaisesRegex(harness.GraphicalSmokeError, "image reference"):
            harness.run_graphical_smoke(
                image_reference="localhost/evil:latest",
                firmware_code=Path("/usr/share/edk2/ovmf/OVMF_CODE.fd"),
                firmware_vars_template=Path("/usr/share/edk2/ovmf/OVMF_VARS.fd"),
                evidence_directory=Path("/tmp/should-not-exist-winnux-evidence"),
                disk_timeout_seconds=1,
                boot_timeout_seconds=1,
            )

    def test_headless_harness_still_disables_network(self) -> None:
        headless = HEADLESS_HARNESS.read_text(encoding="utf-8")
        self.assertIn('"-nic"', headless)
        self.assertIn('"none"', headless)

    def test_graphical_contract_is_registered_with_ctest(self) -> None:
        cmake = CMAKE_LISTS.read_text(encoding="utf-8")
        self.assertIn("winnux-boot.graphical-smoke-contract", cmake)
        self.assertIn("tests/boot/test_graphical_smoke_definition.py", cmake)

    def test_serial_evidence_requires_ordered_markers(self) -> None:
        harness = load_module(GRAPHICAL_HARNESS, "run_qemu_graphical_smoke_markers")
        with tempfile.TemporaryDirectory() as temporary_directory:
            serial = Path(temporary_directory) / "serial.log"
            serial.write_bytes(
                b"noise\n"
                + harness.MARKER_SESSION_FILE
                + b"\n"
                + harness.MARKER_DISPLAY_MANAGER
                + b"\n"
                + harness.MARKER_GREETER
                + b"\n"
                + harness.MARKER_DESKTOP
                + b"\n"
                + harness.MARKER_WELCOME
                + b"\n"
                + harness.SYSTEMD_POWEROFF_MARKER
                + b"\n"
                + harness.ACPI_S5_MARKER
                + b"\n"
            )
            harness.require_serial_evidence(serial)

            bad = Path(temporary_directory) / "bad.log"
            bad.write_bytes(harness.MARKER_GREETER + b"\n")
            with self.assertRaisesRegex(harness.GraphicalSmokeError, "missing"):
                harness.require_serial_evidence(bad)


if __name__ == "__main__":
    unittest.main()
