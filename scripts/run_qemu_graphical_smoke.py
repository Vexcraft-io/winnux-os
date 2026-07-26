#!/usr/bin/env python3
"""Fail-closed QEMU/KVM graphical greeter smoke for the Winnux desktop image.

Proves that a temporary qcow2 built from the local desktop image can boot under
UEFI/KVM to graphical.target far enough for the kernel-argument-gated greeter
smoke markers to appear on the serial console.

Does not prove a full Plasma desktop session, panel layout, OpenGL, Vulkan,
VA-API, Secure Boot, networking, physical hardware, or production readiness.
Does not weaken the headless multi-user smoke harness safety contract.
"""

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

ALLOWED_IMAGE_REFERENCES = frozenset(
    {
        "localhost/winnux-base:0.1-dev",
        "localhost/winnux-base:0.1-desktop",
    }
)
MARKER_SESSION_FILE = (
    b"WINNUX_GRAPHICAL_SESSION_FILE_OK release=0.1 class=developer-preview"
)
MARKER_DISPLAY_MANAGER = (
    b"WINNUX_GRAPHICAL_DISPLAY_MANAGER_OK release=0.1 class=developer-preview"
)
MARKER_GREETER = b"WINNUX_GRAPHICAL_GREETER_OK release=0.1 class=developer-preview"
MARKER_DESKTOP = b"WINNUX_DESKTOP_SESSION_OK release=0.1 class=developer-preview"
MARKER_WELCOME = b"WINNUX_WELCOME_INSTALLED_OK release=0.1 class=developer-preview"
SYSTEMD_POWEROFF_MARKER = b"systemd-shutdown[1]: Powering off."
ACPI_S5_MARKER = b"ACPI: PM: Preparing to enter system sleep state S5"
MAX_SERIAL_LOG_BYTES = 16 * 1024 * 1024


class GraphicalSmokeError(RuntimeError):
    """Raised when the graphical smoke test cannot preserve its safety contract."""


def require_owned_regular_file(path: Path, runtime_directory: Path, label: str) -> Path:
    if runtime_directory.is_symlink():
        raise GraphicalSmokeError("runtime directory must not be a symbolic link")
    try:
        runtime_status = runtime_directory.stat()
    except OSError as error:
        raise GraphicalSmokeError(
            f"could not inspect runtime directory: {error}"
        ) from error
    if not stat.S_ISDIR(runtime_status.st_mode):
        raise GraphicalSmokeError("runtime directory is not a directory")

    if path.is_symlink():
        raise GraphicalSmokeError(f"{label} must not be a symbolic link")
    try:
        path_status = path.stat()
    except OSError as error:
        raise GraphicalSmokeError(f"could not inspect {label}: {error}") from error
    if not stat.S_ISREG(path_status.st_mode):
        raise GraphicalSmokeError(f"{label} must be a regular file")

    resolved_runtime = runtime_directory.resolve(strict=True)
    resolved_path = path.resolve(strict=True)
    if not resolved_path.is_relative_to(resolved_runtime):
        raise GraphicalSmokeError(f"{label} is outside runtime directory")
    return resolved_path


def build_disk_command(
    *,
    bcvk_binary: Path,
    image_reference: str,
    target_disk: Path,
    log_directory: Path,
) -> tuple[str, ...]:
    """Create a temporary qcow2 that boots the default graphical target."""
    return (
        os.fspath(bcvk_binary),
        "to-disk",
        "--format=qcow2",
        "--filesystem=ext4",
        "--disk-size=20G",
        "--target-transport=containers-storage",
        "--memory=8192",
        "--vcpus=2",
        "--karg=winnux.graphical-smoke=1",
        "--karg=console=ttyS0,115200n8",
        "--karg=systemd.show_status=yes",
        "--output=journal",
        f"--log-dir=journal,console={log_directory}",
        image_reference,
        os.fspath(target_disk),
    )


