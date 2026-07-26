# Winnux Roadmap

The roadmap describes sequence, not promised dates. Every phase requires a documented exit gate.

## Phase 1 — governance and agent environment

- product definition for Windows users switching to Linux,
- agreed principles for safe migration, application compatibility, local accounts, privacy, updates, and rollback,
- repository boundaries and root instructions,
- five core profiles: lead, kernel, image, QA, and auditor,
- OAuth-based model access without committed credentials,
- branch protection and a PR template after the initial bootstrap,
- isolation and permissions plan.

**Exit gate:** the product vision and core Windows migration principles are documented and approved; profiles can be installed and validated locally; no secrets are present in repositories; protected branches and human approval are configured.

## Phase 2 — minimal bootable Developer Preview

- select and pin a stable/LTS kernel,
- reproducible kernel configuration,
- minimal bootc system image,
- automated QEMU boot and smoke test,
- KDE Plasma, Mesa, and firmware,
- Winnux Welcome 0.1 with language and region selection,
- English and fully reviewed Swedish for Winnux's own 0.1 user-facing surfaces,
- AMD/Intel variant,
- NVIDIA open variant,
- verified rollback.

**Exit gate:** an unsigned image builds reproducibly, boots in QEMU, displays the localized first-run flow, and can be rolled back without losing personal test files. It is published only as a Developer Preview in accordance with [`docs/releases/VERSION-0.1-SCOPE.md`](docs/releases/VERSION-0.1-SCOPE.md).

## Phase 3 — product experience

- Winnux Welcome, Hardware, Control, Migrate, Repair, Gaming, and Store,
- compatibility databases,
- live hardware testing before installation,
- accessibility and complete localization,
- physical test lab.

**Exit gate:** a Windows user can try, install, use, update, and restore the system without terminal knowledge and without putting files at risk in documented test scenarios.

## Stable readiness

Stable additionally requires a signed supply chain, SBOM/provenance, an incident process, broad physical-hardware evidence, and human release approval. A working QEMU image does not constitute stable readiness.
