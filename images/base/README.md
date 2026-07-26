# Winnux minimal bootc image foundation

This is a tracer bullet for the Winnux 0.1 system image. It is not a complete Linux distribution. The current minimal image has completed one documented headless UEFI/KVM boot; this does not verify a graphical Winnux product or physical hardware.

## Scope

The current vertical:

- is based on a digest-pinned Fedora 44 bootc image,
- adds machine-readable Winnux Developer Preview metadata,
- leaves the Fedora `os-release` unchanged,
- runs `bootc container lint`,
- contains a kernel-argument-gated QEMU smoke target that is not enabled for normal boot,
- installs no additional packages,
- contains no installer or disk-management logic.

## Build and verify

From the repository root:

```bash
scripts/build-base-image.sh
```

The script builds `localhost/winnux-base:0.1-dev` explicitly for `linux/amd64` with `--pull=never`, then runs static contract tests and runtime verification. The exact digest-pinned base image must therefore already exist in local Podman storage. Otherwise, the script stops with an explicit pull command.

For a clean two-build comparison:

```bash
scripts/check-image-reproducibility.sh
```

The build script uses a fixed epoch and rewrites layer timestamps. The check script rejects identical user-supplied references and saves an independent inspection snapshot immediately after each build. The snapshots must have identical image IDs, RootFS layers, and created metadata.

## QEMU/UEFI smoke test

After building the local image, run the fail-closed harness with a new evidence directory:

```bash
mkdir -p build/phase4-evidence
python3 scripts/run_qemu_uefi_smoke.py \
  --evidence-directory build/phase4-evidence/manual-run
```

The harness requires KVM, QEMU, qemu-img, bcvk, and OVMF. It creates only temporary writable VM files, disables networking, requires the exact Winnux serial marker, and removes the virtual disk after the run. It refuses to overwrite an existing evidence directory.

The first successful evidence run and its limitations are documented in [`docs/testing/phase-4-qemu-foundation.md`](../../docs/testing/phase-4-qemu-foundation.md).

## Explicitly not verified

- no KDE Plasma or graphical login,
- no Winnux Welcome application inside the image,
- no Secure Boot,
- no update or rollback,
- no physical hardware,
- no installer or disk operations.

The proposed architecture decision is documented in [`docs/adr/0002-system-image-base.md`](../../docs/adr/0002-system-image-base.md).