# Phase 3 image foundation — test evidence

- **Date:** 2026-07-25
- **Branch:** `feature/phase-3-image-foundation`
- **Base:** PR #2 commit `00346b5cbbad8e8a34b38f636a9e07f46de27cd6`
- **Scope:** minimal Fedora/bootc OCI image, not a complete operating-system image

## Verified results

### Base image

Registry inspection of:

`quay.io/fedora/fedora-bootc@sha256:19a98766eb2c6ecc30aafd2d8fe1e0ae3b05f6030dca9d9c063a10df26792820`

reported:

- architecture: `amd64`,
- amd64 manifest: `sha256:2162e41f1678b7ed289135354be661c3ef96712fcf6ff82a6e41682888dd6c7c`,
- OCI version: `44.20260725.0`,
- bootc: `1.16.4`,
- observed kernel package: `7.1.4-204.fc44.x86_64`,
- `containers.bootc=1`,
- `ostree.bootable=true`.

The standard OCI base-digest label uses the amd64 manifest. The Winnux label for the pinned build input uses the OCI index digest above.

The base image's `bootc container lint` reported 13 passed and 1 skipped check.

### Winnux OCI image

`scripts/build-base-image.sh` built `localhost/winnux-base:0.1-dev` rootless and verified:

- `amd64` architecture,
- Winnux release `0.1`,
- release class `developer-preview`,
- unchanged Fedora 44 `os-release`,
- exact base digests in the OCI labels,
- passing `bootc container lint`.

### Reproducibility

`scripts/check-image-reproducibility.sh` ran two independent `--no-cache` builds with a fixed source date epoch and rewritten layer timestamps. An independent inspection snapshot was saved immediately after each build so that later tag mutation could not overwrite the evidence.

Results:

- identical image ID: `281e6a3a2160c0c5a74526d1ca9fe37c05b2b304e033465b539aecf31a057f24`,
- identical RootFS layers,
- identical created metadata.

This evidence applies only to the minimal image without additional DNF packages.

### Regression tests

A clean builder run produced:

- 71/71 Welcome build steps,
- 14/14 CTest tests, including `winnux-image.definition`,
- C++ flags `-Wall -Wextra -Wpedantic -Werror`,
- a production build with `BUILD_TESTING=OFF`.

The image-definition suite contains thirteen contracts, including explicit `linux/amd64`, standardized OCI base provenance, fail-closed behavior for malformed metadata and optimized Python, rejection of identical reproducibility references before building, and an English-only check for the phase 3 technical documentation.

## QEMU attempts and blockers

The host had `/dev/kvm` but lacked QEMU and virtiofsd. Sudo was not available without a password dialog.

The official `bcvk` 0.18.0 archive was downloaded and its published SHA-256 was verified. QEMU 10.2.2, virtiofsd 1.14.0, and OVMF were temporarily extracted from Fedora 44 RPMs under `/tmp` without installation on the host. The tool binaries started successfully inside an unprivileged Bubblewrap namespace.

However, bcvk could not complete its Podman setup with the temporary namespace because Podman needed write access to `/run/user/1000/libpod`. The attempt stopped before VM startup. All temporary tools and test containers were removed.

This does **not** count as QEMU boot or UEFI verification.

## Not performed

- QEMU/KVM boot,
- UEFI/OVMF boot,
- graphical login,
- KDE Plasma/Wayland,
- Winnux Welcome inside the system image,
- network testing inside a VM,
- update and rollback,
- disk-image generation,
- physical hardware,
- installer or disk operations.

## Next verification requirements

An approved host or CI runner needs QEMU, KVM, virtiofsd, and OVMF. The next test must use an explicitly temporary virtual disk or bcvk's ephemeral mode, preserve the console and journal, and clearly distinguish direct kernel boot from UEFI boot.