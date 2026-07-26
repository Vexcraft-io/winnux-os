# Winnux 0.1 Developer Preview Scope

## Status

- **Decision:** Approved product scope
- **Release class:** Developer Preview
- **Primary target:** x86-64 with UEFI in QEMU/KVM
- **Primary languages:** English and Swedish

This document specifies what Winnux 0.1 must include, what is explicitly outside the release, and what test evidence is required. An item is not complete merely because code or a screen exists; the relevant verification must also pass.

## Purpose

Winnux 0.1 must prove that the project's technical and user-oriented foundations work together:

- reproducible and bootable system image,
- graphical Winnux desktop,
- localized first-run experience,
- basic application environment,
- atomic update and rollback,
- automated QEMU test evidence.

The release is not intended to replace Windows on an ordinary user's primary computer.

## Release limitations

Winnux 0.1 is:

- an unsigned development release,
- intended for QEMU/KVM and explicitly designated test hardware,
- not stable or production-ready,
- not certified for any physical consumer computer,
- not approved for automatic handling of real disks or Windows partitions.

All interfaces must clearly display Developer Preview status and known limitations.

## Included in 0.1

### 1. Bootable system foundation

- a Fedora/bootc-based system image, contingent on separate acceptance of the relevant ADR,
- pinned base and component versions,
- x86-64 and UEFI as the first target,
- automated boot in QEMU/KVM,
- KDE Plasma on Wayland,
- graphical login and a running desktop,
- Winnux logo, system icon, and tested boot splash,
- retained build, boot, and smoke-test logs.

No image or component may be described as working before the corresponding test has been run and documented.

### 2. Winnux default desktop

- a panel along the bottom,
- Winnux menu and search on the left,
- pinned applications and open windows in the panel,
- network, sound, battery, notifications, and clock on the right,
- a distinct Winnux identity without copying Microsoft's visual design,
- advanced Linux features available without dominating the default experience.

### 3. Language and region during initial setup

- English as the technical source language,
- complete Swedish translation of Winnux's own 0.1 user interface,
- graphical language selection with no internet requirement,
- language switching and controlled fallback to English,
- separate, understandable selections for language, region, and keyboard,
- localized dates, times, numbers, and units of measurement,
- correct support for plural forms,
- architecture for right-to-left layout,
- an automated pseudo-locale that expands strings and exposes layout defects,
- automated checks for untranslatable hard-coded UI strings.

Languages must be shown by their own names and must not be represented by national flags. A language may be described as officially supported only when the current release's translation and layout have been reviewed.

### 4. Winnux Welcome 0.1

The first working version must include:

- Winnux identity,
- language and region selection,
- a clear presentation of Winnux,
- a visible Developer Preview warning,
- local privacy choices,
- documented help,
- clear information about features that have not yet been verified.

Buttons or status indicators for unimplemented features must not be presented as working.

### 5. Basic application environment

The completed 0.1 image must have a single clear default solution for:

- web browsing,
- file management,
- PDF reading,
- image viewing,
- video and audio,
- simple text editing,
- screenshots,
- archives and ZIP files,
- graphical application installation.

Desktop GUI applications are distributed as Flatpaks from the Flathub
repository, as decided in [ADR 0003](../adr/0003-flatpak-flathub-app-distribution.md).
The base image ships the Flatpak runtime infrastructure and the Flathub
remote. For 0.1, **KDE Plasma Discover with the Flatpak backend** fulfils
the "graphical application installation" requirement: it is already part of
the KDE Plasma desktop and provides a graphical install, update, and remove
experience without terminal use. A dedicated Winnux Store is a later product
investment and is not part of 0.1.

An office suite may be included when image, document-format, and update
tests show that it fits within 0.1 without weakening the exit gate. Exact
application choices are decided in a separate dependency and product
decision. A curated catalog of recommended applications ("Winnux
Essentials") is maintained in
[docs/product/winnux-essentials-catalog.md](../product/winnux-essentials-catalog.md)
as curation input for the future Winnux Store; catalog entries are not
evidence that an application works on Winnux.

### 6. Atomic update and rollback

- a test deployment can be updated atomically,
- the previous working deployment is retained,
- rollback can be initiated and verified in QEMU,
- personal test files survive update and rollback,
- a failed update produces understandable status information and a documented recovery flow.

## Not included in 0.1

- installation on an ordinary user's real disk,
- automatic partitioning,
- dual boot with a real Windows installation,
- migration of real personal files,
- writing to real Windows or BitLocker partitions,
- complete Winnux Switch Check,
- production claims for Adobe, Microsoft Office, AutoCAD, or other proprietary applications,
- general Windows application compatibility,
- complete game or anti-cheat database,
- NVIDIA certification,
- Secure Boot or production signing,
- stable release or recommendation for daily production use,
- broad physical hardware support,
- any claim of complete translation into languages other than the reviewed 0.1 languages,
- mandatory Winnux account, cloud upload, or telemetry.

Omitted features may be documented and designed, but must not be shown as complete in the image.

## Localization model

Winnux's own QML/Kirigami applications use KDE's established localization tools and translation catalogs. All user-facing text must pass through the translation system. Dates, times, numbers, and plurals must use locale data rather than manually formatted strings.

Existing translations from KDE, Qt, and Fedora are reused. Winnux must not create its own duplicates of upstream text without a documented need.

After 0.1, additional languages are prioritized according to available human translators, target audience, and test capacity. Machine translation may serve as working material but does not count as a reviewed release translation.

## Mandatory verification

Before the 0.1 exit, documented test runs must show that:

1. the image is built from pinned inputs,
2. the image boots with UEFI in QEMU/KVM,
3. the graphical login is displayed,
4. the KDE desktop starts with the approved default layout,
5. Winnux Welcome starts without requiring a terminal,
6. English and Swedish can be selected and restored,
7. fallback, plural forms, and lengthened test strings work,
8. basic QEMU networking works,
9. an atomic test update can be installed,
10. rollback restores the previous deployment,
11. personal test files survive update and rollback,
12. no credentials, private keys, or production signing data exist in sources or artifacts,
13. known limitations and tests not performed are documented.

Tests in QEMU are not evidence of support on physical hardware.

## Exit gate

Winnux 0.1 is complete only when:

- all mandatory verifications above have passed,
- the reproducibility requirement has been defined and measured,
- relevant ADRs have been accepted,
- security, data, and rollback risks have been documented,
- the Swedish and English 0.1 user interfaces have undergone human review,
- an independent auditor has reviewed the deliverable,
- a human has approved the release,
- the release is published and labeled only as Developer Preview.
