#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
from collections.abc import Mapping
from pathlib import Path

BOOT_MARKER = b"WINNUX_QEMU_UEFI_BOOT_OK release=0.1 class=developer-preview"
SYSTEMD_POWEROFF_MARKER = b"systemd-shutdown[1]: Powering off."
ACPI_S5_MARKER = b"ACPI: PM: Preparing to enter system sleep state S5"
MAX_SERIAL_LOG_BYTES = 16 * 1024 * 1024


class SmokeTestError(RuntimeError):
    """Raised when the QEMU smoke test cannot preserve its safety contract."""


def require_owned_regular_file(path: Path, runtime_directory: Path, label: str) -> Path:
    """Return a resolved runtime file or fail closed on unsafe filesystem objects."""
    if runtime_directory.is_symlink():
        raise SmokeTestError("runtime directory must not be a symbolic link")
    try:
        runtime_status = runtime_directory.stat()
    except OSError as error:
        raise SmokeTestError(f"could not inspect runtime directory: {error}") from error
    if not stat.S_ISDIR(runtime_status.st_mode):
        raise SmokeTestError("runtime directory is not a directory")

    if path.is_symlink():
        raise SmokeTestError(f"{label} must not be a symbolic link")
    try:
        path_status = path.stat()
    except OSError as error:
        raise SmokeTestError(f"could not inspect {label}: {error}") from error
    if not stat.S_ISREG(path_status.st_mode):
        raise SmokeTestError(f"{label} must be a regular file")

    resolved_runtime = runtime_directory.resolve(strict=True)
    resolved_path = path.resolve(strict=True)
    if not resolved_path.is_relative_to(resolved_runtime):
        raise SmokeTestError(f"{label} is outside runtime directory")
    return resolved_path


def build_disk_command(
    *,
    bcvk_binary: Path,
    image_reference: str,
    target_disk: Path,
    log_directory: Path,
) -> tuple[str, ...]:
    """Build the fixed bcvk command that creates the temporary smoke disk."""
    return (
        os.fspath(bcvk_binary),
        "to-disk",
        "--format=qcow2",
        "--filesystem=ext4",
        "--disk-size=20G",
        "--target-transport=containers-storage",
        "--memory=4096",
        "--vcpus=2",
        "--karg=systemd.unit=winnux-qemu-smoke.target",
        "--karg=winnux.qemu-smoke=1",
        "--karg=console=ttyS0,115200n8",
        "--karg=systemd.show_status=yes",
        "--output=journal",
        f"--log-dir=journal,console={log_directory}",
        image_reference,
        os.fspath(target_disk),
    )


def run_bounded(
    command: tuple[str, ...],
    *,
    timeout_seconds: float,
    label: str,
    output_path: Path,
    environment: Mapping[str, str] | None = None,
) -> None:
    """Run one command without a shell and terminate its process group on timeout."""
    if timeout_seconds <= 0:
        raise SmokeTestError(f"{label} timeout must be positive")
    if output_path.is_symlink() or output_path.exists():
        raise SmokeTestError(f"{label} output path must be new and not a symbolic link")

    try:
        with output_path.open("xb") as output_file:
            process = subprocess.Popen(
                command,
                stdin=subprocess.DEVNULL,
                stdout=output_file,
                stderr=subprocess.STDOUT,
                start_new_session=True,
                env=environment,
            )
            try:
                return_code = process.wait(timeout=timeout_seconds)
            except subprocess.TimeoutExpired as error:
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    try:
                        process.wait(timeout=1)
                    except subprocess.TimeoutExpired as kill_error:
                        raise SmokeTestError(
                            f"{label} did not exit after SIGKILL"
                        ) from kill_error
                raise SmokeTestError(
                    f"{label} timed out after {timeout_seconds} seconds"
                ) from error
    except OSError as error:
        raise SmokeTestError(f"could not run {label}: {error}") from error

    if return_code != 0:
        raise SmokeTestError(f"{label} exited with status {return_code}")


