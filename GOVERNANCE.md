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

The person who implements a critical change must not be its only reviewer. The agent that creates a PR may not merge it itself. Release and signing environments are separated from ordinary development and CI environments.

## Transparency

Known limitations, tests not run, and compatibility problems are documented. Release pressure never justifies concealing test failures or data risks.
