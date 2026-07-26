# Winnux Product Blueprint

## Status

This is Winnux's governing product definition during early development. It distinguishes between decided product principles, planned features, and open decisions. The document is not evidence that an image, device, driver, or application works.

## Target audience

Winnux is built primarily for Windows users moving to Linux who want to use their computer without first becoming Linux experts.

The target audience includes users who:

- recognize Windows workflows but not Linux terminology,
- need to protect existing files and often want to retain Windows during a transition,
- use common Windows applications, web services, and games,
- want a calmer, safer, and simpler system,
- expect graphical tools instead of terminal commands.

## Product promise

> Winnux will be the easiest and safest path from Windows to Linux.

The system should feel familiar without copying the Windows identity. Users should recognize basic patterns such as the Start menu, taskbar, desktop, file management, system tray, shortcuts, and graphical settings. At the same time, Winnux should reduce interruptions, mandatory accounts, advertising, technical jargon, and fear of updates.

## Decided core principles

### 1. Safe transition before fast installation

Winnux must not pressure an uncertain user to erase Windows or risk personal files.

The recommended path is:

1. check the computer's hardware,
2. inventory important applications, games, and files,
3. try Winnux without installation,
4. install alongside Windows during a transition period,
5. migrate data with verification,
6. replace Windows only when the user is explicitly ready.

A clean installation must be available as an advanced option. It must show exactly what will be erased, require clear confirmation, and have a documented backup and recovery path. Agents must never independently partition or erase real disks.

### 2. Linux applications first, understandable Windows compatibility

Winnux recommends a verified Linux version when one exists. Otherwise, the user must receive an understandable status:

- a Linux version is available,
- a recommended Linux alternative is available,
- the Windows version works in Winnux,
- works with documented limitations,
- does not work yet,
- requires a separate Windows environment.

Wine, Proton, prefixes, and compatibility engines are implementation terms and should not normally be required knowledge for the user. Compatibility status may be claimed only when supported by documented test results.

### 3. Local use without mandatory accounts

Winnux must work with a local account and without a mandatory internet connection during basic installation.

- A Winnux account is not required to use the computer.
- Cloud backup and synchronization are optional features.
- Users choose the service and which data are shared.
- Personal files are not uploaded without an explicit choice.
- Advertising and marketing profiles have no place in the operating system.
- Telemetry is disabled by default.

### 4. Atomic updates and understandable rollback

Winnux must update as a coherent, restorable system version.

- Updates can be downloaded in the background.
- The user decides when to restart.
- The previous working deployment is retained.
- Repeated boot problems must lead to an understandable recovery flow.
- System rollback should not normally erase personal files.
- Status and errors are explained in user-facing language, not package or transaction jargon.

### 5. Familiar desktop with a distinct Winnux identity

The Winnux default desktop must use a classic panel along the bottom. The Winnux menu and search are on the left, pinned and open applications appear in the panel, and system status such as network, sound, battery, notifications, and clock is on the right.

The layout must be understandable to users from both Windows 10 and Windows 11 without copying Microsoft's visual identity. A centered-panel layout may be offered as an optional later choice, but the first-run experience must not require a new user to understand or choose between desktop layouts.

Linux-specific features such as virtual desktops and advanced panel customization may be available without dominating the default experience.

### 6. Localization from the first user-facing text

Winnux's own interfaces must be designed for multiple languages from the outset. English is used as the technical source language, and Swedish is the first fully reviewed translation language. New languages must be addable through translation catalogs without changes to application logic.

Language, region, and keyboard are separate selections. Dates, times, numbers, units of measurement, and plural forms must follow locale data. The layout must architecturally support right-to-left languages and longer translated text. Languages are shown by their own names, not by national flags.

Machine translation does not count as a finished release translation without human review. Missing strings must fall back to English in a controlled manner and be detected by automated checks.

## Intended user journey

### Before installation

Winnux shows whether the computer's graphics, network, sound, Bluetooth, camera, storage, sleep mode, and other relevant functions have been verified. Unknown status is shown as unknown, never as working.

### Try Winnux

The user can boot from external media and try the desktop, network, display, sound, and core applications without changing internal storage.

### Plan the move

Winnux Migrate compiles an inventory of files, applications, and games. The result must be an action plan with compatibility status, alternatives, and risks.

### Install

The recommended installation flow preserves Windows and data when verified prerequisites are met. All storage operations must be previewed, reversible where possible, and tested on isolated virtual disks before physical use.

### First-run experience

Winnux Welcome must help the user with:

- network and updates,
- display, sound, and devices,
- files and browser data,
- applications and games,
- account and privacy choices,
- backup, recovery, and how to access Windows during the transition.

### Daily use

Users must be able to install applications, change common system settings, connect devices, update, and restore the system without terminal knowledge.

## Planned product components

- **Winnux Welcome** — the first-run experience and transition checklist.
- **Winnux Migrate** — inventory and verified data migration.
- **Winnux Hardware** — understandable hardware and driver status.
- **Winnux Store** — Linux applications and clear installation sources.
- **Winnux Bridge** — tested Windows compatibility without Wine jargon.
- **Winnux Gaming** — game library and verified compatibility status.
- **Winnux Control** — consolidated system settings in user-facing language.
- **Winnux Repair** — diagnostics, recovery, and rollback.

The names describe planned product areas. They are not evidence of completed implementation.

## Winnux must not become

- a Windows copy that creates trademark or technical confusion,
- a Linux distribution that requires terminal knowledge for normal use,
- an installer that prioritizes speed over user data,
- a collection of uncontrolled compatibility hacks,
- an advertising-based operating system or one that mandates accounts,
- a system that conceals unknown hardware or application status,
- a visual demo that lacks tested boot, update, and rollback.

## Success criteria for the first usable test version

These criteria describe a later product-oriented test version and are broader than the Winnux 0.1 Developer Preview. The binding 0.1 scope is in [`docs/releases/VERSION-0.1-SCOPE.md`](../releases/VERSION-0.1-SCOPE.md).

In documented test scenarios, a Windows user must be able to:

1. understand what Winnux is and what the test version cannot promise,
2. try the system without changing internal storage,
3. see verified or unknown hardware status,
4. understand what will happen to Windows and personal files,
5. install in an explicitly isolated test environment,
6. complete the first-run experience without using a terminal,
7. install a verified Linux application,
8. launch a documented compatible game or Windows application,
9. install a system update,
10. restore the previous working system version.

## Open product decisions

The following must be decided before Winnux can be described as product-defined:

- detailed visual desktop language, theme, and accessibility level within the decided classic panel layout,
- default applications and which file formats must be covered from day one,
- language priorities and human translation capacity after English and Swedish in 0.1,
- minimum and recommended hardware requirements,
- support level for AMD, Intel, NVIDIA, and ARM,
- backup model before partitioning and how backups are verified,
- which Windows data and application settings may be migrated,
- model for the compatibility database and test evidence,
- release channels and how long versions are maintained,
- support, funding, and any account model,
- formal name, trademark, and similarity checks, as well as the final reuse policy for the owner-approved visual assets.

## Decision rule

Technology choices, interfaces, and the roadmap must be traceable to this product definition. If a technology choice does not improve data protection, stability, compatibility, or understandability for a Windows user, it must be reconsidered.