def require_boot_marker(serial_log: Path) -> None:
    """Require the exact Winnux marker in a bounded regular serial-log file."""
    if serial_log.is_symlink():
        raise SmokeTestError("serial log must not be a symbolic link")
    try:
        serial_status = serial_log.stat()
    except OSError as error:
        raise SmokeTestError(f"could not inspect serial log: {error}") from error
    if not stat.S_ISREG(serial_status.st_mode):
        raise SmokeTestError("serial log must be a regular file")
    if serial_status.st_size > MAX_SERIAL_LOG_BYTES:
        raise SmokeTestError("serial log exceeds the safety size limit")
    try:
        serial_data = serial_log.read_bytes()
    except OSError as error:
        raise SmokeTestError(f"could not read serial log: {error}") from error
    if BOOT_MARKER not in serial_data:
        raise SmokeTestError("serial log does not contain the Winnux boot marker")


def require_controlled_shutdown(serial_log: Path) -> None:
    """Require an ordered boot marker, systemd poweroff, and ACPI S5 transition."""
    try:
        serial_data = serial_log.read_bytes()
    except OSError as error:
        raise SmokeTestError(f"could not read serial log: {error}") from error
    marker_position = serial_data.find(BOOT_MARKER)
    poweroff_position = serial_data.find(SYSTEMD_POWEROFF_MARKER)
    s5_position = serial_data.find(ACPI_S5_MARKER)
    if (
        min(marker_position, poweroff_position, s5_position) < 0
        or not marker_position < poweroff_position < s5_position
    ):
        raise SmokeTestError(
            "serial log does not prove an ordered controlled poweroff through ACPI S5"
        )


def build_qemu_command(
    *,
    qemu_binary: Path,
    firmware_code: Path,
    firmware_vars: Path,
    disk_image: Path,
    serial_log: Path,
) -> tuple[str, ...]:
    """Build the fixed headless KVM/UEFI command for the Winnux smoke profile."""
    return (
        os.fspath(qemu_binary),
        "-machine",
        "q35,accel=kvm",
        "-cpu",
        "host",
        "-m",
        "2048",
        "-smp",
        "2",
        "-nodefaults",
        "-display",
        "none",
        "-monitor",
        "none",
        "-serial",
        f"file:{serial_log}",
        "-drive",
        f"if=pflash,format=raw,readonly=on,file={firmware_code}",
        "-drive",
        f"if=pflash,format=raw,file={firmware_vars}",
        "-drive",
        f"if=none,id=winnuxdisk,format=qcow2,file={disk_image}",
        "-device",
        "virtio-blk-pci,drive=winnuxdisk,bootindex=1",
        "-nic",
        "none",
        "-no-reboot",
    )


def require_external_regular_file(path: Path, label: str) -> Path:
    """Validate a read-only host input without permitting symlink substitution."""
    if path.is_symlink():
        raise SmokeTestError(f"{label} must not be a symbolic link")
    try:
        path_status = path.stat()
    except OSError as error:
        raise SmokeTestError(f"could not inspect {label}: {error}") from error
    if not stat.S_ISREG(path_status.st_mode):
        raise SmokeTestError(f"{label} must be a regular file")
    return path.resolve(strict=True)


def require_executable(name: str) -> Path:
    """Resolve a required executable or fail before creating any virtual disk."""
    resolved = shutil.which(name)
    if resolved is None:
        raise SmokeTestError(f"required executable is unavailable: {name}")
    executable = Path(resolved).resolve(strict=True)
    if not executable.is_file() or not os.access(executable, os.X_OK):
        raise SmokeTestError(f"required executable is not executable: {name}")
    return executable


