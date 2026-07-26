# ADR 0005: Winnux 0.1 desktop product and image graphics baseline

- **Status:** Proposed
- **Date:** 2026-07-26
- **Decision area:** Plasma/Wayland desktop product (TODO 1.4), default applications for the image (TODO 1.5), and image-relevant graphics/firmware/hardware baseline (TODO 1.6 image parts)
- **Companion documents:**
  - [`docs/product/PHASE-5-DESKTOP-DECISIONS.md`](../product/PHASE-5-DESKTOP-DECISIONS.md)
  - [`docs/image/manifests/winnux-0.1-desktop-packages.md`](../image/manifests/winnux-0.1-desktop-packages.md)
  - [`docs/image/manifests/winnux-0.1-default-applications.md`](../image/manifests/winnux-0.1-default-applications.md)
  - [`docs/product/PHASE-5-HUMAN-REVIEW-CHECKLIST.md`](../product/PHASE-5-HUMAN-REVIEW-CHECKLIST.md)

## Context

Winnux 0.1 Developer Preview requires a graphical KDE Plasma Wayland desktop, a clear default application set, and a Mesa/firmware package baseline on the pinned Fedora 44 bootc foundation ([ADR 0002](0002-system-image-base.md), [VERSION-0.1-SCOPE.md](../releases/VERSION-0.1-SCOPE.md)).

Product principles already lock a classic bottom panel, Winnux branding without copying Microsoft identity, English/Swedish first-run, and no telemetry by default ([PRODUCT-BLUEPRINT.md](../product/PRODUCT-BLUEPRINT.md)). Remaining open work is the exact desktop layout language, login and splash, default applications, and the graphics/firmware set that must enter the bootc image.

This ADR proposes those choices as **implementation-ready recommendations**. It does **not** claim that Plasma, graphical login, hardware acceleration, video decoding, or any application has been verified on a Winnux image. Status remains Proposed until human review and the graphical QEMU evidence gates in the 0.1 scope pass.

Application *distribution* (Flatpak/Flathub as the primary GUI install model) is intentionally out of scope for this ADR. A parallel documentation branch owns that decision. This package only records which default applications ship in the image, by which delivery form (RPM vs Flatpak), and which packages the image must contain so a store backend can work later.

Kernel baseline selection and NVIDIA open-module experimental packaging remain in `winnux-kernel` and later image-variant work. This ADR covers only image-package choices that the AMD/Intel Developer Preview image must pin.

## Proposed decision

### A. Desktop session and login (1.4)

1. **Session:** KDE Plasma on Wayland only as the approved default session (`plasma.desktop` / `startplasma-wayland`). Do not ship Plasma X11 as a supported 0.1 session. Keep `xorg-x11-server-Xwayland` for X11 client compatibility.
2. **Display manager:** **Plasma Login Manager** (`plasma-login-manager`, service `plasmalogin.service`, settings via `kcm-plasmalogin` and `kde-settings-plasmalogin`), not SDDM. This matches Fedora 44 KDE/Kinoite direction.
3. **Default target:** `graphical.target` for normal desktop boots. The existing kernel-argument-gated `winnux-qemu-smoke.target` remains for headless boot regression and must not become the normal default.
4. **Panel layout:** Classic full-width bottom panel derived from Plasma's default panel template, customized for Winnux:
   - left: application menu (Kickoff or successor branded as Winnux menu) and search entry point,
   - center/left-of-tray: icons-only task manager with pinned defaults,
   - right: system tray (network, sound, battery when present, notifications) and digital clock.
   - Do not center the panel by default. Do not enable a Windows-11-style floating/centered dock as first-run default.
5. **Theme:** Breeze Light as first-run default; Breeze Dark as first-class alternate selectable without terminal use. Winnux branding overlays approved logos/icons only; do not invent AI replacement artwork. Use light artwork on dark surfaces and dark artwork on light surfaces per asset policy.
6. **Typography and states:** Noto Sans / Noto Sans Mono as UI defaults via Fedora `default-fonts-core-*` plus Liberation for document metric compatibility. Document focus, hover, disabled, warning, and error using Breeze color roles and a minimum 3:1 non-text / 4.5:1 text contrast target for Winnux-owned surfaces.
7. **Accessibility baseline:** keyboard navigation and visible focus required; scaling at least 100/125/150/200% paths planned in QEMU; Orca + Speech Dispatcher + espeak-ng installed; reduced-motion preference honored where Plasma supports it; status never conveyed by color alone on Winnux-owned UI.
8. **Boot splash:** Plymouth with a Winnux-branded theme built from approved transparent boot assets; fallback to Plymouth `text`/`details` and serial console evidence when graphical splash fails. Boot splash is not claimed working until QEMU (and later designated hardware) evidence exists.
9. **Developer Preview labeling:** graphical login, desktop, and About surfaces must show Developer Preview status.

