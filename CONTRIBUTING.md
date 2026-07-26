# Contributing to Winnux

Winnux is in the early bootstrap stage. Start with a scoped issue or an approved phase specification.

## Workflow

1. Read `README.md`, `AGENTS.md`, `ARCHITECTURE.md`, and the relevant ADRs.
2. Create a branch with an approved prefix.
3. Make a small, cohesive change with tests and documentation.
4. Run the repository's documented quality checks.
5. Open a pull request with risks, test evidence, a rollback plan, and AI disclosure.
6. Wait for independent human review of security- or delivery-critical changes
   when another qualified human reviewer is available. During the documented
   solo-founder bootstrap period, the sole human owner must explicitly review
   and authorize the exact pull request instead.

## Pull requests

A PR must not conceal tests that were not run. Hardware claims require the device, test environment, result, and date. AI-assisted work is reviewed under the same requirements as other work.

## Commit messages

Use `type(scope): short description`, for example `docs(architecture): define repository boundaries`.

## Developer Preview

Run images only in QEMU or on explicitly designated test hardware. Never use a development installer on a disk containing valuable data.
