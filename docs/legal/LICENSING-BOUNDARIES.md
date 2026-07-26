# Winnux licensing boundaries

## Status

- **Classification:** compliance design
- **Approval:** not legally approved
- **Applies to:** development and release planning

## Product statement

The intended model is:

> Winnux is a proprietary operating-system product built using separately
> licensed open-source components.

Do not state that Winnux contains no open-source software. Do not state that a
proprietary Winnux notice applies to Linux, Fedora, KDE, Qt, GNU, or any other
third-party component.

## Component boundaries

| Boundary | Intended treatment | Current evidence | Release state |
| --- | --- | --- | --- |
| Winnux-owned application and service code | Proprietary, subject to confirmed ownership and dependency review | Repository history and dependency declarations | Blocked pending rights-holder and legal approval |
| Winnux documentation and configuration | Proprietary by default, with component-specific exceptions permitted later | Repository history | Blocked pending rights-holder notice |
| Winnux brand assets | Separately controlled visual identity | Asset inventory and asset policy | Blocked pending trademark/similarity review |
| Linux kernel and downstream kernel patches | Applicable Linux kernel license | Separate `winnux-kernel` repository required | Source compliance required |
| Fedora base and RPM packages | Per-package upstream license | RPM metadata and source packages not yet retained as one compliance bundle | Inventory required |
| KDE Plasma and KDE Frameworks | Per-component upstream license | Package/CMake dependencies | Dependency review required |
| Qt libraries and QML modules | Per-module LGPL/GPL/commercial terms | CMake dependencies | Legal and relinking review required |
| Flatpak applications and runtimes | Per-remote component license | Proposed ADR 0003 and future installed-ref evidence | Per-ref review required |
| Fonts, firmware, codecs, icons, translations | Per-component license and redistribution terms | Partial package and asset manifests | Complete inventory required |

## Rules

- Absence of a repository license is not presented as legal approval or a
  substitute for a proprietary license.
- Never add a copyright holder name that has not been confirmed by the human
  owner and legal review.
- Never copy a third-party license label onto a Winnux-owned component without
  verifying that the copyright holder granted it.
- Never distribute a release candidate with an unknown component, license,
  source mapping, or notice requirement.
- Never mark the ISO license review complete based only on package metadata.
  Metadata is inventory input; legal interpretation and source delivery still
  require review.

## Required release artifacts

The exact release candidate needs:

- `component-inventory.json`
- `package-license-inventory.json`
- `source-provenance.json`
- `THIRD-PARTY-NOTICES.txt`
- complete required license texts
- corresponding-source instructions and checksums
- Winnux proprietary notices approved for the named rights holder
- unresolved-findings report, which must be empty for release

These filenames describe the intended compliance bundle. Their existence alone
is not evidence that their contents are complete or legally sufficient.