def require_kvm_access() -> None:
    """Require a writable KVM character device; never silently fall back to TCG."""
    kvm = Path("/dev/kvm")
    try:
        kvm_status = kvm.stat()
    except OSError as error:
        raise SmokeTestError(f"could not inspect /dev/kvm: {error}") from error
    if not stat.S_ISCHR(kvm_status.st_mode):
        raise SmokeTestError("/dev/kvm is not a character device")
    if not os.access(kvm, os.R_OK | os.W_OK):
        raise SmokeTestError("current user does not have read/write access to /dev/kvm")


def create_evidence_directory(path: Path) -> Path:
    """Create one new evidence directory without overwriting prior evidence."""
    if path.is_symlink() or path.exists():
        raise SmokeTestError("evidence directory must not already exist")
    parent = path.parent.resolve(strict=True)
    try:
        path.mkdir(mode=0o700)
    except OSError as error:
        raise SmokeTestError(f"could not create evidence directory: {error}") from error
    resolved = path.resolve(strict=True)
    if resolved.parent != parent:
        raise SmokeTestError("evidence directory resolved outside its requested parent")
    return resolved


def copy_runtime_evidence(runtime: Path, evidence: Path) -> None:
    """Copy only the fixed, bounded regular log allowlist out of temporary storage."""
    for name in (
        "image-verifier.log",
        "bcvk-process.log",
        "qemu-img-info.json",
        "qemu-process.log",
        "serial.log",
    ):
        source = runtime / name
        if not source.exists():
            continue
        validated = require_owned_regular_file(source, runtime, name)
        if validated.stat().st_size > MAX_SERIAL_LOG_BYTES:
            continue
        destination = evidence / name
        with validated.open("rb") as source_file, destination.open("xb") as output_file:
            shutil.copyfileobj(source_file, output_file)


