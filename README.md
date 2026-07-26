# Winnux

<p align="center">
  <img src="assets/brand/transparent/logo/winnux-logo-primary-transparent.png" alt="Winnux" width="420">
</p>

**The easiest and safest path from Windows to Linux.**

Winnux is a Linux distribution for people who want to leave Windows without having to become Linux administrators. The project focuses on hardware compatibility, Windows migration, gaming, understandable system settings, and safe, reversible updates.

Website: [winnux.org](https://winnux.org)

## Project status

Winnux is in early development and is not yet recommended for production use.

Development images may contain serious defects. Test only in a virtual machine or on separate test hardware, and always back up important data.

The approved scope and explicit limitations for the first version are defined in [Winnux 0.1 Developer Preview Scope](docs/releases/VERSION-0.1-SCOPE.md).

## Product goals

Winnux should make it possible, without terminal knowledge, to:

- test hardware compatibility before installation,
- install alongside or instead of Windows,
- migrate documents and common user settings,
- select the correct graphics driver,
- install applications through a unified app store,
- run verified Windows applications through Winnux Bridge,
- manage Steam and Proton through Winnux Gaming,
- update the system atomically,
- restore the previous working system version,
- diagnose and repair common problems.

## Technical foundation

The planned platform includes:

- a pinned stable or LTS kernel from [`Vexcraft-io/winnux-kernel`](https://github.com/Vexcraft-io/winnux-kernel),
- Fedora- and bootc-based system images,
- KDE Plasma and Wayland,
- Flatpak for desktop applications,
- Mesa for AMD and Intel graphics,
- separate images for appropriate NVIDIA drivers,
- fwupd and LVFS for supported firmware,
- Rust-based privileged system services,
- QML and Kirigami for Winnux's own desktop applications.

The architecture is planned and must be verified through reproducible builds and QEMU testing before it is considered the approved production foundation.

## Winnux components

- **Winnux Control** — unified system settings.
- **Winnux Hardware** — drivers, firmware, and hardware status.
- **Winnux Migrate** — migration from Windows.
- **Winnux Bridge** — verified Windows applications.
- **Winnux Gaming** — Steam, Proton, and game compatibility.
- **Winnux Store** — planned curated application store; Flatpak, Flathub, and Plasma Discover are the proposed foundation in [ADR 0003](docs/adr/0003-flatpak-flathub-app-distribution.md), pending review.
- **Winnux Repair** — diagnostics and recovery.
- **[Winnux Welcome](apps/winnux-welcome/README.md)** — the first executable vertical slice for language and region selection during initial setup.

## Repository map

- [`winnux-kernel`](https://github.com/Vexcraft-io/winnux-kernel) — kernel upstream, configuration, and patch management.
- [`winnux-os`](https://github.com/Vexcraft-io/winnux-os) — system image, packages, policies, and updates.
- [`winnux-agent-fleet`](https://github.com/Vexcraft-io/winnux-agent-fleet) — Hermes profiles and agent orchestration.
- Future repositories for the desktop, installer, hardware data, compatibility data, infrastructure, and website will be created when the interfaces are defined.

## Development

Read before working:

1. [Winnux Product Blueprint](docs/product/PRODUCT-BLUEPRINT.md)
2. [Winnux 0.1 Developer Preview Scope](docs/releases/VERSION-0.1-SCOPE.md)
3. [AGENTS.md](AGENTS.md)
4. [ARCHITECTURE.md](ARCHITECTURE.md)
5. [CONTRIBUTING.md](CONTRIBUTING.md)
6. [SECURITY.md](SECURITY.md)
7. the relevant ADR under `docs/adr/`

The visual baseline is documented in [Winnux Brand Asset Inventory](docs/brand/ASSET-INVENTORY.md), and its use is governed by [Winnux Visual Asset Policy](assets/brand/ASSET-POLICY.md). The project owner has approved use within Winnux, but formal trademark/similarity review and technical verification remain outstanding before public release.

The minimal image tracer bullet has completed one documented headless UEFI/KVM boot. Graphical desktop, Secure Boot, update/rollback, physical hardware, and release readiness remain unverified; see the [Phase 4 QEMU evidence](docs/testing/phase-4-qemu-foundation.md). This is not the same as a public stable release.

## Hardware support

The support levels are **Certified**, **Supported**, **Limited**, **Experimental**, **Unsupported**, and **Unknown**. The existence of a Linux driver does not mean that the hardware is Winnux-certified. Certified status requires documented testing on physical hardware.

## AI-assisted development

AI agents are used for research, implementation, test generation, documentation, and review. AI-generated code is not automatically trusted code. Agents may not directly modify protected production branches, handle signing keys, publish stable images, or merge their own pull requests.

## Security

Do not publish security-critical vulnerabilities in a public issue. Follow [SECURITY.md](SECURITY.md).

## Licenses

Winnux intends to be a proprietary product built using separately licensed
open-source components. This repository does not currently grant a
repository-wide open-source license, and no final proprietary license or EULA
has been legally approved. Kernel-related material follows the Linux kernel's
licensing and upstream rules. Third-party components retain their own license
terms.

The proposed boundaries and fail-closed ISO distribution gates are documented
in [ADR 0006](docs/adr/0006-licensing-and-distribution-compliance.md) and the
[licensing boundaries](docs/legal/LICENSING-BOUNDARIES.md). No public release
may claim licensing completion without an exact component inventory,
corresponding-source verification, third-party notices, and human legal review.
