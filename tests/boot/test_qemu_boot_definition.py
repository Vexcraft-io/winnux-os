#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import os
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SYSTEMD_DIRECTORY = REPOSITORY_ROOT / "images/base/files/usr/lib/systemd/system"
SMOKE_SERVICE = SYSTEMD_DIRECTORY / "winnux-qemu-smoke.service"
SMOKE_TARGET = SYSTEMD_DIRECTORY / "winnux-qemu-smoke.target"
CONTAINERFILE = REPOSITORY_ROOT / "images/base/Containerfile"
QEMU_HARNESS = REPOSITORY_ROOT / "scripts/run_qemu_uefi_smoke.py"
PHASE_FOUR_EVIDENCE = REPOSITORY_ROOT / "docs/testing/phase-4-qemu-foundation.md"


def load_harness():
    if not QEMU_HARNESS.is_file():
        raise AssertionError("missing QEMU UEFI smoke harness")
    specification = importlib.util.spec_from_file_location(
        "run_qemu_uefi_smoke", QEMU_HARNESS
    )
    if specification is None or specification.loader is None:
        raise AssertionError("could not load QEMU UEFI smoke harness")
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


class QemuBootDefinitionTest(unittest.TestCase):
    def test_smoke_target_is_explicit_gated_and_self_terminating(self) -> None:
        self.assertTrue(SMOKE_SERVICE.is_file(), "missing QEMU smoke service")
        self.assertTrue(SMOKE_TARGET.is_file(), "missing QEMU smoke target")

        service = SMOKE_SERVICE.read_text(encoding="utf-8")
        target = SMOKE_TARGET.read_text(encoding="utf-8")
        containerfile = CONTAINERFILE.read_text(encoding="utf-8")

        self.assertIn("ConditionKernelCommandLine=winnux.qemu-smoke=1", service)
        self.assertIn("After=multi-user.target", service)
        self.assertIn("Type=oneshot", service)
        self.assertIn(
            "ExecStart=/usr/bin/echo WINNUX_QEMU_UEFI_BOOT_OK "
            "release=0.1 class=developer-preview",
            service,
        )
        self.assertIn("ExecStart=/usr/bin/systemctl --no-block poweroff", service)
        self.assertIn("StandardOutput=journal+console", service)

        self.assertIn("Requires=multi-user.target winnux-qemu-smoke.service", target)
        self.assertIn("After=multi-user.target winnux-qemu-smoke.service", target)
        self.assertIn("AllowIsolate=yes", target)

        service_copy = (
            "COPY images/base/files/usr/lib/systemd/system/winnux-qemu-smoke.service "
            "/usr/lib/systemd/system/winnux-qemu-smoke.service"
        )
        target_copy = (
            "COPY images/base/files/usr/lib/systemd/system/winnux-qemu-smoke.target "
            "/usr/lib/systemd/system/winnux-qemu-smoke.target"
        )
        self.assertIn(service_copy, containerfile)
        self.assertIn(target_copy, containerfile)
        self.assertNotIn("systemctl enable winnux-qemu-smoke", containerfile)

    def test_qemu_command_requires_kvm_uefi_serial_and_no_network(self) -> None:
        harness = load_harness()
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

        self.assertIsInstance(command, tuple)
        self.assertEqual(command[0], os.fspath(qemu))
        self.assertIn("q35,accel=kvm", command)
        self.assertIn("host", command)
        self.assertIn("none", command)
        self.assertIn(f"file:{serial_log}", command)
        self.assertIn(
            f"if=pflash,format=raw,readonly=on,file={firmware_code}", command
        )
        self.assertIn(f"if=pflash,format=raw,file={firmware_vars}", command)
        self.assertIn(
            f"if=none,id=winnuxdisk,format=qcow2,file={disk_image}", command
        )
        self.assertIn("virtio-blk-pci,drive=winnuxdisk,bootindex=1", command)
        self.assertEqual(command[command.index("-nic") + 1], "none")
        self.assertIn("-no-reboot", command)

    def test_writable_runtime_files_must_be_owned_regular_files(self) -> None:
        harness = load_harness()
        self.assertTrue(
            hasattr(harness, "require_owned_regular_file"),
            "missing writable runtime-file validator",
        )

        with tempfile.TemporaryDirectory() as temporary_directory:
            runtime = Path(temporary_directory) / "runtime"
            runtime.mkdir()
            owned_file = runtime / "owned.qcow2"
            owned_file.write_bytes(b"qcow2")
            outside_file = Path(temporary_directory) / "outside.qcow2"
            outside_file.write_bytes(b"outside")
            linked_file = runtime / "linked.qcow2"
            linked_file.symlink_to(owned_file)

            validated = harness.require_owned_regular_file(
                owned_file, runtime, "disk image"
            )
            self.assertEqual(validated, owned_file.resolve())

            with self.assertRaisesRegex(harness.SmokeTestError, "outside runtime"):
                harness.require_owned_regular_file(
                    outside_file, runtime, "disk image"
                )
            with self.assertRaisesRegex(harness.SmokeTestError, "symbolic link"):
                harness.require_owned_regular_file(
                    linked_file, runtime, "disk image"
                )
            with self.assertRaisesRegex(harness.SmokeTestError, "regular file"):
                harness.require_owned_regular_file(Path("/dev/null"), runtime, "disk image")

    def test_disk_builder_uses_local_image_and_smoke_kernel_arguments(self) -> None:
        harness = load_harness()
        self.assertTrue(
            hasattr(harness, "build_disk_command"),
            "missing bootc disk command builder",
        )

        with tempfile.TemporaryDirectory() as temporary_directory:
            runtime = Path(temporary_directory)
            bcvk = runtime / "bcvk"
            target_disk = runtime / "winnux.qcow2"
            log_directory = runtime / "install-logs"
            bcvk.write_bytes(b"test")
            bcvk.chmod(bcvk.stat().st_mode | stat.S_IXUSR)
            log_directory.mkdir()

            command = harness.build_disk_command(
                bcvk_binary=bcvk,
                image_reference="localhost/winnux-base:0.1-dev",
                target_disk=target_disk,
                log_directory=log_directory,
            )

        self.assertIsInstance(command, tuple)
        self.assertEqual(command[0], os.fspath(bcvk))
        self.assertEqual(command[1], "to-disk")
        self.assertIn("--format=qcow2", command)
        self.assertIn("--filesystem=ext4", command)
        self.assertIn("--disk-size=20G", command)
        self.assertIn("--target-transport=containers-storage", command)
        self.assertIn("--karg=systemd.unit=winnux-qemu-smoke.target", command)
        self.assertIn("--karg=winnux.qemu-smoke=1", command)
        self.assertIn("--karg=console=ttyS0,115200n8", command)
        self.assertIn("--karg=systemd.show_status=yes", command)
        self.assertIn(f"--log-dir=journal,console={log_directory}", command)
        self.assertEqual(command[-2], "localhost/winnux-base:0.1-dev")
        self.assertEqual(command[-1], os.fspath(target_disk))
        self.assertNotRegex(" ".join(command), r"(?:^|\s)/dev/")

    def test_timeout_and_missing_boot_marker_fail_closed(self) -> None:
        harness = load_harness()
        self.assertTrue(hasattr(harness, "run_bounded"), "missing timeout runner")
        self.assertTrue(
            hasattr(harness, "require_boot_marker"), "missing boot-marker verifier"
        )

        with tempfile.TemporaryDirectory() as temporary_directory:
            runtime = Path(temporary_directory)
            process_log = runtime / "process.log"
            started = time.monotonic()
            with self.assertRaisesRegex(harness.SmokeTestError, "timed out"):
                harness.run_bounded(
                    (
                        sys.executable,
                        "-c",
                        "import signal, time; "
                        "signal.signal(signal.SIGTERM, signal.SIG_IGN); "
                        "time.sleep(5)",
                    ),
                    timeout_seconds=0.2,
                    label="test process",
                    output_path=process_log,
                )
            self.assertLess(time.monotonic() - started, 2.0)

            serial_log = runtime / "serial.log"
            serial_log.write_text("Reached target Multi-User System\n", encoding="utf-8")
            with self.assertRaisesRegex(harness.SmokeTestError, "boot marker"):
                harness.require_boot_marker(serial_log)

            serial_log.write_text(
                "WINNUX_QEMU_UEFI_BOOT_OK release=0.1 class=developer-preview\n",
                encoding="utf-8",
            )
            harness.require_boot_marker(serial_log)

    def test_reboot_after_marker_is_not_controlled_shutdown(self) -> None:
        harness = load_harness()
        self.assertTrue(
            hasattr(harness, "require_controlled_shutdown"),
            "missing controlled-shutdown verifier",
        )

        with tempfile.TemporaryDirectory() as temporary_directory:
            serial_log = Path(temporary_directory) / "serial.log"
            serial_log.write_bytes(
                harness.BOOT_MARKER + b"\nreboot: Restarting system\n"
            )
            with self.assertRaisesRegex(harness.SmokeTestError, "controlled poweroff"):
                harness.require_controlled_shutdown(serial_log)

            serial_log.write_bytes(
                harness.BOOT_MARKER
                + b"\nsystemd-shutdown[1]: Powering off.\n"
                + b"ACPI: PM: Preparing to enter system sleep state S5\n"
            )
            harness.require_controlled_shutdown(serial_log)

    def test_sigkill_wait_timeout_is_reported_fail_closed(self) -> None:
        harness = load_harness()
        command = ("fake-timeout-process",)
        process = mock.Mock(pid=43210)
        process.wait.side_effect = (
            subprocess.TimeoutExpired(command, 0.01),
            subprocess.TimeoutExpired(command, 1),
            subprocess.TimeoutExpired(command, 1),
        )

        with tempfile.TemporaryDirectory() as temporary_directory:
            process_log = Path(temporary_directory) / "process.log"
            with (
                mock.patch.object(harness.subprocess, "Popen", return_value=process),
                mock.patch.object(harness.os, "killpg") as kill_process_group,
            ):
                try:
                    with self.assertRaisesRegex(
                        harness.SmokeTestError, "after SIGKILL"
                    ):
                        harness.run_bounded(
                            command,
                            timeout_seconds=0.01,
                            label="test process",
                            output_path=process_log,
                        )
                except subprocess.TimeoutExpired:
                    self.fail("raw TimeoutExpired escaped after SIGKILL")

        self.assertEqual(
            kill_process_group.call_args_list,
            [
                mock.call(process.pid, harness.signal.SIGTERM),
                mock.call(process.pid, harness.signal.SIGKILL),
            ],
        )

    def test_phase_four_evidence_has_explicit_proof_boundaries(self) -> None:
        self.assertTrue(PHASE_FOUR_EVIDENCE.is_file(), "missing Phase 4 evidence")
        evidence = PHASE_FOUR_EVIDENCE.read_text(encoding="utf-8")
        required_statements = (
            "Actual UEFI/KVM boot: verified",
            "Winnux boot marker: verified",
            "Controlled shutdown: verified",
            "Graphical desktop: not verified",
            "Secure Boot: not verified",
            "Physical hardware: not verified",
            "The first run failed closed",
            "No host block device was passed to bcvk or QEMU",
        )
        for statement in required_statements:
            self.assertIn(statement, evidence)
        self.assertIn("Status: `Proposed`", evidence)

    def test_boot_contract_is_registered_with_ctest(self) -> None:
        cmake = (REPOSITORY_ROOT / "CMakeLists.txt").read_text(encoding="utf-8")
        self.assertIn("NAME winnux-boot.foundation-contract", cmake)
        self.assertIn("tests/boot/test_qemu_boot_definition.py", cmake)


if __name__ == "__main__":
    unittest.main()
