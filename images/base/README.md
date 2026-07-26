# Winnux minimal bootc image foundation

This is a tracer bullet for the Winnux 0.1 system image. It is not a complete Linux distribution and has not yet been verified as bootable.

## Scope

The current vertical:

- is based on a digest-pinned Fedora 44 bootc image,
- adds machine-readable Winnux Developer Preview metadata,
- leaves the Fedora `os-release` unchanged,
- runs `bootc container lint`,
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

## Explicitly not verified

- no QEMU/KVM boot,
- no UEFI verification,
- no KDE Plasma or graphical login,
- no Winnux Welcome application inside the image,
- no update or rollback,
- no physical hardware,
- no installer or disk operations.

The proposed architecture decision is documented in [`docs/adr/0002-system-image-base.md`](../../docs/adr/0002-system-image-base.md).