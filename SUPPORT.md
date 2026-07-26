# Winnux Support

## Current support level

Winnux is an early Developer Preview project, not a production operating
system. There is no paid support, service-level agreement, certified hardware,
or recovery guarantee.

Do not install development artifacts on an ordinary user's primary computer or
use them with valuable disks.

## Where to ask

- Use a GitHub bug report for reproducible non-security defects.
- Use a feature proposal for scoped product ideas.
- Use [private vulnerability reporting](SECURITY.md) for security or
  data-protection concerns.
- Use `support@winnux.org` for private conduct concerns or when GitHub's private
  security channel is unavailable.

Before opening an issue, search existing issues and read the
[0.1 scope](docs/releases/VERSION-0.1-SCOPE.md).

## Helpful diagnostic information

Provide:

- exact Winnux commit or artifact checksum;
- QEMU/KVM, OVMF, Podman, bootc, kernel, and host versions when relevant;
- expected and observed behavior;
- the smallest safe reproduction;
- sanitized logs and machine-readable test results;
- whether the test used QEMU or designated physical hardware;
- tests attempted and tests not performed.

Remove credentials, usernames, device serial numbers, IP addresses, personal
paths, and private file contents.

## What the project cannot support yet

- primary-computer installation;
- real-disk partitioning, Windows, BitLocker, or dual boot;
- Secure Boot or production signing;
- certified physical hardware;
- guaranteed Windows application or game compatibility;
- recovery of irreplaceable personal data;
- stable release or long-term maintenance claims.
