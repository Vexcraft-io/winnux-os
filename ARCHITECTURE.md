# Winnux Architecture

## Status

This document describes the target architecture for the first Developer Preview. A component is not approved for production until its ADR, build, and test evidence are complete.

## Layers

1. **Kernel** — pinned stable/LTS base, Winnux configuration, and the smallest possible patch queue in `winnux-kernel`.
2. **System image** — Fedora/bootc-based, reproducible, and atomically updatable image in this repository.
3. **Hardware variants** — AMD/Intel, NVIDIA open, a future legacy variant, and recovery; reuse of the common base must be maximized.
4. **Desktop** — KDE Plasma/Wayland and Winnux applications built with QML/Kirigami.
5. **System services** — small, testable Rust services with documented D-Bus interfaces and Polkit policies.
6. **Data** — version-controlled hardware and compatibility information with source, test date, and support level.
7. **Delivery** — CI builds unsigned candidates; a separate trusted release process produces signed artifacts.

## Updates and rollback

System updates must be atomic. A failed update must not corrupt the previous bootable deployment. Boot selection, health checks, and rollback must be tested in QEMU before physical testing.

## Security boundaries

Agent and CI environments do not have production, release, or Secure Boot keys. Untrusted code is built separately from the signing environment. The UI runs without privileges; privileged actions go through narrow D-Bus APIs and Polkit.

## Repository boundaries

- Kernel sources and patch queue: `winnux-kernel`.
- OS composition and images: `winnux-os`.
- Agent profiles and orchestration: `winnux-agent-fleet`.
- Desktop, installer, database, and infrastructure are split out only when stable interfaces exist; avoid premature repository splitting.

## Open decisions

The following require an ADR and a tracer-bullet test:

- exact Fedora/bootc base and release cadence (see Proposed [ADR 0002](docs/adr/0002-system-image-base.md)),
- selected stable/LTS kernel version (`winnux-kernel`),
- image tooling and reproducibility requirements after desktop packages,
- partitioning and recovery design,
- NVIDIA variant strategy,
- Secure Boot and signing pipeline,
- telemetry policy (the default is no telemetry),
- desktop product, default applications, and image graphics baseline (see Proposed [ADR 0005](docs/adr/0005-desktop-and-image-baseline.md) and [Phase 5 decision package](docs/product/PHASE-5-DESKTOP-DECISIONS.md)).