### B. Default applications (1.5)

Ship one understandable default per 0.1 need:

| Need | Default | Delivery | Notes |
| --- | --- | --- | --- |
| Web browser | Firefox | RPM in image | Matches Fedora KDE default; Swedish/English langpacks |
| File manager | Dolphin | RPM | Plasma-native |
| PDF reader | Okular | RPM | Plasma-native |
| Image viewer | Gwenview | RPM | Plasma-native |
| Video and audio | Dragon (video) + Elisa (audio library) | RPM | Simple defaults; VLC/Haruna remain optional Flatpak recommendations later |
| Simple text editor | KWrite | RPM | Prefer over full Kate for size/simplicity |
| Screenshot | Spectacle | RPM | Plasma-native |
| Archives / ZIP | Ark | RPM | Plasma-native |
| Graphical app installer | Plasma Discover + Flatpak backend packages | RPM infrastructure | Full Flatpak/Flathub policy is a separate ADR; image must include backend packages so implementation is not blocked |
| Office suite | **Not in 0.1 base image** | Optional later Flatpak | LibreOffice RPM alone is ~381 MiB installed on host inventory; defer to keep image and rollback gates focused |

Record source, sandbox (Flatpak vs host RPM), permissions, codec implications, update path, and rollback in the application manifest.

### C. Graphics, firmware, networking, fonts, virtual baseline (1.6 image parts)

1. **Mesa / GL / Vulkan:** Fedora 44 Mesa stack (`mesa-dri-drivers`, `mesa-libGL`, `mesa-libEGL`, `mesa-libgbm`, `mesa-vulkan-drivers`, `vulkan-loader`). Observed host inventory versions are inventory only until the Winnux image pins digests at build time.
2. **Video decode (VA-API):** rely on Mesa Gallium video drivers shipped with `mesa-dri-drivers` (provides `mesa-va-drivers` on Fedora 44) plus `libva` and `libva-intel-media-driver` for Intel iHD. Do not claim acceleration works without test evidence. Exclude proprietary codec stacks and RPM Fusion from the 0.1 base decision.
3. **Firmware:** `linux-firmware`, `amd-gpu-firmware`, `intel-gpu-firmware`. Keep `nvidia-gpu-firmware` out of the AMD/Intel Developer Preview default set (size and variant boundaries). Firmware updates via `fwupd` are optional tooling in image; LVFS use on physical hardware is later evidence work.
4. **Microcode:** `microcode_ctl` for Intel/AMD CPU microcode loading on x86-64.
5. **Networking:** NetworkManager + wifi/bluetooth/wwan plugins as needed, Plasma NM applet (`plasma-nm`), PipeWire audio stack, firewalld present. Graphical networking is required for 0.1 scope networking tests; headless QEMU smoke continues with `-nic none`.
6. **Fonts:** Fedora default-fonts core packages for sans/mono/emoji/math, Noto families for UI, Liberation for compatibility, plus English and Swedish langpacks. Defer full world-script font bulk if image size requires a second pass; English and Swedish must work.
7. **Virtual hardware baseline (QEMU evidence target):** x86-64, UEFI/OVMF, KVM, q35, virtio devices, virtio-gpu or equivalent for graphical tests, enough RAM/disk for Plasma (recommended minimum for graphical QEMU: 4 GiB RAM, 20 GiB disk; headless smoke may remain leaner). Physical hardware labels stay `unknown` until documented tests exist.
8. **AMD/Intel image variant:** single Developer Preview image with Mesa open drivers. NVIDIA open-module experimental variant is a separate later decision and must not claim certification.
9. **Kernel:** not selected here; continue using the kernel present in the pinned bootc base only as inventory until `winnux-kernel` pins a production baseline.

## Alternatives considered

### Display manager: keep SDDM

Still available in Fedora 44 repositories. Rejected as default because Fedora 44 KDE/Kinoite replaced SDDM with Plasma Login Manager for integration with Plasma 6.6+ and systemd. SDDM remains a documented fallback if PLM blocks graphical evidence, but is not the planned default.

