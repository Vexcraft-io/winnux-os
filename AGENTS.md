# Winnux Project Instructions

## Purpose and scope

Winnux should make the transition from Windows to Linux safe and understandable without putting the user's files at risk. This repository contains the system image, packages, policies, services, tests, and documentation. Kernel work belongs in `winnux-kernel`; agent distributions belong in `winnux-agent-fleet`.

## Order of priority

1. Data protection and recovery.
2. Stability and security.
3. Hardware compatibility.
4. An understandable user experience without requiring the terminal.
5. Compatibility and new features.

Verified facts, conclusions, and assumptions must be clearly labeled. Do not claim that an image, driver, device, or application works without a documented test result.

## Repository and Git rules

- Work on a separate branch; never modify `main` directly after the repository's initial bootstrap.
- Allowed branch prefixes: `feature/`, `fix/`, `docs/`, `test/`, `security/`, `release/`.
- Use one branch per phase or cohesive delivery, not one branch per small feature.
- A pull request must solve one clearly scoped problem.
- Do not mix refactoring and behavioral changes without explicit justification.
- Do not force-push shared branches.
- Pull requests require independent human approval when the organization has
  two or more active human members. During the documented solo-founder
  bootstrap period, the sole human owner may explicitly authorize a merge
  after reviewing the diff and test evidence. An agent may execute that merge
  only after the owner's explicit instruction and may never infer approval.
- Changes critical to the kernel, installer, boot process, storage, update system, or security require human approval.

Commit messages use `type(scope): short description`, with the types `feat`, `fix`, `docs`, `test`, `refactor`, `build`, `ci`, `security`, or `revert`.

## Architecture rules

- The production kernel is based on a pinned, signed stable or LTS tag. Mainline is used only in a separate test channel.
- Use Rust for new privileged system services when practical.
- Use QML and Kirigami for Winnux KDE applications.
- Use documented D-Bus interfaces between the UI and system services.
- Use Polkit for privileged user actions.
- Validate all external input and fail closed for security decisions.
- Do not put complex or security-critical business logic in shell scripts when a testable implementation is reasonable.
- Shell scripts use strict error handling (`set -euo pipefail`) when tool compatibility permits.
- Every release must have a documented and tested rollback path.
- New public interfaces must be documented.

## Prohibited actions

Agents must never independently:

- partition or erase real disks,
- sign or publish a production release,
- use release or Secure Boot keys,
- change DNS, donation accounts, the privacy policy, or licenses,
- enable telemetry,
- rotate or print secrets,
- run unknown code with production secrets,
- merge their own pull requests on their own initiative. During the documented
  solo-founder bootstrap period, an agent may execute a merge only after the
  sole human owner explicitly authorizes that exact pull request.

Destructive disk and installer tests are run only on explicitly isolated virtual disks or in a designated physical test environment.

## Kernel and hardware rules

- Imported upstream history must never be rewritten.
- Every downstream patch is separate, documented, and linked to a Winnux issue.
- The patch specifies kernel versions, affected hardware, reproduction steps, and regression tests.
- Status is `pending`, `submitted-upstream`, `accepted-upstream`, or `downstream-only`.
- Remove the patch when the corresponding fix is present in the stable version in use.
- Experimental kernel options are not enabled in the stable image without an ADR and test evidence.

Hardware status is exactly one of: `certified`, `supported`, `limited`, `experimental`, `unsupported`, `unknown`. `certified` requires physical testing of the relevant functions.

Graphics testing includes at least boot, graphical login, OpenGL, Vulkan, video decoding, suspend/resume, multiple displays, update, rollback, and Secure Boot where supported.

## Tests and evidence

Before a pull request:

- run formatting and static analysis,
- run relevant unit and integration tests,
- build the affected image or package deliverable,
- add a regression test for bug fixes when practical,
- document tests that could not be run.

Changes to the kernel, boot, disk management, installer, NVIDIA modules, or update system additionally require QEMU/VM testing or a designated physical test environment. Simulated or assumed test results must never be reported as results from tests that were actually run.

## Security and secrets

- Do not read `.env`, private keys, or credential stores without an explicit need and approval.
- Never put API keys, tokens, passwords, certificates, or personal data in logs, issues, commits, or pull requests.
- Release and Secure Boot keys must be offline or hardware-protected and are not available to agent profiles.
- Run secret scanning on the exact staged diff before pushing.
- Report vulnerabilities according to `SECURITY.md`, and do not publish exploit details before coordinated disclosure.

## Documentation and ADRs

Significant architectural decisions are documented under `docs/adr/` with context, decision, alternatives, consequences, security/maintenance impact, and status. README, tests, and user documentation are updated together with behavioral changes.

## Repository language

Repository documentation, README files, ADRs, code comments, commit messages, and pull request text are written in English. Swedish is used only in intentional product-localization resources and the tests that verify those localized strings.

## Pull request template

Every PR describes: problem, solution, affected components, risks, tests performed/not performed, tested hardware, rollback plan, upstream status, and AI usage.

## Definition of Done

Work is complete only when the implementation or documentation is finished, relevant tests pass, security and data risks have been assessed, documentation is updated, staged content is free of secrets, and known limitations are documented.

## Hermes context

Hermes 0.19.x loads `AGENTS.md` from the current working directory. Therefore, start Winnux profiles from the repository root. If a profile is intentionally started in a subdirectory, that directory must have its own complete `AGENTS.md`; do not automatically assume inheritance from the root file.
