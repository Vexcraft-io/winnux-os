# Winnux bootc image foundation (desktop package vertical)

This is the Winnux 0.1 system image definition. It is a Developer Preview composition, not a certified operating system. A successful image build or headless UEFI smoke boot does not verify graphical login, Plasma session quality, hardware acceleration, or physical devices.

## Scope

The current vertical:

- is based on a digest-pinned Fedora 44 bootc image (ADR 0002),
- adds machine-readable Winnux Developer Preview metadata,
- leaves the Fedora `os-release` unchanged,
- installs an explicit Plasma/Wayland desktop package set from `desktop-packages.required`,
- refuses the excluded package set in `desktop-packages.excluded` as a build contract,
- enables Plasma Login Manager (`plasmalogin.service`) and `graphical.target` as the normal default,
- keeps the kernel-argument-gated `winnux-qemu-smoke.target` available and not the normal default,
- records the approved Wayland session metadata in `/usr/lib/winnux/desktop-session.env`,
- runs `bootc container lint`,
- contains no installer or disk-management logic.

Product decisions for this package set are in:

- [`docs/adr/0005-desktop-and-image-baseline.md`](../../docs/adr/0005-desktop-and-image-baseline.md) (Proposed)
- [`docs/image/manifests/winnux-0.1-desktop-packages.md`](../../docs/image/manifests/winnux-0.1-desktop-packages.md)

## Build and verify

From the repository root:

```bash
scripts/build-base-image.sh
```

The script runs static image definition contracts (including desktop package contracts), builds `localhost/winnux-base:0.1-dev` explicitly for `linux/amd64` with `--pull=never`, then runs runtime verification. The exact digest-pinned base image must already exist in local Podman storage. Otherwise, the script stops with an explicit pull command.

Desktop package installation requires network access to Fedora repositories during `podman build`. Do not replace the explicit package list with a general `dnf update`.

Static contracts without a full rebuild:

```bash
python3 tests/image/test_image_definition.py
python3 tests/image/test_desktop_definition.py
python3 tests/boot/test_qemu_boot_definition.py
```

For a clean two-build comparison after package changes:

```bash
scripts/check-image-reproducibility.sh
```

The build script uses a fixed epoch and rewrites layer timestamps. Reproducibility must be re-measured after desktop package additions; Phase 3 minimal-image evidence does not cover this composition.

## QEMU/UEFI headless smoke test

After building the local image, run the fail-closed headless harness with a new evidence directory:

```bash
mkdir -p build/phase4-evidence
python3 scripts/run_qemu_uefi_smoke.py \
  --evidence-directory build/phase4-evidence/manual-run
```

The harness requires KVM, QEMU, qemu-img, bcvk, and OVMF. It creates only temporary writable VM files, disables networking, requires the exact Winnux serial marker on the smoke target, and removes the virtual disk after the run. It refuses to overwrite an existing evidence directory.

Headless smoke success after desktop packages only proves that the larger image still reaches multi-user smoke markers when the smoke kernel arguments are used. It does not prove the greeter or Plasma session.

## QEMU graphical greeter smoke test

This path boots the default `graphical.target` with a kernel-argument-gated greeter probe. It does not replace the headless harness.

```bash
mkdir -p build/phase5-evidence
python3 scripts/run_qemu_graphical_smoke.py \
  --image localhost/winnux-base:0.1-dev \
  --evidence-directory build/phase5-evidence/first-graphical-greeter
```

Safety contract highlights:

- only the local image tags `localhost/winnux-base:0.1-dev` or `localhost/winnux-base:0.1-desktop`,
- temporary qcow2 only; no host block devices,
- networking disabled (`-nic none`),
- KVM required with no TCG fallback,
- emulated VGA display device with `-display none` for CI-friendly collection,
- success requires ordered serial markers for the Plasma Wayland session file, active display manager, greeter smoke marker, and controlled ACPI S5 shutdown.

Passing this test proves greeter progress, a Plasma session for the trial user, and that Winnux Welcome is installed. It does **not** prove panel branding quality, OpenGL, Vulkan, VA-API, or physical hardware.

## Interactive desktop try (human)

For a hands-on Developer Preview session over localhost VNC:

```bash
scripts/build-base-image.sh localhost/winnux-base:0.1-dev
scripts/run_qemu_desktop_try.py \
  --evidence-directory build/try-desktop/run-1 \
  --vnc 127.0.0.1:5901
```

Optional usermode networking:

```bash
scripts/run_qemu_desktop_try.py \
  --evidence-directory build/try-desktop/run-2 \
  --vnc 127.0.0.1:5901 \
  --network user
```

Trial account (Developer Preview only):

- username: `winnux`
- password: `winnux`
- autologin is enabled for convenience

Connect a VNC client to `127.0.0.1:5901`. Press Ctrl+C in the harness terminal to stop the VM and delete the temporary disk.

This is **not** an installer for a real computer disk. See `/usr/share/doc/winnux/DEVELOPER-PREVIEW-TRY.txt` inside the image.

## QEMU isolated Plasma session smoke test

This separate path creates a reserved test user only in the gated writable VM
deployment, starts a Plasma session, and checks logind plus the core session
processes:

```bash
mkdir -p build/phase6-evidence
python3 scripts/run_qemu_plasma_session_smoke.py \
  --image localhost/winnux-base:0.1-dev \
  --evidence-directory build/phase6-evidence/manual-session
```

The harness retains the same local-image allowlist, temporary-disk boundary,
KVM requirement, disabled network, and fail-closed marker ordering. The
`winnux-smoke` account and automatic-login configuration are not present in the
normal image; gated guest units create them only when
`winnux.plasma-session-smoke=1` is supplied.

Passing proves that logind observed a Wayland session for the isolated user and
that `plasmashell` and `kwin_wayland` were running. It does **not** verify pixels,
interaction, panel layout, graphics acceleration, or application behavior.

## Explicitly not verified by this definition alone

- a visible and interactive graphical login,
- Plasma Wayland renders the approved panel layout,
- OpenGL, Vulkan, or VA-API acceleration works,
- Winnux Welcome runs inside the image,
- Secure Boot,
- update or rollback,
- physical hardware support of any class other than `unknown`,
- installer or disk operations.

## Related ADRs

- [`docs/adr/0002-system-image-base.md`](../../docs/adr/0002-system-image-base.md) — Fedora bootc base (Proposed)
- [`docs/adr/0005-desktop-and-image-baseline.md`](../../docs/adr/0005-desktop-and-image-baseline.md) — desktop and graphics package baseline (Proposed)
