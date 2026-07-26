#!/usr/bin/env python3
"""Interactive QEMU/KVM try harness for the Winnux Developer Preview desktop image.

Creates a temporary qcow2 from a local image, boots it under UEFI/KVM, and exposes
a localhost VNC display so a human can explore the desktop.

Safety:
- refuses host block devices
- only accepts local image tags
- VNC binds to 127.0.0.1 by default
- networking is off unless --network user is explicitly passed
- temporary disk is removed when the harness exits

This is not an installer and not approval to write to real disks.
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
import time
from collections.abc import Mapping
from pathlib import Path

ALLOWED_IMAGE_REFERENCES = frozenset(
    {
        "localhost/winnux-base:0.1-dev",
        "localhost/winnux-base:0.1-desktop",
    }
)
MAX_LOG_BYTES = 16 * 1024 * 1024


class DesktopTryError(RuntimeError):
    """Raised when the interactive try harness cannot preserve its safety contract."""


def require_executable(name: str) -> Path:
    resolved = shutil.which(name)
    if resolved is None:
        raise DesktopTryError(f"required executable is unavailable: {name}")
    executable = Path(resolved).resolve(strict=True)
    if not executable.is_file() or not os.access(executable, os.X_OK):
        raise DesktopTryError(f"required executable is not executable: {name}")
    return executable


def require_kvm_access() -> None:
    kvm = Path("/dev/kvm")
    try:
        kvm_status = kvm.stat()
    except OSError as error:
        raise DesktopTryError(f"could not inspect /dev/kvm: {error}") from error
    if not stat.S_ISCHR(kvm_status.st_mode):
        raise DesktopTryError("/dev/kvm is not a character device")
    if not os.access(kvm, os.R_OK | os.W_OK):
        raise DesktopTryError("current user does not have read/write access to /dev/kvm")


def require_external_regular_file(path: Path, label: str) -> Path:
    if path.is_symlink():
        raise DesktopTryError(f"{label} must not be a symbolic link")
    try:
        path_status = path.stat()
    except OSError as error:
        raise DesktopTryError(f"could not inspect {label}: {error}") from error
    if not stat.S_ISREG(path_status.st_mode):
        raise DesktopTryError(f"{label} must be a regular file")
    return path.resolve(strict=True)


def create_evidence_directory(path: Path) -> Path:
    if path.is_symlink() or path.exists():
        raise DesktopTryError("evidence directory must not already exist")
    parent = path.parent.resolve(strict=True)
    path.mkdir(mode=0o700)
    resolved = path.resolve(strict=True)
    if resolved.parent != parent:
        raise DesktopTryError("evidence directory resolved outside its requested parent")
    return resolved


def parse_vnc_bind(value: str) -> tuple[str, int]:
    if value.count(":") != 1:
        raise DesktopTryError("VNC bind must look like 127.0.0.1:5901")
    host, port_text = value.rsplit(":", 1)
    if host not in {"127.0.0.1", "localhost"}:
        raise DesktopTryError("VNC must bind only to 127.0.0.1 or localhost")
    try:
        port = int(port_text)
    except ValueError as error:
        raise DesktopTryError("VNC port must be an integer") from error
    if not 5900 <= port <= 5999:
        raise DesktopTryError("VNC port must be in 5900-5999 for this try harness")
    # QEMU VNC display number is port-5900 when using :N form; we use explicit host:port.
    return host, port


def build_disk_command(
    *,
    bcvk_binary: Path,
    image_reference: str,
    target_disk: Path,
    log_directory: Path,
) -> tuple[str, ...]:
    return (
        os.fspath(bcvk_binary),
        "to-disk",
        "--format=qcow2",
        "--filesystem=ext4",
        "--disk-size=20G",
        "--target-transport=containers-storage",
        "--memory=8192",
        "--vcpus=2",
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
    vnc_host: str,
    vnc_port: int,
    enable_user_network: bool,
) -> tuple[str, ...]:
    network: tuple[str, ...]
    if enable_user_network:
        network = ("-nic", "user,model=virtio-net-pci")
    else:
        network = ("-nic", "none")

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
        f"vnc={vnc_host}:{vnc_port - 5900}",
        "-monitor",
        "none",
        "-serial",
        f"file:{serial_log}",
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
        *network,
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
        raise DesktopTryError(f"{label} timeout must be positive")
    if output_path.is_symlink() or output_path.exists():
        raise DesktopTryError(f"{label} output path must be new and not a symbolic link")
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
                process.wait(timeout=1)
            raise DesktopTryError(
                f"{label} timed out after {timeout_seconds} seconds"
            ) from error
    if return_code != 0:
        raise DesktopTryError(f"{label} exited with status {return_code}")


def run_try_session(
    *,
    image_reference: str,
    firmware_code: Path,
    firmware_vars_template: Path,
    evidence_directory: Path,
    vnc_bind: str,
    enable_user_network: bool,
    disk_timeout_seconds: float,
) -> int:
    if image_reference not in ALLOWED_IMAGE_REFERENCES:
        raise DesktopTryError(
            "image reference must be localhost/winnux-base:0.1-dev "
            "or localhost/winnux-base:0.1-desktop"
        )

    vnc_host, vnc_port = parse_vnc_bind(vnc_bind)
    bcvk = require_executable("bcvk")
    qemu = require_executable("qemu-system-x86_64")
    qemu_img = require_executable("qemu-img")
    require_kvm_access()
    code = require_external_regular_file(firmware_code, "OVMF code firmware")
    vars_template = require_external_regular_file(
        firmware_vars_template, "OVMF variables template"
    )
    evidence = create_evidence_directory(evidence_directory)

    print(
        "WINNUX_DESKTOP_TRY starting\n"
        f"  image={image_reference}\n"
        f"  vnc={vnc_host}:{vnc_port}\n"
        f"  network={'user' if enable_user_network else 'none'}\n"
        "  account=winnux / password=winnux (Developer Preview only)\n"
        "  Connect a VNC client after the disk is prepared.\n"
        "  Press Ctrl+C here to stop the VM and delete the temporary disk.",
        flush=True,
    )

    with tempfile.TemporaryDirectory(prefix="winnux-qemu-try-") as temporary:
        runtime = Path(temporary).resolve(strict=True)
        disk = runtime / "winnux.qcow2"
        install_logs = runtime / "install-logs"
        install_logs.mkdir(mode=0o700)
        vars_copy = runtime / "OVMF_VARS.fd"
        serial_log = runtime / "serial.log"
        qemu_log = runtime / "qemu-process.log"

        repository_root = Path(__file__).resolve().parent.parent
        verifier = repository_root / "tests/image/verify_built_image.py"
        run_bounded(
            (sys.executable, os.fspath(verifier), image_reference),
            timeout_seconds=180,
            label="OCI image verifier",
            output_path=runtime / "image-verifier.log",
        )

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

        run_bounded(
            (os.fspath(qemu_img), "info", "--output=json", os.fspath(disk)),
            timeout_seconds=30,
            label="qemu-img validation",
            output_path=runtime / "qemu-img-info.json",
        )

        shutil.copyfile(vars_template, vars_copy)
        vars_copy.chmod(0o600)

        command = build_qemu_command(
            qemu_binary=qemu,
            firmware_code=code,
            firmware_vars=vars_copy,
            disk_image=disk,
            serial_log=serial_log,
            vnc_host=vnc_host,
            vnc_port=vnc_port,
            enable_user_network=enable_user_network,
        )

        print(
            f"WINNUX_DESKTOP_TRY ready: connect VNC to {vnc_host}:{vnc_port}",
            flush=True,
        )

        with qemu_log.open("xb") as output_file:
            process = subprocess.Popen(
                command,
                stdin=subprocess.DEVNULL,
                stdout=output_file,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
            try:
                while True:
                    return_code = process.poll()
                    if return_code is not None:
                        break
                    time.sleep(0.5)
            except KeyboardInterrupt:
                print("\nWINNUX_DESKTOP_TRY stopping on Ctrl+C", flush=True)
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait(timeout=5)
                return_code = process.returncode

        # Copy small evidence logs.
        for name in (
            "image-verifier.log",
            "bcvk-process.log",
            "qemu-img-info.json",
            "qemu-process.log",
            "serial.log",
        ):
            source = runtime / name
            if not source.is_file():
                continue
            if source.stat().st_size > MAX_LOG_BYTES:
                continue
            destination = evidence / name
            with source.open("rb") as src, destination.open("xb") as dst:
                shutil.copyfileobj(src, dst)

        result = {
            "schema_version": 1,
            "profile": "interactive-desktop-try",
            "image_reference": image_reference,
            "vnc": f"{vnc_host}:{vnc_port}",
            "network": "user" if enable_user_network else "none",
            "qemu_exit_code": return_code,
            "status": "stopped",
            "notes": [
                "Interactive try session; not graphical smoke pass/fail evidence.",
                "Trial account winnux/winnux is Developer Preview only.",
            ],
        }
        with (evidence / "result.json").open("x", encoding="utf-8") as output_file:
            json.dump(result, output_file, indent=2, sort_keys=True)
            output_file.write("\n")

    print(
        f"WINNUX_DESKTOP_TRY finished evidence={evidence_directory} "
        f"qemu_exit={return_code}",
        flush=True,
    )
    return 0 if return_code in (0, -signal.SIGTERM, -signal.SIGKILL) else 1


def parse_arguments(arguments: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Try the Winnux Developer Preview desktop under QEMU/KVM via VNC"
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
    parser.add_argument("--vnc", default="127.0.0.1:5901")
    parser.add_argument(
        "--network",
        choices=("none", "user"),
        default="none",
        help="none keeps networking disabled; user enables QEMU usermode NAT",
    )
    parser.add_argument("--disk-timeout", type=float, default=1200)
    return parser.parse_args(arguments)


def main(arguments: list[str] | None = None) -> int:
    options = parse_arguments(sys.argv[1:] if arguments is None else arguments)
    try:
        return run_try_session(
            image_reference=options.image,
            firmware_code=options.ovmf_code,
            firmware_vars_template=options.ovmf_vars,
            evidence_directory=options.evidence_directory,
            vnc_bind=options.vnc,
            enable_user_network=options.network == "user",
            disk_timeout_seconds=options.disk_timeout,
        )
    except DesktopTryError as error:
        print(f"WINNUX_DESKTOP_TRY_FAIL: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
