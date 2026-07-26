<p align="center">
  <img
    src="assets/brand/transparent/logo/winnux-logo-primary-transparent.png"
    alt="Winnux"
    width="440"
  >
</p>

<p align="center">
  <strong>A safer, clearer path from Windows to Linux.</strong>
</p>

<p align="center">
  <a href="https://winnux.org">Website</a> ·
  <a href="docs/product/PRODUCT-BLUEPRINT.md">Product blueprint</a> ·
  <a href="docs/releases/VERSION-0.1-SCOPE.md">0.1 scope</a> ·
  <a href="CONTRIBUTING.md">Contribute</a> ·
  <a href="SECURITY.md">Security</a>
</p>

---

Winnux is an operating-system project for people who want to move away from
Windows without first becoming Linux administrators. The product is designed
around data protection, understandable graphical workflows, atomic updates,
recovery, and evidence-backed compatibility.

## Development status

> [!WARNING]
> Winnux is an unsigned **Developer Preview under active development**. It is
> not suitable for an ordinary user's primary computer and must not be used to
> modify a real Windows, BitLocker, dual-boot, or personal-data disk.

The current primary target is **x86-64, UEFI, and QEMU/KVM**. Automated
headless boot, graphical-greeter, and isolated Plasma Wayland session-process
smoke paths have passed under documented conditions. A visually verified
desktop and panel, update/rollback, Secure Boot, broad physical hardware, ISO
installation, and production readiness remain unverified.

Read the evidence:

- [Minimal bootc image foundation](docs/testing/phase-3-image-foundation.md)
- [Headless UEFI/KVM boot](docs/testing/phase-4-qemu-foundation.md)
- [Graphical greeter smoke](docs/testing/phase-5-graphical-greeter-smoke.md)
- [Isolated Plasma Wayland session smoke](docs/testing/phase-6-plasma-session-smoke.md)

## What Winnux is trying to solve

Moving operating systems should not put personal files at risk or require
guessing which hardware, applications, and recovery paths will work. Winnux is
working toward a graphical experience that can:

- explain system status and limitations without hiding technical evidence;
- verify hardware before making positive support claims;
- provide a classic, approachable KDE Plasma desktop on Wayland;
- install applications through a reviewed graphical distribution path;
- update atomically while retaining a tested rollback route;
- guide migration and recovery with previews, warnings, and reversibility;
- support English and Swedish with testable localization behavior.

The complete product direction is documented in the
[product blueprint](docs/product/PRODUCT-BLUEPRINT.md). Only the items in the
[approved 0.1 scope](docs/releases/VERSION-0.1-SCOPE.md) are release gates for
the first Developer Preview.

## Technical direction

| Area | Direction | Current evidence |
| --- | --- | --- |
| System image | Fedora bootc with digest-pinned inputs | Minimal OCI build and UEFI/KVM boot verified |
| Desktop | KDE Plasma on Wayland | Isolated user, Wayland session type, `plasmashell`, and `kwin_wayland` processes verified in QEMU; visual desktop pending |
| Applications | Plasma Discover and proposed Flatpak/Flathub trust model | Architecture documented; real image integration pending |
| Updates | Atomic system deployments with retained previous deployment | Design and QEMU verification pending |
| Winnux applications | QML, Kirigami, KI18n, documented system interfaces | Winnux Welcome source and tests exist |
| Privileged services | Rust when practical, D-Bus interfaces, Polkit authorization | Product rule; implementation depends on later phases |
| Hardware claims | Exact evidence-backed support labels | QEMU evidence only; no physical certification |

Architecture decisions live under [`docs/adr/`](docs/adr/). A proposed ADR is
not an accepted decision, and a successful build is not runtime evidence.

## Repository map

- [`Winnux-OS/winnux-os`](https://github.com/Winnux-OS/winnux-os) — image,
  packages, desktop applications, policy, tests, evidence, and documentation.
- [`Winnux-OS/winnux-kernel`](https://github.com/Winnux-OS/winnux-kernel) —
  kernel baseline, configuration, and documented downstream patches.
- [`Winnux-OS/winnux-agent-fleet`](https://github.com/Winnux-OS/winnux-agent-fleet)
  — agent profiles and collaboration infrastructure.

## Start contributing

Winnux welcomes careful issue reports, reproducible QEMU results,
documentation improvements, localization feedback, accessibility reviews, and
design discussion.

1. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the
   [Code of Conduct](CODE_OF_CONDUCT.md).
2. Choose a scoped issue or propose one using the GitHub templates.
3. Keep data protection and recovery ahead of feature velocity.
4. Report only tests that were actually run.
5. Never test destructive storage behavior on a real disk.

> [!IMPORTANT]
> Winnux-owned source is following a proposed proprietary model. External code
> cannot be merged until legally reviewed inbound contribution terms exist.
> Issues, test evidence, review, documentation proposals, and design feedback
> are still valuable and welcome. See
> [ADR 0006](docs/adr/0006-licensing-and-distribution-compliance.md).

## Build and test

The repository uses a digest-pinned Fedora builder for reproducible application
tests:

```bash
podman build \
  --tag localhost/winnux-welcome-builder:fedora44 \
  --file containers/welcome-builder/Containerfile \
  .

podman run --rm --userns=keep-id \
  --volume "$PWD:/workspace:Z" \
  localhost/winnux-welcome-builder:fedora44 \
  bash -lc \
    'cmake -S . -B build/welcome -G Ninja &&
     cmake --build build/welcome &&
     ctest --test-dir build/welcome --output-on-failure'
```

These tests do not prove ISO installation, physical hardware, graphical
acceleration, update/rollback, or production readiness.

## Safety and security

- Report vulnerabilities through
  [GitHub private vulnerability reporting](https://github.com/Winnux-OS/winnux-os/security/advisories/new).
- Do not put exploit details, credentials, private data, or signing material in
  public issues or logs.
- Follow [SECURITY.md](SECURITY.md) for scope and handling expectations.
- Use [SUPPORT.md](SUPPORT.md) for non-security help.

## Governance, licensing, and AI

Winnux uses human-reviewed ADRs and evidence gates for consequential decisions.
AI agents assist with research, implementation, tests, and review, but they do
not own release, signing, licensing, privacy, telemetry, disk, or security
decisions.

Winnux intends to be a proprietary product built using separately licensed
open-source components. No repository-wide open-source license or final Winnux
EULA has been approved. Every third-party component retains its own license.
See the [licensing boundaries](docs/legal/LICENSING-BOUNDARIES.md).

## Community

- [Contributing guide](CONTRIBUTING.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Governance](GOVERNANCE.md)
- [Security policy](SECURITY.md)
- [Support](SUPPORT.md)
- [Architecture](ARCHITECTURE.md)
- [Project roadmap](ROADMAP.md)
