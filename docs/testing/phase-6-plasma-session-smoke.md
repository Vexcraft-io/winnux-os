# Phase 6 isolated Plasma session QEMU smoke evidence

- **Date:** 2026-07-26
- **Branch:** `feature/phase-6-plasma-session-smoke`
- **Release class:** Developer Preview
- **Profile:** isolated Plasma session process smoke only

## Result summary

| Check | Result |
| --- | --- |
| OCI verification | verified |
| Temporary qcow2 disk build | verified |
| UEFI/KVM QEMU boot | verified |
| Ephemeral `winnux-smoke` user session | verified (logind and serial marker) |
| Wayland session type | verified (logind and serial marker) |
| `plasmashell` process | verified |
| `kwin_wayland` process | verified |
| Controlled ACPI S5 shutdown | verified |
| Existing graphical-greeter path | regression passed |
| Existing headless path | regression passed |
| Visible desktop or panel layout | **not verified** |
| OpenGL / Vulkan / VA-API | **not verified** |
| ISO installation | **not performed** |
| Secure Boot | **not verified** |
| Physical hardware | **not verified** |
| Network | disabled in harness (`-nic none`) |

## Verified facts

The test image booted under UEFI/KVM. A kernel-argument-gated preparation unit
created the reserved `winnux-smoke` account in the writable test deployment and
configured one-time automatic login. The runtime probe then observed that
account through logind with session type `wayland`, found both `plasmashell`
and `kwin_wayland`, emitted ordered serial markers, and requested a controlled
shutdown.

The same newly built image also passed the existing graphical-greeter and
headless UEFI/KVM regression harnesses.

## Conclusion

The image can start the expected core Plasma Wayland session processes for an
isolated test user in this QEMU/KVM environment. This is stronger evidence than
the greeter-only result, but it is not visual proof that the desktop is usable
or correctly branded.

## Assumptions

- logind reporting `Type=wayland` together with live `plasmashell` and
  `kwin_wayland` processes is an appropriate minimum machine-readable session
  smoke contract;
- process presence does not imply correct rendering, interaction, graphics
  acceleration, panel layout, or application behavior;
- the local OCI tag identifies the image built immediately before these tests.

## Safety and trust boundaries

1. The harness accepts only the local development image tags explicitly listed
   in its source.
2. Writable VM artifacts are confined to a newly created temporary directory.
3. KVM is required; there is no silent software-emulation fallback.
4. QEMU networking is disabled.
5. No host block device is passed to bcvk or QEMU.
6. Evidence directories are never overwritten.
7. The test account and automatic-login configuration are absent from the
   immutable image and are created only when
   `winnux.plasma-session-smoke=1` is present.
8. Success requires all markers in order, QEMU exit status zero, systemd
   poweroff, and ACPI S5.

This path does not partition, mount, or modify a real host disk.

## Commands executed

```bash
scripts/build-base-image.sh localhost/winnux-base:0.1-dev

python3 scripts/run_qemu_plasma_session_smoke.py \
  --image localhost/winnux-base:0.1-dev \
  --evidence-directory build/phase6-evidence/first-plasma-session \
  --disk-timeout 1200 \
  --boot-timeout 420

python3 scripts/run_qemu_graphical_smoke.py \
  --image localhost/winnux-base:0.1-dev \
  --evidence-directory build/phase6-evidence/greeter-regression \
  --disk-timeout 1200 \
  --boot-timeout 420

python3 scripts/run_qemu_uefi_smoke.py \
  --image localhost/winnux-base:0.1-dev \
  --evidence-directory build/phase6-evidence/headless-regression \
  --disk-timeout 1200 \
  --boot-timeout 300
```

## Observed session milestones

Ordered serial markers:

1. `WINNUX_PLASMA_SESSION_USER_OK user=winnux-smoke release=0.1 class=developer-preview`
2. `WINNUX_PLASMA_SESSION_WAYLAND_OK user=winnux-smoke release=0.1 class=developer-preview`
3. `WINNUX_PLASMA_SESSION_SHELL_OK user=winnux-smoke release=0.1 class=developer-preview`
4. `systemd-shutdown[1]: Powering off.`
5. `ACPI: PM: Preparing to enter system sleep state S5`

The session `result.json` recorded `"status": "passed"` and retained false
values for panel layout, OpenGL, Vulkan, Secure Boot, and physical hardware.
The session result SHA-256 was
`81acd30f283cf55824f6b8f1ff5ffa8e7068f20e6ae5dc147046d38306ca551a`;
the serial log SHA-256 was
`1051c5282be856dd90cdb024a3f3ec7320a2e98933d19de5e6a6e3e090c7b81f`.

## Open decisions

- how to capture trustworthy visual and interaction evidence without weakening
  the headless, network-isolated test boundary;
- the panel-layout contract and branding acceptance criteria;
- the ISO construction and installer design, which remain outside version 0.1
  scope until separately reviewed;
- the graphics acceleration and scaling test matrix.

## Tests not performed

- screenshot or video capture;
- keyboard, pointer, panel, launcher, browser, or application interaction;
- scaling at 100%, 125%, 150%, or 200%;
- OpenGL, Vulkan, video decode, suspend/resume, or multiple displays;
- update and bootc rollback with a logged-in session;
- ISO build or installation;
- Secure Boot;
- physical hardware.
