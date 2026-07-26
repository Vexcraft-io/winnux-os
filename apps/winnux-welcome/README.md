# Winnux Welcome

`winnux-welcome` is the first executable vertical slice for the Winnux 0.1 Developer Preview. It exercises Qt 6, QML, Kirigami, KI18n/gettext, and KConfig through a graphical language and region page.

## Implemented in this vertical slice

- English source language and a Swedish gettext catalog,
- immediate switching between English and Swedish without restarting,
- controlled English fallback for an invalid or missing locale,
- languages shown by their own names and without national flags,
- separate selections for language, country/region, and keyboard layout,
- local persistence under the user's XDG configuration directory,
- regional preview of dates and numbers,
- a transparent Winnux logo that selects a light or dark variant from the active Kirigami background,
- transparent Winnux application icons at the installed desktop sizes,
- a clear Developer Preview warning,
- RTL mirroring in the QML architecture,
- offscreen tests and an installable KDE desktop entry.

## Security boundary

The application is unprivileged. It saves only its own local selections in `winnux/winnux-welcome.conf`. It does not change the system's global locale or keyboard, partition disks, or perform migration, installation, telemetry, or cloud synchronization.

This is not evidence that a Winnux image, QEMU boot, installer, update, or rollback works. Those are verified in later deliverables according to the repository's release scope.

## Reproducible build and test

The builder uses the digest-pinned Fedora 44 base in `containers/welcome-builder/Containerfile`.

```bash
podman build \
  --tag localhost/winnux-welcome-builder:fedora44 \
  --file containers/welcome-builder/Containerfile \
  .

podman run --rm --userns=keep-id \
  --volume "$PWD:/workspace:Z" \
  localhost/winnux-welcome-builder:fedora44 \
  bash -lc 'cmake -S . -B build/welcome -G Ninja && cmake --build build/welcome && ctest --test-dir build/welcome --output-on-failure'
```

Startup test without user interaction:

```bash
podman run --rm --userns=keep-id \
  --env QT_QPA_PLATFORM=offscreen \
  --env XDG_CONFIG_HOME=/tmp/winnux-config \
  --env XDG_CACHE_HOME=/tmp/winnux-cache \
  --volume "$PWD:/workspace:Z" \
  localhost/winnux-welcome-builder:fedora44 \
  build/welcome/apps/winnux-welcome/winnux-welcome --smoke-test
```

## Installation test

CTest builds an isolated installation tree and verifies the binary, Swedish MO catalog, KDE desktop entry, and four approved transparent Winnux icons. Nothing is installed on the host system during the test.
