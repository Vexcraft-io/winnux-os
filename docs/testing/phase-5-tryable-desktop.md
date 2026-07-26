# Phase 5 tryable desktop image evidence

- **Date:** 2026-07-26
- **Branch:** `feature/phase-5-tryable-desktop`
- **Release class:** Developer Preview

## Result summary

| Check | Result |
| --- | --- |
| Image build with Welcome multi-stage install | verified |
| Trial user `winnux` present | verified |
| Plasma Login Manager autologin config present | verified |
| Classic bottom panel layout package present | verified |
| Graphical QEMU greeter markers | verified |
| Plasma session (`plasmashell` for `winnux`) | verified (serial marker) |
| Winnux Welcome installed | verified (serial marker) |
| Interactive VNC try harness | shipped (manual) |
| Real-disk install | **not performed / not approved** |
| OpenGL / Vulkan / physical hardware | **not verified** |

## Live automated evidence

```bash
scripts/build-base-image.sh localhost/winnux-base:0.1-dev
python3 scripts/run_qemu_graphical_smoke.py \
  --image localhost/winnux-base:0.1-dev \
  --evidence-directory build/phase5-evidence/tryable-desktop-smoke \
  --boot-timeout 480
```

Result:

```text
QEMU_GRAPHICAL_SMOKE_PASS image=localhost/winnux-base:0.1-dev scope=greeter+desktop-session
```

Ordered serial markers included:

1. `WINNUX_GRAPHICAL_SESSION_FILE_OK`
2. `WINNUX_GRAPHICAL_DISPLAY_MANAGER_OK`
3. `WINNUX_GRAPHICAL_GREETER_OK`
4. `WINNUX_DESKTOP_SESSION_OK`
5. `WINNUX_WELCOME_INSTALLED_OK`
6. controlled poweroff / ACPI S5

Image ID for the verified build: `3d2802a68d14b65f90c0a3161349b1cc7eeade83bb043a27a1755db130c42ed1`

## How to try interactively

```bash
scripts/build-base-image.sh localhost/winnux-base:0.1-dev
scripts/run_qemu_desktop_try.py \
  --evidence-directory build/try-desktop/run-1 \
  --vnc 127.0.0.1:5901
```

Optional network:

```bash
scripts/run_qemu_desktop_try.py \
  --evidence-directory build/try-desktop/run-2 \
  --vnc 127.0.0.1:5901 \
  --network user
```

Trial credentials (Developer Preview only):

- user: `winnux`
- password: `winnux`
- autologin enabled

Connect a VNC client to `127.0.0.1:5901`. Stop with Ctrl+C in the harness terminal.

## Explicit limitations

- Not an installer for a real personal computer disk
- Trial password is intentionally weak and only for isolated QEMU/test VMs
- Panel layout package is present; visual polish is still iterative
- Welcome is installed and autostarted; full first-run product content remains incomplete
- No Secure Boot, no hardware certification, no Windows dual-boot
