# ADR 0006: Proprietary Winnux components with open-source distribution compliance

- **Status:** Proposed
- **Date:** 2026-07-26
- **Decision area:** Copyright, licensing, third-party software, and artifact distribution

## Context

Winnux is intended to be a proprietary product. The repository does not
currently grant a repository-wide open-source license. At the same time, the
system image contains independently licensed software from Linux, Fedora, KDE,
Qt, GNU, and other projects. Those licenses continue to apply to their
respective components and cannot be replaced by a Winnux notice.

The 0.1 Developer Preview is expected to become an ISO or equivalent bootable
artifact. Distribution of that artifact creates obligations that do not arise
from private development alone, including preservation of license notices and,
for applicable copyleft components, delivery of complete corresponding source.

This ADR is a compliance design, not legal advice or a completed license grant.
It must not move to Accepted until the copyright holder is identified exactly
and qualified legal review has approved the distribution model.

## Decision-state labels

- **Verified fact:** no root `LICENSE` or `COPYING` file grants a
  repository-wide license at the time of this proposal.
- **Verified fact:** Winnux Welcome dynamically links Qt 6 and KDE Frameworks
  libraries selected by CMake.
- **Verified fact:** the bootc image installs Fedora packages whose individual
  license metadata is not yet retained as a Winnux release artifact.
- **Conclusion:** Winnux-owned components may follow a proprietary licensing
  model only when ownership and all dependency boundaries have been verified.
- **Conclusion:** the complete image cannot be described as containing no
  open-source software.
- **Assumption requiring legal review:** the selected Qt and KDE modules permit
  the intended closed-source Winnux application model when dynamically linked
  and when all LGPL and other applicable obligations are fulfilled.

## Proposed decision

### 1. Winnux-owned components are proprietary by default

Code, documentation, configuration, visual assets, catalogs, and product
interfaces created exclusively for Winnux receive no public reuse license
unless a later component-specific decision grants one.

This default does not establish who owns the copyright. A final copyright
notice, proprietary license, EULA, contributor agreement, or commercial term
requires the exact legal name of the rights holder and legal approval.

Public visibility on GitHub is not presented as an open-source license.
Repository access remains subject to GitHub's platform terms and copyright law.

### 2. Third-party components keep their original licenses

Linux, Fedora, KDE, Qt, GNU, fonts, firmware, codecs, Flatpak applications, and
every other third-party component retain their own copyright and license terms.
Winnux must not remove, replace, hide, or contradict those terms.

An ISO, OCI image, update payload, package, or application bundle is treated as
an aggregate of separately licensed components unless legal review determines
that a stronger reciprocal license applies to a particular combined work.

### 3. Copyleft source obligations are release blockers

For every distributed GPL, LGPL, or otherwise source-requiring component,
Winnux must retain the exact corresponding source, applied patches, build and
installation scripts, license text, notices, and provenance required for the
distributed binary.

An upstream homepage or a link to a moving branch is not sufficient evidence
that the exact source remains available. The release record must identify the
source revision or source package corresponding to the shipped binary and the
Winnux-controlled delivery method.

Kernel modifications remain governed by the Linux kernel's applicable license
and are maintained in `winnux-kernel`. A proprietary Winnux product claim does
not make downstream kernel patches proprietary.

### 4. Winnux applications use an explicit dependency boundary

Each Winnux application must have a dependency-license review before release.
For Winnux Welcome, the review must at least cover every linked Qt and KDE
Frameworks target, QML import, bundled resource, translation, font, and image.

The proposed proprietary application model requires dynamic linking to
compatible libraries. GPL-only modules are not added to a proprietary
application without either a compatible licensing change for that application
or a separately purchased commercial license that covers the use.

Users must receive all notices, replacement/relinking rights, library source,
and installation information required by the exact LGPL versions in use.

### 5. Brand rights remain separate

The Winnux name, logos, icons, and visual identity follow the separate asset
policy. Source-code licensing does not grant trademark rights, and trademark
ownership does not change third-party software licenses.

### 6. External contributions remain gated

Winnux does not accept third-party code under unspecified terms. Before the
first external contribution is merged, the project must adopt legally reviewed
inbound contribution terms that are compatible with the intended proprietary
outbound model.

No agent may invent a contributor license agreement, copyright assignment, or
developer certificate of origin on behalf of a person or legal entity.

### 7. Every release has a generated compliance bundle

The exact release candidate must produce and retain:

1. a machine-readable package and component inventory;
2. package NEVRA or equivalent immutable identity and source-package mapping;
3. declared license metadata and complete license texts;
4. copyright and third-party notices;
5. exact corresponding-source locations and checksums;
6. Winnux patches, build scripts, and installation information;
7. proprietary-component boundaries and approved notices;
8. unresolved or unknown license findings;
9. the inventory tool version and generation timestamp;
10. legal and human approval records.

Missing, unknown, contradictory, or unreviewed data fails the release gate.

## Alternatives

### Describe the complete system as proprietary

Rejected. Winnux cannot replace licenses already granted by third-party
copyright holders.

### Open-source every Winnux component

Rejected as the current product direction. It remains possible only through a
later explicit rights-holder decision.

### Rely exclusively on Fedora or upstream download links

Rejected. Upstream content may move or disappear, and the release must retain
evidence for the exact binaries Winnux distributes.

### Purchase commercial licenses for every dependency

Not selected. Some dependencies may offer commercial terms, while others do
not. Any purchase is a separate legal and financial decision.

## Security, privacy, and maintenance impact

- Source and notice publication must be scanned so it does not expose secrets,
  personal information, signing keys, or private vulnerability details.
- License inventory is regenerated for every changed image or application
  package; prior results cannot be copied forward without verification.
- Dependency changes require both technical tests and license-diff review.
- Proprietary status must never be used to conceal security limitations or
  block rights that an upstream license grants to recipients.

## Release gates

Before any public ISO or equivalent artifact is published:

1. identify the exact Winnux rights holder;
2. obtain qualified legal review of this model;
3. approve component-specific proprietary notices and any EULA;
4. generate the compliance bundle from the exact release candidate;
5. resolve every unknown or incompatible license finding;
6. verify corresponding-source delivery from an isolated recipient
   perspective;
7. verify notices and source instructions are accessible beside the artifact;
8. run secret scanning on the exact compliance bundle and release diff;
9. obtain explicit human release approval.

## Open decisions requiring human and legal review

- Exact legal name and jurisdiction of the Winnux rights holder.
- Whether Winnux Welcome uses open-source Qt under LGPL compliance or a
  commercial Qt license.
- Exact proprietary license and EULA terms for Winnux-owned components.
- Inbound contribution model and ownership of future contributions.
- Source-retention period and delivery infrastructure.
- Fedora, KDE, Qt, firmware, codec, font, and trademark redistribution review.
- Whether repository visibility remains public for proprietary Winnux source.

## Tests not performed

This proposal did not determine legal ownership, grant or change a license,
review every dependency license, generate a complete image inventory, validate
corresponding source, purchase a commercial license, or approve ISO
distribution.

## References

- [GNU GPL FAQ](https://www.gnu.org/licenses/gpl-faq.en.html)
- [GNU GPL version 3](https://www.gnu.org/licenses/gpl-3.0.html)
- [Qt GPL and LGPL obligations](https://www.qt.io/development/open-source-lgpl-obligations)
- [Qt open-source licensing FAQ](https://www.qt.io/faq/qt-open-source-licensing)
- [Fedora licensing](https://docs.fedoraproject.org/en-US/legal/)
- [Winnux asset policy](../../assets/brand/ASSET-POLICY.md)
