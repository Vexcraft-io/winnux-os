# Winnux Governance

## Roles

- **Project owner** establishes product goals, branding, and release decisions.
- **Maintainers** review and integrate work within their areas.
- **Security lead** handles private vulnerability reports and release gates.
- **Human release lead** approves, signs, and publishes releases.
- **AI agents** may plan, implement, test, and review within granted permissions but do not own any release decisions.

## Decisions

Significant, long-lived, or difficult-to-reverse technical decisions require an ADR. Security, privacy, licensing, telemetry, and disk-management decisions require explicit human approval.

## Separation of duties

The person who implements a critical change must not be its only reviewer when
another qualified human reviewer is available. The agent that creates a PR may
not merge it on its own initiative.

During the early bootstrap period, the organization may have only one human
owner. In that state, the sole human owner may review the diff and test
evidence and explicitly authorize the exact pull request for merge. An agent
may then execute that merge as an administrative action, but may not infer
approval from a general request or apply the exception to production release,
signing, real-disk, Secure Boot key, telemetry, license, privacy, or secret
operations. Independent human review becomes mandatory when the organization
has two or more active human members.

Release and signing environments are separated from ordinary development and
CI environments.

## Transparency

Known limitations, tests not run, and compatibility problems are documented. Release pressure never justifies concealing test failures or data risks.
