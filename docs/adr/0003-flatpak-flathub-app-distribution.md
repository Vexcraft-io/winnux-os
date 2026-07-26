# ADR 0003: Flatpak and Flathub as the primary desktop application distribution model

- **Status:** Proposed
- **Date:** 2026-07-26
- **Decision area:** Desktop application installation, update, and curation for Winnux

## Context

Winnux targets Windows users moving to Linux. A core product requirement
([PRODUCT-BLUEPRINT.md §Intended user journey — Daily use], [VERSION-0.1-SCOPE.md §5])
is that users must be able to install applications without terminal knowledge.

Winnux 0.1 uses a Fedora bootc atomic system image (see [ADR 0002]). On an
atomic/image-based system, the traditional `dnf install` workflow is not the
natural model for persistent desktop applications: layering RPMs onto the
running image weakens the atomic-update and rollback guarantees that the
platform is built around. A complementary application layer is needed that:

- installs, updates, and removes graphical applications without terminal use,
- does not compromise the atomic system image or rollback,
- is sandboxed for safety,
- provides the applications Windows users expect (Steam, Spotify, Discord,
  Chrome, VLC, OBS, etc.) through a vetted and widely used source,
- is integrable with KDE Plasma and a future Winnux Store (QML/Kirigami)
  through documented D-Bus interfaces.

## Decision

### 1. Flatpak is the primary distribution model for desktop GUI applications

All user-facing graphical applications that are not part of the base system
image are installed as Flatpaks. The base image ships the Flatpak runtime
infrastructure, the Flathub repository, and a Flatpak-compatible graphical
installer.

### 2. Flathub is the default application repository

Flathub is configured as the default and primary remote for desktop
applications. Additional remotes may be added only through an approved
decision with documented trust, licensing, and curation rationale.

### 3. System-layer RPMs are reserved for system-critical packages only

Packages that must be part of the atomic system image (kernel modules,
graphics drivers, firmware tools, Flatpak runtime dependencies, privileged
system services) are installed as RPM layers via the bootc image. They are
not user-installable applications and are not exposed as such in the GUI.

### 4. Plasma Discover with the Flatpak backend is the 0.1 graphical installer

For Winnux 0.1 Developer Preview, KDE Plasma Discover with the Flatpak
backend fulfils the "graphical application installation" exit-gate
requirement. Discover is already part of the KDE Plasma desktop, supports
Flatpak natively, and provides a graphical install/update/remove experience
without terminal use.

### 5. Winnux Store is a later product investment

A dedicated Winnux Store (QML/Kirigami) is a planned product component. It
will add Winnux-specific curation ("Winnux Essentials" categories),
compatibility status, and a guided experience on top of the Flatpak
infrastructure. Winnux Store is not part of 0.1; it is introduced when the
product surface and curation model are defined and tested.

### 6. Winnux Essentials curation layer

A curated catalog of recommended, vetted applications ("Winnux Essentials")
is maintained in the repository as documentation and input data for the
future Winnux Store. The catalog classifies applications by category
(gaming, music, communication, browsing, media, productivity) and records
compatibility status consistent with the PRODUCT-BLUEPRINT status model
(Linux version available / recommended alternative / works with documented
limitations / does not work yet / requires a separate Windows environment).

The catalog is design and curation input, not evidence that an application
works on Winnux. Application status may be claimed as working only when
supported by documented test results on a Winnux image.

## Alternatives

### Traditional RPM / dnf for desktop applications

Rejected as the primary model on an atomic bootc system: per-image RPM
layering is intended for system-critical packages, not the long tail of
desktop applications, and undermines the atomic-update/rollback contract
when used as the general application channel.

### AppImage as the primary model

AppImage is portable and simple but lacks a centralized, curated repository,
sandboxing by default, and an integrated update mechanism comparable to
Flatpak + Flathub. Rejected as the primary model. Individual AppImages may
still be used by users who download them manually, but Winnux does not
promote or curate them as the default path.

### Snap as the primary model

Snap is technically capable but its store is proprietary and
single-vendor-controlled, which conflicts with Winnux's open and
auditable principles. Rejected as the primary model.

### Building a custom Winnux package repository

Rejected for 0.1 and the foreseeable future: it would duplicate upstream
packaging work, add maintenance burden, and delay the product without
improving safety or understandability for the target user. A Winnux
curation layer on top of Flatpak/Flathub provides the Winnux-specific
experience without reinventing packaging.

## Consequences

### Positive

- Users install common Windows-familiar applications (Steam, Spotify,
  Discord, Chrome, VLC, OBS, etc.) through a graphical store with one click.
- Applications are sandboxed, reducing the risk that a misbehaving or
  malicious app compromises the system or user data.
- The atomic system image and rollback guarantees are preserved: Flatpak
  applications live in a separate layer and do not modify the bootc image.
- KDE Plasma Discover is already integrated with the desktop, minimising
  integration work for 0.1.
- A clear upgrade path to a dedicated Winnux Store exists without changing
  the underlying distribution model.

### Drawbacks and risks

- Flatpak applications can be larger than native RPMs due to bundled
  runtimes; this affects image/download size but not the system image.
- Sandboxing can cause permission or integration edge cases (file access,
  device access, theming). These must be tested per application before
  status is claimed as working.
- Flathub is an external repository. Winnux depends on its availability and
  policies. Mitigation: the catalog records the specific applications
  Winnux relies on, and a future decision may mirror or pin critical
  applications.
- Discover's UX is generic; the Winnux-specific guided experience requires
  the later Winnux Store investment.

## Security and data-protection impact

- Flatpak sandboxing improves isolation compared to unsandboxed native
  packages.
- Application installation does not touch the atomic system image or the
  bootloader, so it cannot break boot, update, or rollback.
- No automatic upload of personal data is introduced by this decision.
  Application-level data sharing remains governed by each application's own
  permissions and the user's choices.
- The Flathub remote is configured with standard HTTPS transport. Any
  additional remote requires an approved trust decision.

## Maintenance

- The Flatpak runtime and Flathub remote configuration are part of the base
  image build and are version-pinned with the image.
- The Winnux Essentials catalog is maintained as a living document; entries
  are updated when application status changes or test evidence is added.
- Moving from Plasma Discover to Winnux Store is a separate, later decision
  and does not change the Flatpak/Flathub foundation.

## Verification status

Before this ADR can move to Accepted, at least the following are required:

1. the base image includes Flatpak runtime infrastructure and the Flathub
   remote,
2. Plasma Discover can list, install, update, and remove a Flatpak
   application in QEMU without terminal use,
3. at least one application from the Winnux Essentials catalog (e.g. VLC or
   Firefox) installs and launches in QEMU,
4. a Flatpak application install does not interfere with atomic update or
   rollback in QEMU,
5. documented test logs and known limitations.

At the time this ADR was created, **no Flatpak integration, Discover
verification, or application install test had been run on a Winnux image**.
The catalog entries are curation input, not test evidence.

## References

- [ADR 0002 — Fedora bootc as the initial system image foundation](0002-system-image-base.md)
- [PRODUCT-BLUEPRINT.md — Planned product components (Winnux Store), Daily use]
- [VERSION-0.1-SCOPE.md — §5 Basic application environment]
- [docs/product/winnux-essentials-catalog.md — Winnux Essentials curation]