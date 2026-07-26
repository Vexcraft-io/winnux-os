# ADR 0003: Flatpak and Flathub as the primary desktop application distribution model

- **Status:** Proposed
- **Date:** 2026-07-26
- **Decision area:** Desktop application installation, update, and curation for Winnux

## Context

Winnux targets Windows users moving to Linux. A core requirement in the
[product blueprint](../product/PRODUCT-BLUEPRINT.md) and
[Winnux 0.1 scope](../releases/VERSION-0.1-SCOPE.md) is that users must be able
to install applications without terminal knowledge.

Winnux 0.1 proposes a Fedora bootc atomic system image (see
[ADR 0002](0002-system-image-base.md)). On an atomic/image-based system, the
traditional `dnf install` workflow is not the natural model for persistent
desktop applications: layering RPMs onto the running image weakens the
atomic-update and rollback guarantees that the platform is built around. A
complementary application layer is needed that:

- installs, updates, and removes graphical applications without terminal use,
- does not compromise the atomic system image or rollback,
- is sandboxed for safety,
- provides the applications Windows users expect (Steam, Spotify, Discord,
  Chrome, VLC, OBS, etc.) through a vetted and widely used source,
- is integrable with KDE Plasma and a future Winnux Store (QML/Kirigami)
  through documented D-Bus interfaces.

## Decision-state labels

This ADR is proposed, so the normative statements below describe the behavior
that would be required **if a human accepts the decision**. They are not
implementation or test evidence.

- **Verified fact:** Flatpak supports separate system and per-user
  installations, signed remotes, sandbox permissions, portals, and
  commit-addressed application revisions.
- **Conclusion:** keeping desktop applications outside the bootc deployment
  avoids modifying that deployment, but creates a second update and recovery
  domain that must be explained and tested separately.
- **Assumption requiring verification:** Plasma Discover in the selected
  Fedora 44 package set can enforce the installation scope, remote policy,
  permission presentation, and update behavior specified below.

## Decision

### 1. Flatpak is the primary distribution model for desktop GUI applications

All user-facing graphical applications that are not part of the base system
image are installed as Flatpaks. The base image ships the Flatpak
infrastructure, a preconfigured Flathub remote, the required portals, and a
Flatpak-compatible graphical installer.

Applications required for the desktop to boot, recover, connect to a network,
or provide the graphical installer itself remain image-owned RPMs. The exact
boundary is recorded in the image package manifest; this ADR does not authorize
users to layer arbitrary RPMs.

### 2. Flathub is the default application repository

The stable Flathub repository is the only Winnux-preconfigured and
Winnux-supported Flatpak remote for 0.1. Its remote descriptor, repository URL,
imported signing material, and effective GPG-verification settings are captured
as build inputs and checked in the image contract. The Flathub beta repository
is not preconfigured.

An application appearing on Flathub does not make it Winnux-approved or prove
that its publisher is the upstream developer. Winnux Essentials prefers
Flathub-verified applications. A community-maintained or unverified
application requires an explicit catalog rationale and test evidence before
Winnux recommends it.

Users retain Flatpak's advanced ability to configure another remote, but such a
remote is outside Winnux's trust and support boundary. The 0.1 graphical
experience must not silently add a remote from a downloaded `.flatpakref`.
Whether Discover can present an adequate warning or must have that path
disabled is an open implementation gate below.

### 3. Installation scope is per user by default

Interactive application installation, update, and removal use the calling
user's Flatpak installation by default. This avoids one desktop user changing
the application set for every user and keeps application ownership
understandable. The system image may preconfigure the approved remote, but it
does not preinstall catalog applications unless a separate default-application
decision adds them to the image.

The implementation must prove that Discover consistently uses this scope and
does not fall back to a privileged system-wide installation. Administrative
system-wide Flatpak use is outside the supported 0.1 graphical workflow.

### 4. System-layer RPMs are reserved for system-critical packages only

