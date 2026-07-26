# Contributing to Winnux

Thank you for helping make the transition from Windows to Linux safer and more
understandable.

Winnux is in an early Developer Preview phase. Data protection, accurate
evidence, and recovery matter more than feature count or speed.

## Ways to contribute now

The most useful contributions during bootstrap are:

- reproducible bug reports that contain no personal data;
- QEMU/KVM test results with exact tool versions and retained logs;
- accessibility, localization, and usability reviews;
- documentation corrections and clearer recovery guidance;
- package, hardware, and application research with primary sources;
- review of ADRs, threat models, and test contracts;
- focused design proposals that do not claim unverified functionality.

Winnux-owned source follows a proposed proprietary model. External code cannot
be merged until legally reviewed inbound contribution terms are adopted.
Opening an issue, sharing test evidence, or proposing a documentation change
does not transfer copyright or create an implied license.

## Before opening an issue

1. Search existing issues and pull requests.
2. Read the [0.1 scope](docs/releases/VERSION-0.1-SCOPE.md) and relevant ADRs.
3. Remove names, usernames, IP addresses, tokens, serial numbers, and personal
   file paths from logs.
4. Use only disposable QEMU disks or explicitly designated test hardware.
5. Use [private vulnerability reporting](SECURITY.md) for security findings.

## Repository workflow

1. Start from the repository root and read `AGENTS.md`.
2. Work on a branch using an approved prefix:
   `feature/`, `fix/`, `docs/`, `test/`, `security/`, or `release/`.
3. Keep one cohesive problem per branch and pull request.
4. Do not mix refactoring with behavioral changes without explaining why.
5. Add tests before implementation when introducing a security or safety
   contract.
6. Update relevant documentation alongside behavioral changes.
7. Run formatting, static analysis, tests, and the affected deliverable build.
8. Scan the exact staged diff for secrets.
9. Open a pull request using the repository template.

Do not force-push shared branches or bypass protected branches.

## Pull-request evidence

Every pull request must state:

- the problem and proposed solution;
- affected components and public interfaces;
- security, privacy, data-loss, and compatibility risks;
- tests performed with actual results;
- tests not performed and why;
- tested virtual or physical hardware;
- rollback plan;
- upstream or downstream status where relevant;
- AI assistance and how its output was verified;
- licensing impact.

A successful OCI build is not boot evidence. QEMU is not physical-hardware
evidence. Screenshots supplement but do not replace machine-readable tests.

## Critical changes

Kernel, installer, boot, storage, update, NVIDIA, and security changes require
QEMU or approved physical testing and explicit human approval.

During the solo-founder bootstrap period, the sole human owner may explicitly
authorize an exact pull request after reviewing its diff and evidence. Agents
cannot infer approval or merge on their own initiative. Independent human
review becomes mandatory when the organization has two or more active human
members.

## Commit messages

Use:

```text
type(scope): short description
```

Allowed types are `feat`, `fix`, `docs`, `test`, `refactor`, `build`, `ci`,
`security`, `revert`, and `release`.

Examples:

```text
test(boot): reject graphical smoke without KVM
docs(recovery): clarify failed-update rollback
fix(welcome): preserve selected keyboard layout
```

## Development environment

Run application builds and CTest in the digest-pinned builder documented in
[`apps/winnux-welcome/README.md`](apps/winnux-welcome/README.md). Image and QEMU
work has phase-specific commands under [`docs/testing/`](docs/testing/).

Record commands, tool versions, failures, and limitations. Never rewrite a
failed attempt as a successful result.

## Language and communication

Repository documentation, code comments, commits, and pull requests are in
English. Swedish belongs in intentional localization resources and their tests.

Be direct, respectful, and specific. Follow the
[Code of Conduct](CODE_OF_CONDUCT.md).