def run_smoke_test(
    *,
    image_reference: str,
    firmware_code: Path,
    firmware_vars_template: Path,
    evidence_directory: Path,
    disk_timeout_seconds: float,
    boot_timeout_seconds: float,
) -> dict[str, object]:
    """Build and boot one temporary qcow2, returning machine-readable evidence."""
    if image_reference != "localhost/winnux-base:0.1-dev":
        raise SmokeTestError("image reference must be localhost/winnux-base:0.1-dev")

    bcvk = require_executable("bcvk")
    qemu = require_executable("qemu-system-x86_64")
    qemu_img = require_executable("qemu-img")
    require_kvm_access()
    code = require_external_regular_file(firmware_code, "OVMF code firmware")
    vars_template = require_external_regular_file(
        firmware_vars_template, "OVMF variables template"
    )
    evidence = create_evidence_directory(evidence_directory)

    result: dict[str, object] = {
        "schema_version": 1,
        "image_reference": image_reference,
        "oci_verified": False,
        "disk_built": False,
        "qemu_process_completed": False,
        "uefi_boot_marker_reached": False,
        "controlled_shutdown": False,
        "graphical_desktop_verified": False,
        "secure_boot_verified": False,
        "status": "failed",
    }
    failure: SmokeTestError | None = None

    with tempfile.TemporaryDirectory(prefix="winnux-qemu-uefi-") as temporary:
        runtime = Path(temporary).resolve(strict=True)
        disk = runtime / "winnux.qcow2"
        install_logs = runtime / "install-logs"
        install_logs.mkdir(mode=0o700)
        vars_copy = runtime / "OVMF_VARS.fd"
        serial_log = runtime / "serial.log"

        try:
            repository_root = Path(__file__).resolve().parent.parent
            verifier = repository_root / "tests/image/verify_built_image.py"
            run_bounded(
                (sys.executable, os.fspath(verifier), image_reference),
                timeout_seconds=120,
                label="OCI image verifier",
                output_path=runtime / "image-verifier.log",
            )
            result["oci_verified"] = True

            environment = os.environ.copy()
            environment["PATH"] = f"/usr/libexec:{environment.get('PATH', '')}"
            run_bounded(
                build_disk_command(
                    bcvk_binary=bcvk,
                    image_reference=image_reference,
                    target_disk=disk,
                    log_directory=install_logs,
                ),
                timeout_seconds=disk_timeout_seconds,
                label="bcvk disk build",
                output_path=runtime / "bcvk-process.log",
                environment=environment,
            )
            require_owned_regular_file(disk, runtime, "disk image")

            info_path = runtime / "qemu-img-info.json"
            run_bounded(
                (os.fspath(qemu_img), "info", "--output=json", os.fspath(disk)),
                timeout_seconds=30,
                label="qemu-img validation",
                output_path=info_path,
            )
            try:
                disk_info = json.loads(info_path.read_text(encoding="utf-8"))
            except (OSError, UnicodeError, json.JSONDecodeError) as error:
                raise SmokeTestError(f"invalid qemu-img evidence: {error}") from error
            if disk_info.get("format") != "qcow2":
                raise SmokeTestError("disk image is not qcow2")
            result["disk_built"] = True

            shutil.copyfile(vars_template, vars_copy)
            vars_copy.chmod(0o600)
            require_owned_regular_file(vars_copy, runtime, "OVMF variables copy")

            run_bounded(
                build_qemu_command(
                    qemu_binary=qemu,
                    firmware_code=code,
                    firmware_vars=vars_copy,
                    disk_image=disk,
                    serial_log=serial_log,
                ),
                timeout_seconds=boot_timeout_seconds,
                label="QEMU UEFI boot",
                output_path=runtime / "qemu-process.log",
            )
            result["qemu_process_completed"] = True
            require_owned_regular_file(serial_log, runtime, "serial log")
            require_boot_marker(serial_log)
            result["uefi_boot_marker_reached"] = True
            require_controlled_shutdown(serial_log)
            result["controlled_shutdown"] = True
            result["status"] = "passed"
        except SmokeTestError as error:
            result["error"] = str(error)
            failure = error
        finally:
            copy_runtime_evidence(runtime, evidence)

    metadata = evidence / "result.json"
    try:
        with metadata.open("x", encoding="utf-8") as output_file:
            json.dump(result, output_file, indent=2, sort_keys=True)
            output_file.write("\n")
    except OSError as error:
        raise SmokeTestError(f"could not write result evidence: {error}") from error

    if failure is not None:
        raise failure
    return result


def parse_arguments(arguments: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build and UEFI-boot a temporary Winnux qcow2 under KVM"
    )
    parser.add_argument(
        "--image", default="localhost/winnux-base:0.1-dev", help=argparse.SUPPRESS
    )
    parser.add_argument(
        "--ovmf-code",
        type=Path,
        default=Path("/usr/share/edk2/ovmf/OVMF_CODE.fd"),
    )
    parser.add_argument(
        "--ovmf-vars",
        type=Path,
        default=Path("/usr/share/edk2/ovmf/OVMF_VARS.fd"),
    )
    parser.add_argument("--evidence-directory", required=True, type=Path)
    parser.add_argument("--disk-timeout", type=float, default=900)
    parser.add_argument("--boot-timeout", type=float, default=180)
    return parser.parse_args(arguments)


def main(arguments: list[str] | None = None) -> int:
    options = parse_arguments(sys.argv[1:] if arguments is None else arguments)
    try:
        result = run_smoke_test(
            image_reference=options.image,
            firmware_code=options.ovmf_code,
            firmware_vars_template=options.ovmf_vars,
            evidence_directory=options.evidence_directory,
            disk_timeout_seconds=options.disk_timeout,
            boot_timeout_seconds=options.boot_timeout,
        )
    except SmokeTestError as error:
        print(f"QEMU_UEFI_SMOKE_FAIL: {error}", file=sys.stderr)
        return 1
    print(
        "QEMU_UEFI_SMOKE_PASS "
        f"image={result['image_reference']} evidence={options.evidence_directory}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