Packages that must be part of the atomic system image (kernel modules,
graphics drivers, firmware tools, Flatpak runtime dependencies, privileged
system services) are installed as RPM layers via the bootc image. They are
not user-installable applications and are not exposed as such in the GUI.

### 5. Plasma Discover with the Flatpak backend is the 0.1 graphical installer

For Winnux 0.1 Developer Preview, KDE Plasma Discover with the Flatpak
backend fulfils the "graphical application installation" exit-gate
requirement. Discover is already part of the KDE Plasma desktop, supports
Flatpak natively, and provides a graphical install/update/remove experience
without terminal use.

Discover must show the application source and available permission information
before installation. Winnux must provide a graphical way to inspect and reset
effective permissions after installation. If the selected Discover and Plasma
versions cannot satisfy both requirements, the package manifest needs a
separately reviewed permission-management component; the current catalog entry
for Flatseal is not approval to ship it.

### 6. Updates are explicit and independent from system deployments

For 0.1, application and runtime updates are user-initiated through the
graphical application installer. Unattended Flatpak updates are disabled until
their notification, metered-network, failure, and rollback behavior has been
separately accepted and tested.

Every application test records the remote, application ID, branch,
architecture, Flatpak commit, runtime commit, publisher-verification state, and
declared permissions. A moving Flathub branch is not a reproducible input by
itself. Release verification therefore tests the recorded commits and reports
when the remote no longer retains one.

Updating or rolling back a bootc deployment does not update or roll back
per-user Flatpaks or their data. The UI and recovery documentation must never
imply that system rollback reverses an application update.

### 7. Offline behavior fails clearly and preserves installed applications

The desktop, Welcome, and image-owned recovery path remain usable without a
Flatpak remote. Discover must report an unavailable repository as an
application-source problem rather than a system-update or boot failure.
Already installed applications must be launch-tested offline when their own
functionality permits it.

Winnux 0.1 does not promise offline installation of applications or runtimes
that have not already been downloaded. First run does not automatically
download catalog applications.

### 8. Winnux Store is a later product investment

A dedicated Winnux Store (QML/Kirigami) is a planned product component. It
will add Winnux-specific curation ("Winnux Essentials" categories),
compatibility status, and a guided experience on top of the Flatpak
infrastructure. Winnux Store is not part of 0.1; it is introduced when the
product surface and curation model are defined and tested.

### 9. Winnux Essentials curation layer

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

- Users have a graphical path to install catalog applications without
  modifying the bootc deployment.
- Flatpak provides an isolation boundary and portals that can reduce access
  compared with an unsandboxed package when the application's static and
  dynamic permissions remain suitably narrow.
- A failed Flatpak transaction is separate from the bootc deployment.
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
- Broad permissions such as host filesystem, device, session-bus, or X11
  access can substantially weaken sandbox isolation. "Flatpak" alone is not
  a security approval.
- Flathub is an external repository. Winnux depends on its availability and
  mutable branches, retention, signing infrastructure, moderation, and
  policies. The recorded commits provide provenance evidence but do not
  guarantee that an old commit remains downloadable.
- Flatpak applications, runtimes, permission overrides, and application data
  persist independently across a bootc rollback. This can leave a previously
  booted system deployment paired with a newer application state.
- Discover's UX is generic; the Winnux-specific guided experience requires
  the later Winnux Store investment.

## Security and data-protection impact

- Repository transport alone is not the trust decision. The implementation
  must fail closed if the approved remote or its content cannot be verified
  with the configured signing material.
- Static permissions, dynamic portal grants, and local overrides are all part
  of the effective permission set. Tests inspect all three and treat broad
  access as an application-specific risk.
- Flatpak installation does not modify the bootc deployment or bootloader.
  It can still consume disk space, alter user-visible file associations, or
  fail because of runtime, portal, graphics, or permission incompatibility.
- No automatic upload of personal data is introduced by this decision.
  Application-level data sharing remains governed by each application's own
  behavior, network access, permissions, privacy policy, and the user's
  choices. Sandboxing does not imply that network access is private.
- A user-added remote or local permission override is not inherited into the
  Winnux trust boundary merely because Flatpak accepts it.