def build_qemu_command(
    *,
    qemu_binary: Path,
    firmware_code: Path,
    firmware_vars: Path,
    disk_image: Path,
    serial_log: Path,
) -> tuple[str, ...]:
    """Build the fixed headless-display KVM/UEFI command with virtio-gpu."""
    return (
        os.fspath(qemu_binary),
        "-machine",
        "q35,accel=kvm",
        "-cpu",
        "host",
        "-m",
        "8192",
        "-smp",
        "2",
        "-nodefaults",
        "-display",
        "none",
        "-monitor",
        "none",
        "-serial",
        f"file:{serial_log}",
        # Prefer a widely packaged display model. Some host QEMU builds omit virtio-gpu.
        "-device",
        "VGA",
        "-device",
        "virtio-tablet-pci",
        "-device",
        "virtio-keyboard-pci",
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


def run_bounded(
    command: tuple[str, ...],
    *,
    timeout_seconds: float,
    label: str,
    output_path: Path,
    environment: Mapping[str, str] | None = None,
) -> None:
    if timeout_seconds <= 0:
        raise GraphicalSmokeError(f"{label} timeout must be positive")
    if output_path.is_symlink() or output_path.exists():
        raise GraphicalSmokeError(
            f"{label} output path must be new and not a symbolic link"
        )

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
                        raise GraphicalSmokeError(
                            f"{label} did not exit after SIGKILL"
                        ) from kill_error
                raise GraphicalSmokeError(
                    f"{label} timed out after {timeout_seconds} seconds"
                ) from error
    except OSError as error:
        raise GraphicalSmokeError(f"could not run {label}: {error}") from error

    if return_code != 0:
        raise GraphicalSmokeError(f"{label} exited with status {return_code}")


def require_serial_evidence(serial_log: Path) -> None:
    if serial_log.is_symlink():
        raise GraphicalSmokeError("serial log must not be a symbolic link")
    try:
        serial_status = serial_log.stat()
    except OSError as error:
        raise GraphicalSmokeError(f"could not inspect serial log: {error}") from error
    if not stat.S_ISREG(serial_status.st_mode):
        raise GraphicalSmokeError("serial log must be a regular file")
    if serial_status.st_size > MAX_SERIAL_LOG_BYTES:
        raise GraphicalSmokeError("serial log exceeds the safety size limit")
    try:
        serial_data = serial_log.read_bytes()
    except OSError as error:
        raise GraphicalSmokeError(f"could not read serial log: {error}") from error

    positions = {
        "session_file": serial_data.find(MARKER_SESSION_FILE),
        "display_manager": serial_data.find(MARKER_DISPLAY_MANAGER),
        "greeter": serial_data.find(MARKER_GREETER),
        "desktop": serial_data.find(MARKER_DESKTOP),
        "welcome": serial_data.find(MARKER_WELCOME),
        "poweroff": serial_data.find(SYSTEMD_POWEROFF_MARKER),
        "s5": serial_data.find(ACPI_S5_MARKER),
    }
    if any(position < 0 for position in positions.values()):
        raise GraphicalSmokeError(
            "serial log is missing required graphical smoke markers or shutdown evidence"
        )
    if not (
        positions["session_file"]
        < positions["display_manager"]
        < positions["greeter"]
        < positions["desktop"]
        < positions["welcome"]
        < positions["poweroff"]
        < positions["s5"]
    ):
        raise GraphicalSmokeError(
            "serial log does not prove ordered greeter, desktop session, and ACPI S5"
        )


def require_external_regular_file(path: Path, label: str) -> Path:
    if path.is_symlink():
        raise GraphicalSmokeError(f"{label} must not be a symbolic link")
    try:
        path_status = path.stat()
    except OSError as error:
        raise GraphicalSmokeError(f"could not inspect {label}: {error}") from error
    if not stat.S_ISREG(path_status.st_mode):
        raise GraphicalSmokeError(f"{label} must be a regular file")
    return path.resolve(strict=True)


def require_executable(name: str) -> Path:
    resolved = shutil.which(name)
    if resolved is None:
        raise GraphicalSmokeError(f"required executable is unavailable: {name}")
    executable = Path(resolved).resolve(strict=True)
    if not executable.is_file() or not os.access(executable, os.X_OK):
        raise GraphicalSmokeError(f"required executable is not executable: {name}")
    return executable


def require_kvm_access() -> None:
    kvm = Path("/dev/kvm")
    try:
        kvm_status = kvm.stat()
    except OSError as error:
        raise GraphicalSmokeError(f"could not inspect /dev/kvm: {error}") from error
    if not stat.S_ISCHR(kvm_status.st_mode):
        raise GraphicalSmokeError("/dev/kvm is not a character device")
    if not os.access(kvm, os.R_OK | os.W_OK):
        raise GraphicalSmokeError(
            "current user does not have read/write access to /dev/kvm"
        )


def create_evidence_directory(path: Path) -> Path:
    if path.is_symlink() or path.exists():
        raise GraphicalSmokeError("evidence directory must not already exist")
    parent = path.parent.resolve(strict=True)
    try:
        path.mkdir(mode=0o700)
    except OSError as error:
        raise GraphicalSmokeError(
            f"could not create evidence directory: {error}"
        ) from error
    resolved = path.resolve(strict=True)
    if resolved.parent != parent:
        raise GraphicalSmokeError(
            "evidence directory resolved outside its requested parent"
        )
    return resolved


def copy_runtime_evidence(runtime: Path, evidence: Path) -> None:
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


def run_graphical_smoke(
    *,
    image_reference: str,
    firmware_code: Path,
    firmware_vars_template: Path,
    evidence_directory: Path,
    disk_timeout_seconds: float,
    boot_timeout_seconds: float,
) -> dict[str, object]:
    if image_reference not in ALLOWED_IMAGE_REFERENCES:
        raise GraphicalSmokeError(
            "image reference must be localhost/winnux-base:0.1-dev "
            "or localhost/winnux-base:0.1-desktop"
        )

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
        "profile": "graphical-greeter-smoke",
        "image_reference": image_reference,
        "oci_verified": False,
        "disk_built": False,
        "qemu_process_completed": False,
        "graphical_session_file_marker": False,
        "graphical_display_manager_marker": False,
        "graphical_greeter_marker": False,
        "desktop_session_marker": False,
        "welcome_installed_marker": False,
        "controlled_shutdown": False,
        "full_plasma_desktop_verified": False,
        "panel_layout_verified": False,
        "opengl_verified": False,
        "vulkan_verified": False,
        "secure_boot_verified": False,
        "physical_hardware_verified": False,
        "status": "failed",
    }
    failure: GraphicalSmokeError | None = None

    with tempfile.TemporaryDirectory(prefix="winnux-qemu-graphical-") as temporary:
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
                timeout_seconds=180,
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
                raise GraphicalSmokeError(
                    f"invalid qemu-img evidence: {error}"
                ) from error
            if disk_info.get("format") != "qcow2":
                raise GraphicalSmokeError("disk image is not qcow2")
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
                label="QEMU graphical greeter boot",
                output_path=runtime / "qemu-process.log",
            )
            result["qemu_process_completed"] = True
            require_owned_regular_file(serial_log, runtime, "serial log")
            require_serial_evidence(serial_log)
            result["graphical_session_file_marker"] = True
            result["graphical_display_manager_marker"] = True
            result["graphical_greeter_marker"] = True
            result["desktop_session_marker"] = True
            result["welcome_installed_marker"] = True
            # Desktop session marker proves plasmashell for the trial user, not panel art.
            result["full_plasma_desktop_verified"] = False
            result["controlled_shutdown"] = True
            result["status"] = "passed"
        except GraphicalSmokeError as error:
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
        raise GraphicalSmokeError(f"could not write result evidence: {error}") from error

    if failure is not None:
        raise failure
    return result


