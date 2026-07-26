# ADR 0002: Fedora bootc as the initial system image foundation

- **Status:** Proposed
- **Date:** 2026-07-25
- **Decision area:** System image for Winnux 0.1 Developer Preview

## Context

Winnux 0.1 must prove a reproducible, atomically updatable, and bootable system foundation for x86-64 with UEFI in QEMU/KVM. The roadmap identifies Fedora/bootc as the planned direction, but the architecture requires a tracer-bullet test before it can be accepted as the production foundation.

The first image vertical must not contain an installer, partition disks, write to Windows volumes, or be described as bootable before an actual QEMU boot has been verified.

## Proposed decision

Use Fedora 44 bootc for the first isolated image vertical, pinned to:

`quay.io/fedora/fedora-bootc@sha256:19a98766eb2c6ecc30aafd2d8fe1e0ae3b05f6030dca9d9c063a10df26792820`

The pinned digest is an OCI index. Registry inspection on 2026-07-25 selected the amd64 manifest `sha256:2162e41f1678b7ed289135354be661c3ef96712fcf6ff82a6e41682888dd6c7c` and reported Fedora image version `44.20260725.0`, bootc `1.16.4`, and kernel package `7.1.4-204.fc44.x86_64`. These observations are inventory, not a separate decision about the final Winnux kernel baseline.

The initial Winnux identity is stored in `/usr/lib/winnux-release` and OCI labels. Fedora `/usr/lib/os-release` remains unchanged during the tracer-bullet phase to avoid disrupting DNF release identification or incorrectly implying that a complete distribution already exists.

The standard `org.opencontainers.image.base.digest` label records the selected amd64 manifest that shares the base layers. The separate `org.winnux.base.digest` label records the OCI index digest used as the pinned build input.

The image build must:

- use a digest, never a floating tag,
- select `linux/amd64` explicitly during the build,
- avoid general `dnf update` or `dnf upgrade` operations,
- run `bootc container lint`,
- support verification as a regular OCI container,
- be clearly marked as a Developer Preview,
- contain no installer or disk-operation logic.

## Alternatives

### Fedora Atomic Desktop as the direct base

This would provide more ready-made KDE functionality but would increase the scope of initial debugging and reproducibility analysis. Rejected for the minimal tracer bullet.

### Custom image built from scratch

This would provide maximum control but would immediately require the project to own the kernel, bootloader, initramfs, and package-composition chain. Rejected until the bootc workflow has been verified.

### Traditional ISO- or package-based image

This approach is well understood but does not match the selected atomic update and rollback model. Rejected as the primary 0.1 foundation.

## Consequences

### Positive

- OCI tools can be used for building and transport.
- The base can be pinned by digest.
- bootc provides a path toward atomic updates and rollback.
- The minimal vertical can be built rootless without real disk operations.

### Drawbacks and risks

- A digest-pinned base alone does not provide full reproducibility once later DNF packages are added from mutable repositories.
- Fedora 44 has a limited support period and requires a later release-cadence decision.
- Container lint does not prove UEFI boot, graphical login, update, or rollback.
- Any future `os-release` change must be tested against DNF, bootc, and support tooling.

## Security and data-protection impact

The image build itself only creates an OCI image. The Phase 4 harness may run `bootc install to-disk` only through bcvk against a harness-created temporary qcow2. It rejects symlinks, special files, paths outside its runtime directory, and any silent fallback from KVM. No physical host block device may be passed to bcvk or QEMU.

## Maintenance

The base digest, observed Fedora image version, and verification results must be updated together. Changing the base requires new lint, metadata analysis, and QEMU verification. The Winnux kernel baseline is decided separately and must not be inferred solely from the kernel that happens to be present in this Fedora build.

## Verification status

Before this ADR can move to Accepted, at least the following are required:

1. a rootless OCI build from the pinned base,
2. an approved static image policy,
3. `bootc container lint`,
4. verified Winnux release metadata,
5. automated x86-64 UEFI boot in QEMU/KVM,
6. documented boot logs and limitations.

At the time this ADR was created, OCI base lint had been verified, but no QEMU boot, graphical login, update, or rollback had been completed for the Winnux image.

Two rootless `--no-cache` builds for `linux/amd64` with a fixed epoch were verified on 2026-07-25. They produced the same image ID `281e6a3a2160c0c5a74526d1ca9fe37c05b2b304e033465b539aecf31a057f24`, identical RootFS layers, and identical created metadata. This evidence applies to the minimal vertical without additional DNF packages. Reproducibility must be measured again when packages or other artifacts are added.

On 2026-07-26, the current minimal image completed one automated headless x86-64 UEFI boot under QEMU/KVM. OVMF loaded GRUB, Linux reached `multi-user.target`, the kernel-argument-gated Winnux marker was observed on the serial console, and systemd completed an ACPI S5 shutdown. The first attempt was rejected because the marker was not observable; it was not reported as boot success. Full evidence and checksums are recorded in [`docs/testing/phase-4-qemu-foundation.md`](../testing/phase-4-qemu-foundation.md).

This result supplies evidence for items 5 and 6 above, but the ADR remains Proposed pending human architecture review. Graphical login, Secure Boot, update, rollback, and physical hardware remain unverified.