# Phase 5 graphical greeter QEMU smoke evidence

- **Date:** 2026-07-26
- **Branch:** `feature/phase-5-graphical-qemu-smoke`
- **Release class:** Developer Preview
- **Profile:** graphical greeter smoke only

## Result summary

| Check | Result |
| --- | --- |
| OCI verification | verified |
| Temporary qcow2 disk build | verified |
| UEFI/KVM QEMU boot | verified |
| Plasma Wayland session file present | verified (serial marker) |
| Display manager active | verified (serial marker) |
| Greeter smoke marker | verified (serial marker) |
| Controlled ACPI S5 shutdown | verified |
| Full Plasma desktop session | **not verified** |
| Panel layout | **not verified** |
| OpenGL / Vulkan / VA-API | **not verified** |
| Secure Boot | **not verified** |
| Physical hardware | **not verified** |
| Network | disabled in harness (`-nic none`) |

This result proves that the desktop package image can boot under UEFI/KVM far enough for a kernel-argument-gated greeter probe to observe an active display manager and emit ordered serial markers. It does **not** prove a logged-in Plasma desktop, Winnux panel branding, application launches, or hardware acceleration.

## Tested inputs and host tools

- Local image reference: `localhost/winnux-base:0.1-dev`
- Image ID: `b3b0f02e875a271691ad81b7ee8e1be83ada9215e0e75c8202181fd03cc91c9d`
- Harness: `scripts/run_qemu_graphical_smoke.py`
- Guest probe: `/usr/libexec/winnux-graphical-smoke` via `winnux-graphical-smoke.service`
- Kernel arguments added at disk install time:
  - `winnux.graphical-smoke=1`
  - `console=ttyS0,115200n8`
  - `systemd.show_status=yes`
- Default target remains `graphical.target` (not the headless smoke target)
- QEMU machine: `q35,accel=kvm`
- Display: emulated `VGA` with `-display none`
- Input: `virtio-tablet-pci`, `virtio-keyboard-pci`
- Networking: `-nic none`
- Disk size request: 20G qcow2
- Guest RAM request: 8192 MiB

## Safety contract

1. Only local image tags `localhost/winnux-base:0.1-dev` or `localhost/winnux-base:0.1-desktop` are accepted.
2. Writable VM artifacts are confined to a temporary runtime directory.
3. Symlinks and paths outside the runtime directory are rejected.
4. KVM is required; there is no silent TCG fallback.
5. Networking is disabled.
6. Evidence directories are never overwritten.
7. Success requires ordered serial markers and QEMU exit status zero.
8. The guest probe runs only when `winnux.graphical-smoke=1` is present on the kernel command line.

No host block device was passed to bcvk or QEMU.

## Commands executed

```bash
scripts/build-base-image.sh localhost/winnux-base:0.1-dev
mkdir -p build/phase5-evidence
python3 scripts/run_qemu_graphical_smoke.py \
  --image localhost/winnux-base:0.1-dev \
  --evidence-directory build/phase5-evidence/first-graphical-greeter \
  --disk-timeout 1200 \
  --boot-timeout 360
```

## Observed serial milestones

Ordered markers observed on the serial console:

1. `WINNUX_GRAPHICAL_SESSION_FILE_OK release=0.1 class=developer-preview`
2. `WINNUX_GRAPHICAL_DISPLAY_MANAGER_OK release=0.1 class=developer-preview`
3. `WINNUX_GRAPHICAL_GREETER_OK release=0.1 class=developer-preview`
4. `systemd-shutdown[1]: Powering off.`
5. `ACPI: PM: Preparing to enter system sleep state S5`

Machine-readable `result.json` recorded `"status": "passed"` with full-desktop and graphics fields remaining false.

## First failed attempt

An earlier attempt failed closed because the host QEMU package did not provide `virtio-gpu-pci`. The harness was corrected to use the `VGA` device model. That failed attempt was not reported as success.

## Relationship to headless smoke

The headless harness (`scripts/run_qemu_uefi_smoke.py`) remains the multi-user regression path and still:

- uses `winnux-qemu-smoke.target`,
- requires `winnux.qemu-smoke=1`,
- disables networking,
- does not claim graphical desktop verification.

Disk size for the headless path was raised to 20G so the desktop package composition can install into the temporary qcow2.

## Not performed

- screenshot capture,
- logged-in Plasma session,
- panel layout visual proof,
- scaling matrix (100/125/150/200%),
- browser or application launch,
- OpenGL/Vulkan/video decode,
- update/rollback after graphical packages,
- physical hardware.

## Next verification requirements

1. User session / autologin-or-test-user path for a real Plasma desktop marker.
2. Panel layout contracts and visual or machine-readable layout proof.
3. Optional screenshot evidence as a supplement only.
4. Reproducibility measurement for the desktop image composition.
5. Keep claiming hardware support labels only after documented device tests.