def parse_arguments(arguments: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Build and UEFI-boot a temporary Winnux desktop qcow2 and collect "
            "serial greeter smoke evidence under KVM"
        )
    )
    parser.add_argument(
        "--image",
        default="localhost/winnux-base:0.1-dev",
        choices=sorted(ALLOWED_IMAGE_REFERENCES),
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
    parser.add_argument("--disk-timeout", type=float, default=1200)
    parser.add_argument("--boot-timeout", type=float, default=420)
    return parser.parse_args(arguments)


def main(arguments: list[str] | None = None) -> int:
    options = parse_arguments(sys.argv[1:] if arguments is None else arguments)
    try:
        result = run_graphical_smoke(
            image_reference=options.image,
            firmware_code=options.ovmf_code,
            firmware_vars_template=options.ovmf_vars,
            evidence_directory=options.evidence_directory,
            disk_timeout_seconds=options.disk_timeout,
            boot_timeout_seconds=options.boot_timeout,
        )
    except GraphicalSmokeError as error:
        print(f"QEMU_GRAPHICAL_SMOKE_FAIL: {error}", file=sys.stderr)
        return 1
    print(
        "QEMU_GRAPHICAL_SMOKE_PASS "
        f"image={result['image_reference']} evidence={options.evidence_directory} "
        "scope=greeter+desktop-session"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