### Base on Fedora Kinoite image instead of composing on fedora-bootc

Would import a full desktop quickly. Rejected for 0.1 composition control: ADR 0002 chose minimal bootc tracer bullet; Winnux should add an explicit, contract-tested package set rather than inherit an entire Kinoite composition without review.

### Flatpak-only defaults for all desktop apps

Better long-term isolation, but hurts offline first boot, increases first-boot network dependence, and complicates Welcome and MIME defaults. Rejected for 0.1 core defaults; Flatpak remains the primary *user* install path once that ADR is accepted.

### Chromium/Chrome as default browser

Familiar to many Windows users. Rejected as default for licensing, sandbox packaging complexity on atomic images, and Fedora's Firefox default. Chrome/Chromium may appear later as optional Flatpaks without becoming the MIME default.

### Ship LibreOffice in the base image

Improves day-one document editing. Rejected for 0.1 base because of large installed size (~381 MiB on host inventory for LibreOffice packages alone), update surface, and weaker fit with atomic image reproducibility measurement. Offer as optional Flatpak after Discover works.

### Include NVIDIA proprietary or open modules in the main image

Rejected for the AMD/Intel Developer Preview path. NVIDIA remains an experimental variant without certification claims.

## Consequences

### Positive

- Aligns with Fedora 44 KDE packaging and Wayland-first Plasma.
- Classic bottom panel matches product blueprint for Windows switchers.
- Explicit package and application manifests enable RED contract tests before integration.
- Deferring office suite and NVIDIA keeps the first graphical image measurable.
- Accessibility packages are chosen before UI implementation freezes.

### Drawbacks and risks

- Plasma Login Manager is newer than SDDM; branding and autologin behavior need QEMU evidence.
- Host package versions drift; the image must pin at build time and re-measure reproducibility.
- Firefox as RPM is large (~280+ MiB with langpacks on host inventory).
- Without RPM Fusion, some proprietary codecs remain unavailable; must not be oversold.
- Parallel Flatpak ADR may refine store UX; this ADR only requires Discover Flatpak backend packages in the image.

## Security and data-protection impact

- No telemetry packages are enabled by this decision.
- Graphical login must not require a network account.
- Firewalld remains available; default network exposure in QEMU graphical tests must be explicit and documented (unlike headless smoke with networking disabled).
- Firmware and microcode come from Fedora packages; no third-party driver blobs in the AMD/Intel baseline.
- Discover/Flatpak backends do not themselves enable untrusted remotes until the Flatpak ADR and image integration define remotes.
- Accessibility speech packages process audio locally by default configuration intent; no cloud speech is introduced here.

## Maintenance

- Package names and observed NEVRAs are recorded in the package manifest with inventory date. Rebuilds must not use floating `dnf update` of the whole system (ADR 0002).
- Theme, splash, and panel layout live as configuration under the image tree and are covered by contract tests.
- Changing login manager, default browser, or Mesa major stream requires updating this ADR or a superseding ADR plus new QEMU evidence.
- Kernel baseline changes are owned by `winnux-kernel` and must not be inferred from this document.

## Verification status

**Not verified on a Winnux image at ADR creation time.**

Before this ADR may move to Accepted, human review must complete and at least the following evidence must exist (see 0.1 scope mandatory verification):

1. desktop package manifest contract tests,
2. image build with the approved package set on the pinned Fedora 44 bootc base,
3. OVMF/GRUB still boot,
4. Plasma Login Manager greeter appears,
5. Plasma Wayland session starts with approved panel layout,
6. default applications launch without terminal use for smoke paths,
7. reproducibility re-measured after package additions,
8. known limitations documented (no physical hardware claims, no Secure Boot, no NVIDIA certification).

Headless multi-user boot evidence from Phase 4 does **not** satisfy items 4–6.

## References

- [ADR 0001 — Repository boundaries](0001-repository-boundaries.md)
- [ADR 0002 — Fedora bootc system image foundation](0002-system-image-base.md)
- [VERSION-0.1-SCOPE.md](../releases/VERSION-0.1-SCOPE.md)
- [PRODUCT-BLUEPRINT.md](../product/PRODUCT-BLUEPRINT.md)
- Fedora Change: Plasma Login Manager (Fedora 44 KDE variants)
- Host inventory: Fedora Linux 44 KDE Plasma Desktop Edition packages observed 2026-07-26 (local engineering host; not Winnux image evidence)
