# Phase 4 QEMU/UEFI boot-foundation evidence

- **Date:** 2026-07-26
- **Branch:** `feature/phase-4-qemu-boot-foundation`
- **Branch base:** `d98ff2c93290d96d7855e570f4fa684ca4833679`
- **Release class:** Developer Preview
- **ADR 0002 status:** `Proposed` pending human architecture review

## Result summary

- Actual UEFI/KVM boot: verified
- Winnux boot marker: verified
- `multi-user.target`: verified
- Controlled shutdown: verified
- OCI verification and `bootc container lint`: verified separately before disk creation
- Graphical desktop: not verified
- Secure Boot: not verified
- Physical hardware: not verified
- Update and rollback: not verified
- Installation to a physical disk: not performed

This result verifies one headless x86-64 UEFI boot of the current minimal Winnux Developer Preview image under QEMU/KVM. It does not make the image suitable for a user's main computer and does not verify a graphical Winnux product.

## Tested inputs and host tools

The OCI image was built from the digest-pinned Fedora 44 bootc base documented in ADR 0002.

- Local image reference: `localhost/winnux-base:0.1-dev`
- Image ID: `f0cc694d5ddf3a4131d805d3a06cdd27cf4881a5bef313d89ebeb427e486847d`
- Local image digest: `sha256:a9163844434d40ad8a70d15772267f36ac0955df15683be4dfa64fca1bd218af`
- QEMU: `10.2.2-1.fc44`
- qemu-img: `10.2.2-1.fc44`
- bcvk: `0.18.0`
- edk2-ovmf: `20260508-6.fc44`
- virtiofsd: `1.14.0-1.fc44`
- Kernel observed in the guest: `7.1.4-204.fc44.x86_64`
- OVMF code SHA-256: `f73369ec9b0d1a0fd9638b24bd90594bf72a487735b0f9fb2af2820a986fd800`
- OVMF variables template SHA-256: `6ed987af3a3c155be71665f510eae3e007eda9b8b94afd59d45e91c4a11565cc`
- bcvk binary SHA-256: `96458f1734bdb6f122e7ec3c4500970063efb579a2bbb5426f1c66ace43eed70`

The test required read/write access to `/dev/kvm`. It did not permit a TCG fallback.

## Safety contract

The Python harness in `scripts/run_qemu_uefi_smoke.py` enforces the following properties without relying on Python `assert` statements:

1. bcvk, QEMU, qemu-img, OVMF, and KVM prerequisites are validated before disk creation.
2. The accepted image reference is restricted to the locally built `localhost/winnux-base:0.1-dev` image.
3. A unique runtime directory is created with `tempfile.TemporaryDirectory`.
4. The qcow2 target, writable OVMF variables copy, serial log, and subprocess logs are created only inside that runtime directory.
5. Symlinks, non-regular runtime files, paths outside the runtime directory, and special files are rejected.
6. QEMU uses `q35,accel=kvm`; no implicit TCG fallback is allowed.
7. OVMF code is attached read-only and only a temporary OVMF variables copy is writable.
8. QEMU networking is disabled with `-nic none`.
9. Disk-build and boot timeouts terminate the whole subprocess group and report failure.
10. Success requires QEMU exit status zero followed by ordered serial evidence:
    the exact Winnux boot marker, systemd poweroff, and ACPI S5.
11. A new evidence directory is required; previous evidence is never overwritten.
12. Runtime disks are removed automatically after the run.

No host block device was passed to bcvk or QEMU. bcvk presented the harness-created temporary qcow2 as `/dev/vdb` inside its isolated installer VM; that guest device was not a physical host disk. Post-run verification found no residual QEMU/bcvk process and no residual `winnux.qcow2` under `/tmp`.

The 16 MiB log-size check is applied after each bounded child process exits; it
is not yet enforced as a streaming limit while that process runs. The command
timeout bounds duration, but an unexpectedly verbose local tool can temporarily
consume more runtime-directory storage. This is a known local resource
limitation, not boot evidence.

## Commands executed

The OCI image was rebuilt and verified first:

```bash
./scripts/build-base-image.sh localhost/winnux-base:0.1-dev
```

The successful boot run used:

```bash
mkdir -p build/phase4-evidence
python3 scripts/run_qemu_uefi_smoke.py \
  --evidence-directory build/phase4-evidence/second-uefi-boot \
  --disk-timeout 900 \
  --boot-timeout 180
```

The harness passed these kernel arguments while creating the virtual disk:

```text
systemd.unit=winnux-qemu-smoke.target
winnux.qemu-smoke=1
console=ttyS0,115200n8
systemd.show_status=yes
```

The dedicated target is not enabled as the normal default target. It runs only when selected explicitly by the smoke-test kernel arguments.

## Fail-closed evidence

The first run failed closed. OVMF loaded GRUB and QEMU exited, but the serial log did not contain the Winnux marker. The machine-readable result remained `failed`; the run was not reported as boot success.

Root cause: the image lacked an explicit serial-console kernel argument. The smoke marker's `journal+console` output was therefore not observable in the serial evidence. A RED contract test was added for `console=ttyS0,115200n8` and `systemd.show_status=yes`, the harness was updated, and the complete disk-build and boot sequence was run again in a new evidence directory.

This rejected run demonstrates that OCI success, disk creation, OVMF/GRUB output, QEMU process completion, or exit status zero is not sufficient on its own.

## Successful boot evidence

The second run returned:

```text
QEMU_UEFI_SMOKE_PASS image=localhost/winnux-base:0.1-dev evidence=build/phase4-evidence/second-uefi-boot
```

The serial evidence showed the following ordered milestones:

1. OVMF loaded `UEFI Misc Device`.
2. GRUB 2.12 selected Fedora Linux 44.
3. Linux `7.1.4-204.fc44.x86_64` started with the required smoke and serial arguments.
4. systemd reached `multi-user.target`.
5. `winnux-qemu-smoke.service` started.
6. At guest time 5.726601 seconds, the exact marker was written:

   ```text
   WINNUX_QEMU_UEFI_BOOT_OK release=0.1 class=developer-preview
   ```

7. systemd detached filesystems and synchronized block devices.
8. At guest time 6.493072 seconds, systemd reported `Powering off.`
9. ACPI entered S5 and KVM exited hardware virtualization.

The result JSON records:

```json
{
  "controlled_shutdown": true,
  "disk_built": true,
  "graphical_desktop_verified": false,
  "oci_verified": true,
  "qemu_process_completed": true,
  "secure_boot_verified": false,
  "status": "passed",
  "uefi_boot_marker_reached": true
}
```

## Local evidence checksums

Raw logs are local ignored build artifacts and are not committed. The successful run produced these SHA-256 checksums:

| File | SHA-256 |
|---|---|
| `bcvk-process.log` | `43078067ea7b037709d16f076dfb95cb492aac30b6a6de1484c0978364c00ed1` |
| `image-verifier.log` | `55bcfda967b1616efd134132816794582c86a5cb5b33b7305fe49fda6f4e767f` |
| `qemu-img-info.json` | `e869cc6a3fe308356e1830254791f367d47c0b5f26f54e0cab975cc5b5da60d6` |
| `qemu-process.log` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `result.json` | `a4228853783526ba4e1478ee77236789711b3019c29693345ef82ea9214af6de` |
| `serial.log` | `f23f016e1fcd3692ed6e03ee3528ad3cb6278a1c2271f8193d826e3ae0c1b73a` |

The empty `qemu-process.log` is expected: QEMU diagnostics were empty while the guest console was captured separately in `serial.log`.

## Verification boundaries and next work

This evidence advances the system-image tracer bullet from OCI-only verification to one actual headless UEFI/KVM boot. ADR 0002 remains at Status: `Proposed` until a human reviews the architecture and evidence.

The following remain outside this result:

- KDE Plasma and Wayland composition,
- graphical login,
- Winnux Welcome inside the booted image,
- graphical or accessibility review,
- Secure Boot,
- update and rollback,
- installer behavior,
- Windows coexistence and BitLocker behavior,
- physical hardware support,
- release signing and publication.
