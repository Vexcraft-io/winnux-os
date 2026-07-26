# Winnux Security Policy

## Supported versions

Winnux has no production-supported release.

| Version | Security support |
| --- | --- |
| `main` and active development branches | Best-effort development triage |
| 0.1 Developer Preview | Not released; not production-supported |
| Stable/production release | Does not exist |

Development artifacts may contain serious defects and must not be used on an
ordinary user's primary computer or against valuable storage.

## Report a vulnerability privately

Use
[GitHub private vulnerability reporting](https://github.com/Winnux-OS/winnux-os/security/advisories/new).

Do not disclose exploit details, credentials, personal data, signing material,
private keys, or an embargoed vulnerability in a public issue, pull request,
discussion, screenshot, or log.

If private vulnerability reporting is unavailable, email
`support@winnux.org` with only a brief request for a secure channel. Do not put
the vulnerability details in the initial email.

## Include in a report

- affected repository, component, revision, and configuration;
- impact and realistic attack conditions;
- minimal reproduction steps using disposable data;
- logs with credentials and personal data removed;
- whether the issue affects boot, storage, update, rollback, permissions, or
  secret handling;
- suggested remediation or regression test when available;
- any disclosure deadline or prior disclosure.

Never test a report against systems, accounts, hardware, or data you do not own
or have explicit authorization to test.

## Response and disclosure

Winnux is currently maintained by a solo founder and cannot promise a response
SLA or bug bounty. Reports are handled on a best-effort basis.

The project will:

1. restrict the report to people who need access;
2. acknowledge and classify it when capacity permits;
3. reproduce it in an isolated environment;
4. prepare a fix and regression test where practical;
5. coordinate disclosure with affected upstream projects;
6. publish an advisory only after users have a reasonable remediation path.

Do not interpret silence as permission for public disclosure. Reporters and the
project should agree on a responsible timeline that accounts for actual user
risk and upstream coordination.

## High-risk areas

The following require additional caution and explicit human approval:

- installer, partitioning, filesystem, and migration paths;
- bootloader, kernel, initramfs, Secure Boot, and signing;
- atomic update, rollback, and recovery;
- privileged services, D-Bus interfaces, and Polkit rules;
- secrets, release infrastructure, and supply-chain provenance;
- telemetry, privacy, identity, and network-storage credentials.

Agents never receive production or Secure Boot keys and never test destructive
storage behavior on a real disk.

## Public bug reports

Use a public bug issue only when the problem has no meaningful security or
data-protection impact. When uncertain, report privately.