## Recovery and rollback

The supported recovery order is:

1. record the failing application's ID, branch, architecture, installed
   commit, runtime, remote, effective permissions, and relevant logs;
2. reset unintended dynamic permissions or local overrides without deleting
   user data;
3. if the failure began after an application update and the previous commit is
   still available locally or from the approved remote, offer a documented
   commit-specific downgrade;
4. keep the application at the known-good commit only as a temporary recovery
   measure and disclose the security cost of delaying updates;
5. remove and reinstall the application only after warning that application
   data and permission state are separate and must not be deleted implicitly.

Bootc rollback is not an application-recovery step. Flatpak does not provide a
project-wide promise that every old remote commit is retained forever, and
Winnux 0.1 does not claim transactional rollback of application data. Personal
application data requires a separate backup and migration policy.

## Maintenance

- The Flatpak runtime and Flathub remote configuration are part of the base
  image build and are version-pinned with the image.
- The build records the remote descriptor and signing material; installed
  application provenance is recorded per tested Flatpak commit.
- The Winnux Essentials catalog is maintained as a living document; entries
  are updated when application status changes or test evidence is added.
- Moving from Plasma Discover to Winnux Store is a separate, later decision
  and does not change the Flatpak/Flathub foundation.

## Verification status

Before this ADR can move to Accepted, at least the following are required:

1. human review closes every open decision below;
2. contract tests define the exact Flatpak, portal, Discover, remote, scope,
   signing, and update configuration;
3. the base image includes that configuration without an unapproved remote;
4. Plasma Discover can list, install, update, and remove a per-user Flatpak in
   QEMU without terminal use or silent privilege escalation;
5. the graphical UI exposes source and permissions before installation and
   supports post-install permission review/reset;
6. remote-signature failure, offline metadata access, insufficient disk space,
   and interrupted update fail without corrupting the bootc deployment;
7. at least one separately approved default application installs, launches,
   updates, is restored to a recorded prior commit, and launches offline where
   its function permits;
8. bootc update and rollback tests prove and explain that the Flatpak commit and
   application data remain independent;
9. test logs, provenance records, recovery results, and known limitations are
   retained.

At the time this ADR was created, **no Flatpak integration, Discover
verification, or application install test had been run on a Winnux image**.
The catalog entries are curation input, not test evidence.

## Open decisions requiring human review

- Confirm that per-user application installation is the understandable 0.1
  default and that system-wide installation remains outside the normal GUI.
- Decide whether Discover can adequately warn before adding a remote from a
  `.flatpakref`, or whether that path must be disabled for 0.1.
- Select the graphical permission review/reset component after testing the
  Fedora 44 Discover and Plasma behavior.
- Decide whether Winnux Essentials may recommend an unverified Flathub
  publisher and, if so, approve the required exception criteria.
- Approve the exact default-application list separately; this ADR approves no
  individual catalog application.
- Define how long test provenance and known-good Flatpak commits must be
  retained when upstream Flathub retention is outside Winnux control.

## Tests not performed

This documentation change did not build an image, contact a Flatpak remote,
import signing material, install an application, inspect an application's
permissions, exercise Discover, simulate offline or signature failures, update
or downgrade a Flatpak, or run a bootc update/rollback test.

## References

- [ADR 0002 — Fedora bootc as the initial system image foundation](0002-system-image-base.md)
- [Product blueprint](../product/PRODUCT-BLUEPRINT.md)
- [Winnux 0.1 scope](../releases/VERSION-0.1-SCOPE.md)
- [Winnux Essentials curation](../product/winnux-essentials-catalog.md)
- [Flatpak basic concepts](https://docs.flatpak.org/en/latest/basic-concepts.html)
- [Flatpak command reference](https://docs.flatpak.org/en/latest/flatpak-command-reference.html)
- [Flatpak repositories](https://docs.flatpak.org/en/latest/repositories.html)
- [Flathub application verification](https://docs.flathub.org/docs/for-users/verification)
