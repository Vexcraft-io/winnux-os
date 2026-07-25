# ADR-0001: Separate kernel, OS composition, and agent repositories

- **Status:** Accepted
- **Date:** 2026-07-25

## Context

The original `WinnuxOS` repository was a direct fork of `torvalds/linux`. Mixing distribution images, product applications, agent state, and kernel history in that fork would make upstream synchronization, review ownership, licensing, and release controls unnecessarily risky.

## Decision

Use three initial repositories:

- `winnux-kernel` for the Linux fork, kernel configuration, and a minimal downstream patch queue;
- `winnux-os` for system-image composition, packages, policies, tests, and product architecture;
- `winnux-agent-fleet` for shareable Hermes profile sources and orchestration.

Create additional component repositories only when interfaces and maintenance ownership justify the split.

## Alternatives

1. Keep everything in the Linux fork — rejected because it mixes imported upstream history with distribution concerns.
2. Create every planned repository immediately — rejected because premature splitting adds coordination overhead before interfaces exist.
3. Use one monorepo without a kernel fork — rejected because kernel upstream tracking has different history and review requirements.

## Consequences

- Kernel synchronization remains auditable.
- OS and agent work can use independent CI and permissions.
- Cross-repository changes require explicit version references and coordinated issues.
- Some planned repositories remain directories or designs until their boundaries are proven.

## Security and maintenance impact

Release credentials stay outside all three repositories. Upstream and stable kernel remotes are fetch-only in the standard local setup. Branch protection and independent review are configured per repository after bootstrap CI exists.
