# Phase 5 — Winnux 0.1 desktop and image decision package

- **Status:** Proposed implementation-ready recommendations for human review
- **Branch intent:** `docs/phase-5-desktop-decisions` based on `origin/main`
- **Covers:** TODO sections 1.4, 1.5, and image-relevant parts of 1.6
- **Binding ADR:** [`docs/adr/0005-desktop-and-image-baseline.md`](../adr/0005-desktop-and-image-baseline.md) (Proposed — not Accepted)
- **Manifests:**
  - [`docs/image/manifests/winnux-0.1-desktop-packages.md`](../image/manifests/winnux-0.1-desktop-packages.md)
  - [`docs/image/manifests/winnux-0.1-default-applications.md`](../image/manifests/winnux-0.1-default-applications.md)
- **Human review:** [`PHASE-5-HUMAN-REVIEW-CHECKLIST.md`](PHASE-5-HUMAN-REVIEW-CHECKLIST.md)

## How to read this document

Every major choice uses these labels:

| Label | Meaning |
| --- | --- |
| **Verified fact** | Observable in this repository, ADR evidence, or local Fedora 44 package inventory dated in the text. Not a claim that Winnux implements or tests the feature. |
| **Conclusion** | Engineering judgment derived from verified facts and product rules. |
| **Recommendation** | Proposed Winnux 0.1 default for implementers after human approval. |
| **Assumption** | Not yet proven; must not be restated as fact in release notes. |
| **Uncertainty** | Open risk or missing evidence that reviewers must accept or mitigate. |

This package does **not**:

- change any ADR status to Accepted,
- modify `winnux-kernel`,
- sign or publish releases,
- perform real-disk operations,
- claim hardware support or successful graphical functionality without documented Winnux tests,
- own the Flatpak/Flathub distribution ADR (parallel application-distribution work).

---

## 0. Baseline inputs

### Verified facts

1. Winnux 0.1 requires KDE Plasma on Wayland, graphical login, classic bottom panel, basic default applications, and QEMU evidence ([`docs/releases/VERSION-0.1-SCOPE.md`](../releases/VERSION-0.1-SCOPE.md)).
2. Product blueprint locks the classic bottom panel with menu/search left and tray/clock right ([`docs/product/PRODUCT-BLUEPRINT.md`](PRODUCT-BLUEPRINT.md)).
3. ADR 0002 proposes digest-pinned Fedora 44 bootc base `quay.io/fedora/fedora-bootc@sha256:19a98766eb2c6ecc30aafd2d8fe1e0ae3b05f6030dca9d9c063a10df26792820` with status **Proposed**.
4. Phase 4 verified one headless UEFI/KVM multi-user boot of the minimal image; graphical desktop was explicitly **not** verified ([`docs/testing/phase-4-qemu-foundation.md`](../testing/phase-4-qemu-foundation.md)).
5. On a local Fedora 44 KDE Plasma Desktop Edition host (2026-07-26 inventory used only as packaging reference):
   - Plasma desktop/workspace packages at **6.7.3**,
   - Plasma Login Manager `plasma-login-manager-6.7.3-4.fc44` with `plasmalogin.service`,
   - Wayland session file `plasma.desktop` executes `startplasma-wayland`,
   - Mesa **26.1.5**, vulkan-loader **1.4.341.0**,
   - Firefox **153.0**, Dolphin/Okular/Gwenview/Ark Gear **26.04.3**,
   - Fedora comps group `kde-desktop` lists `plasma-login-manager` and `kcm-plasmalogin` as mandatory (not SDDM).
6. Fedora 44 Atomic/Kinoite public notes state Plasma Login Manager replaces SDDM on KDE variants (upstream Fedora Change *PlasmaLoginManager*).
7. Approved transparent brand assets exist under `assets/brand/transparent/`; boot splash candidates are inventory only and not boot-verified ([`docs/brand/ASSET-INVENTORY.md`](../brand/ASSET-INVENTORY.md)).

### Conclusions

- Composing an explicit package set on `fedora-bootc` remains preferable to forking Kinoite wholesale, consistent with ADR 0002.
- Login-manager choice should follow Fedora 44 KDE defaults unless Winnux evidence forces a temporary SDDM fallback.
- All desktop claims require new graphical QEMU evidence; Phase 4 does not extend.

### Assumptions

- Human review will accept Plasma 6.x on Fedora 44 without waiting for a later Plasma major.
- Parallel Flatpak ADR will remain compatible with shipping Discover Flatpak backend RPMs in the image.
- Observed host NEVRAs approximate what a digest-pinned image build can resolve near 2026-07-26; final pins are frozen at image build time.

---

## 1. Plasma / Wayland session

### Recommendation

Approve **Plasma Wayland only** as the Winnux 0.1 supported session. Ship `plasma-desktop`, `plasma-workspace`, `kwin`, `kscreen`, `kscreenlocker`, `qt6-qtwayland`, and `xorg-x11-server-Xwayland`. Do not install or advertise `plasma-workspace-x11` as a supported session.

### Alternatives

| Option | Why considered | Why not default |
| --- | --- | --- |
| Plasma X11 session | Mature fallback for broken Wayland GPU paths | 0.1 scope and architecture already select Wayland; X11 session doubles test matrix |
| GNOME Wayland | Strong Fedora Workstation support | Product and architecture lock KDE Plasma / QML / Kirigami |
| Sway/COSMIC | Smaller images | Wrong product model for Windows switchers |

### Source / provenance

- Product: VERSION-0.1-SCOPE, ARCHITECTURE.md, PRODUCT-BLUEPRINT.
- Packaging: Fedora `plasma.desktop` Wayland session; host inventory 2026-07-26.

### Security and privacy

Wayland reduces global input sniffer risk relative to classic X11. XWayland still exists for legacy clients. No network requirement for session start.

### Package / update / image-size

Core Plasma stack is multi-hundred MiB with Qt/KF dependencies. Updates ride the atomic bootc image. Rollback restores previous deployment including desktop RPMs.

### Rollback and recovery

Failed desktop package updates roll back with the bootc deployment. Separate graphical recovery path (fallback login, text Plymouth) must remain bootable; headless smoke target remains available.

### Accessibility

Plasma Wayland supports keyboard navigation, Orca, and scaling; must be re-verified in Winnux QEMU, not assumed from upstream.

### Uncertainty

- Exact Plasma NEVRA at image pin time will differ from host inventory.
- Multi-GPU and fractional scaling edge cases are untested on Winnux.
- **Assumption:** virtio-gpu or std VGA under QEMU is sufficient to reach a greeter and session for evidence purposes.

---

## 2. Graphical login manager

### Recommendation

Use **Plasma Login Manager** (`plasma-login-manager`, `kcm-plasmalogin`, `kde-settings-plasmalogin`). Enable `plasmalogin.service`. Set normal default target to `graphical.target`. Brand the greeter with Winnux logo and Developer Preview text without copying third-party visual identity.

**Autologin:** disabled by default for Developer Preview safety on multi-user mental model; QEMU graphical harness may use a dedicated test user with documented, non-production autologin only if required for automation — that harness choice is an implementation detail and must not become the product default.

### Alternatives

| Option | Trade-off |
| --- | --- |
| **SDDM** + `sddm-wayland-plasma` | Better documented elsewhere; Fedora 44 KDE is moving away; still valid emergency fallback |
| GDM | Pulls GNOME stack; poor fit |
| No greeter / getty only | Fails 0.1 graphical login requirement |

### Source / provenance

- Fedora Change *PlasmaLoginManager*; Fedora 44 Kinoite release notes (Plasma Login Manager replaces SDDM).
- Host: packages installed; `plasmalogin.service` present; SDDM not installed on inventory host.
- Comps: `kde-desktop` mandatory packages include PLM.

### Security and privacy

Local accounts only for 0.1; no mandatory online identity. Greeter must not phone home. Session files must not embed secrets. Test autologin credentials must never ship in the published image.

### Package / update / image-size

`plasma-login-manager` ~1.5 MiB installed on host inventory; settings packages small. Low size impact relative to Plasma itself.

### Rollback and recovery

If PLM fails to start, boot into previous deployment or emergency multi-user target. Document serial console recovery. Keep headless smoke path independent of PLM.

### Accessibility

Greeter must support keyboard-only login and adequate contrast. Screen reader at greeter is a known hard area on many DMs — treat greeter Orca support as **unverified** until tested.

### Uncertainty

- PLM is newer than SDDM; branding APIs and theming paths need implementation research during Phase 2 desktop integration.
- TODO.md historically mentioned SDDM contract tests; contracts should name PLM (or “approved greeter”) instead.
- **Fallback policy:** if PLM blocks the graphical evidence gate, a time-boxed SDDM fallback may be used only with an ADR amendment and explicit test notes — not silently.

---

## 3. Panel layout (classic bottom model)

### Recommendation

Lock first-run layout to a **full-width bottom panel**:

1. **Left:** Winnux application menu (Kickoff applet branded in metadata/strings) and a clear search entry (KRunner via shortcut + menu search; optional dedicated search widget if it stays simple).
2. **Center-left:** Icons-only task manager (`org.kde.plasma.icontasks`) with pinned defaults: Firefox, Dolphin, Discover, Winnux Welcome.
3. **Right:** System tray (network via `plasma-nm`, sound via `plasma-pa`, battery via Powerdevil when hardware reports battery, notifications) and digital clock.
4. **Not default:** floating panel, centered dock, top panel, or Windows-11-style centered icons as the only layout.
5. **Pager / virtual desktops:** omit from default panel (available in settings). Windows switchers should not confront virtual-desktop UI on first boot.
6. **Show desktop:** optional; omit if it crowds a short panel at 125–150% scaling.

Implement via a Winnux look-and-feel or layout package under the image tree (for example `org.winnux.desktop` look-and-feel) rather than relying on post-boot manual clicks.

### Alternatives

| Option | Decision |
| --- | --- |
| Stock Fedora Plasma default panel (includes pager) | Start from it, then remove pager and rebrand |
| Latte Dock / third-party docks | Rejected: extra maintenance, not Fedora default |
| Top panel (ChromeOS-like) | Rejected: conflicts with product blueprint |

### Source / provenance

- PRODUCT-BLUEPRINT §5; VERSION-0.1-SCOPE §2.
- Upstream template `org.kde.plasma.desktop.defaultPanel` layout.js (Kickoff, pager, icontasks, tray, clock).

### Security and privacy

Panel itself is low risk. Network and bluetooth tray entries must not auto-join untrusted networks without user action (NetworkManager defaults apply).

### Package / update / image-size

Configuration-only plus small branding package. Size negligible.

### Rollback and recovery

Layout in `/usr` rolls back with image. User overrides in `$HOME` survive rollback — document that personal Plasma config is not reset by system rollback.

### Accessibility

Minimum panel height must remain usable at 200% scaling. All tray actions keyboard reachable via expanded tray and System Settings. Focus order: menu → tasks → tray → clock.

### Uncertainty

- Exact Kickoff vs. other menu applets may change with Plasma releases; pin applet IDs in contract tests.
- Battery widget behavior in QEMU without battery hardware: hide or show unavailable — verify and document.

---

## 4. Light and dark theme, visual language

### Recommendation

| Element | Default | Alternate |
| --- | --- | --- |
| Global theme / Plasma style | Breeze Light | Breeze Dark |
| Colors | Breeze Light | Breeze Dark / Twilight optional later |
| Icons | Breeze icons (`breeze-icon-theme`, `kf6-breeze-icons`) | same family |
| Cursors | Breeze | Breeze |
| GTK integration | `breeze-gtk-gtk3` / `gtk4` | same |
| Application style | Breeze | Breeze |
| Window decoration | Breeze | Breeze |
| First-run | Light | User can switch in Settings without terminal |

**Winnux identity overlays (not a full custom QStyle in 0.1):**

- menu and system logos from `assets/brand/transparent/`,
- wallpaper: solid or subtle branded wallpaper using approved colors; avoid busy AI backgrounds,
- greeter and About: Developer Preview badge,
- never recolor master logo assets at runtime; pick light or dark approved variant.

### Typography, spacing, and interaction states (Winnux-owned UI)

| Token | Recommendation |
| --- | --- |
| UI sans | Noto Sans (Fedora default-fonts core sans → Noto) |
| UI mono | Noto Sans Mono |
| Document metrics | Liberation Sans/Serif/Mono available |
| Base size | Plasma default; user scaling is the primary enlargement tool |
| Spacing | Kirigami units; do not hard-code pixel paddings in Winnux apps |
| Focus | Visible focus ring; never remove outlines for aesthetics |
| Hover | Breeze hover; do not rely on hover alone for essential actions |
| Disabled | Reduced contrast but still readable; not color-only |
| Warning | Breeze neutral warning role + icon + text |
| Error | Breeze negative role + icon + text |
| Contrast targets | Text ≥ 4.5:1 against surface for body text on Winnux surfaces; non-text UI ≥ 3:1 where practical |

### Alternatives

| Option | Decision |
| --- | --- |
| Custom Winnux QStyle for 0.1 | Deferred; high cost, high regression risk |
| Oxygen / other classic themes | Available via repos later; not default |
| Copy Windows 11 visual metrics | Rejected: trademark/confusion risk (asset policy + product promise) |

### Source / provenance

- ASSET-POLICY and ASSET-INVENTORY.
- Fedora packages: `plasma-breeze`, `breeze-*`, `plasma-lookandfeel-fedora` (do not ship Fedora look-and-feel as final Winnux identity; use as packaging reference only).

### Security and privacy

Themes from untrusted KDE Store are not preinstalled. Discover KNS backend may exist; remote content installation is user-initiated and should be reviewed under Flatpak/store policy.

### Package / update / image-size

Breeze stack is required by Plasma; incremental branding is small. Avoid shipping both large third-party icon sets.

### Rollback and recovery

System theme defaults return with deployment rollback; user theme choices in home persist.

### Accessibility

Light default generally better for some low-vision environments outdoors; dark must meet contrast. Reduced motion: prefer disabling animated wallpaper and excessive effects by default for Developer Preview calmness.

### Uncertainty

- Full palette tokens for Winnux brand colors are not yet a formal design system document; 0.1 uses Breeze + logo overlays.
- Trademark/similarity checks remain open before commercial launch (asset policy).

---

## 5. Accessibility requirements

### Recommendation (0.1 baseline)

| Requirement | Decision |
| --- | --- |
| Keyboard navigation | All Winnux-owned flows completable without pointer |
| Focus visibility | Mandatory on Winnux apps; Plasma defaults retained system-wide |
| Contrast | Targets above; automated checks later for Welcome |
| Scaling | Support 100%, 125%, 150%, 200% in test plan; QEMU evidence when practical |
| Screen reader | Install `orca`, `speech-dispatcher`, `speech-dispatcher-espeak-ng`, `espeak-ng`, `at-spi2-core`; document enable path in Welcome help without claiming full audit |
| Reduced motion | Prefer reduced animations in default Winnux look-and-feel where configurable |
| Color independence | Status icons + text; no color-only errors in Winnux apps |
| Text size | Rely on global scaling first; Winnux apps use default fonts |

### Alternatives

| Option | Decision |
| --- | --- |
| Full WCAG 2.2 AA certification in 0.1 | Not claimed; target practices without certification language |
| Ship without Orca to save size | Rejected: accessibility is a 0.1 product expectation even if incomplete |

### Source / provenance

- PRODUCT-BLUEPRINT open decisions; VERSION-0.1-SCOPE localization and UI quality expectations.
- Host inventory packages for Orca stack (sizes approximate).

### Security and privacy

Screen readers access on-screen text locally. Do not enable cloud TTS. Magnification tools that log screens require careful defaults if added later.

### Package / update / image-size

Orca + speech stack roughly tens of MiB installed. Acceptable for 0.1.

### Rollback and recovery

Accessibility packages roll back with image. User a11y settings in home persist.

### Uncertainty

- No Winnux accessibility audit has been run.
- Greeter screen-reader support is uncertain.
- Swedish speech quality with espeak-ng is limited; do not claim natural Swedish TTS.

---

## 6. Boot splash and failure fallback

### Recommendation

1. Install Plymouth with graphical plugins (`plymouth`, `plymouth-plugin-two-step` or spinner family, label plugin as needed).
2. Provide a **Winnux Plymouth theme** using approved dark-background light logo assets from `assets/brand/transparent/boot/`.
3. Keep text fallback themes installed (`details`/`text`/spinner).
4. On graphical splash failure: boot continues; serial console remains usable for smoke harness; no infinite hang on missing GPU.
5. Do not claim UEFI firmware splash or Secure Boot branded boot path in 0.1.
6. GRUB: keep readable text; optional Winnux colors later — not required for first graphical vertical.

### Alternatives

| Option | Decision |
| --- | --- |
| No Plymouth | Faster bring-up, poorer product feel; rejected for scope that requires tested splash |
| Firmware-level BGRT only | Insufficient product branding control |
| Video bootsplash animations | Rejected for 0.1 complexity |

### Source / provenance

- VERSION-0.1-SCOPE boot splash requirement.
- ASSET-INVENTORY boot candidates (not verified rendered).
- Fedora Plymouth packages on host inventory.

### Security and privacy

Splash must not display passwords or user lists. No network.

### Package / update / image-size

Plymouth stack small relative to firmware blobs.

### Rollback and recovery

Initramfs regeneration is part of image build/update. Broken splash must not block emergency boot; prefer fail-open to text.

### Accessibility

Animated splash should be simple; text fallback helps. Do not rely on splash for essential instructions.

### Uncertainty

- Theme packaging for bootc/initramfs not yet implemented in this repo.
- QEMU may not exercise the same code paths as physical GPUs.
- **Assumption:** spinner/two-step plugin family remains available on Fedora 44 for custom themes.

---

## 7. Default applications (product choices)

See full rows in [`winnux-0.1-default-applications.md`](../image/manifests/winnux-0.1-default-applications.md). Summary recommendations:

| Need | Choice | Delivery |
| --- | --- | --- |
| Browser | Firefox | RPM |
| Files | Dolphin | RPM |
| PDF | Okular | RPM |
| Images | Gwenview | RPM |
| Video | Dragon Player | RPM |
| Audio library | Elisa | RPM |
| Text | KWrite | RPM |
| Screenshots | Spectacle | RPM |
| Archives | Ark | RPM |
| App installer | Plasma Discover + Flatpak backend RPMs | RPM infrastructure |
| Office | **Out of 0.1 base image** | Optional Flatpak later |

### Why this set

- Matches Plasma-native apps Windows switchers can learn once.
- Avoids double-shipping (RPM + Flatpak) of the same large apps in the first image.
- Keeps office suite out until Discover and image-size gates exist.
- Aligns with parallel Flatpak direction for *additional* apps without depending on that ADR being merged first for core MIME defaults.

### Browser alternatives

| Browser | Verdict |
| --- | --- |
| Firefox RPM | **Recommended default** |
| Firefox Flatpak | Optional later; better sandbox, worse offline/default integration for first boot |
| Chromium/Chrome | Optional Flatpak later; not default |
| GNOME Web | Rejected as default on Plasma image |

### Media player alternatives

| Player | Verdict |
| --- | --- |
| Dragon + Elisa | **Recommended** simple split for video vs music |
| Haruna | Strong modern alternative; optional Flatpak/RPM later |
| VLC Flatpak | Familiar; recommend via store after Flatpak works, not base RPM (codec/plugin surface) |
| Totem | GNOME-centric |

### Office suite decision

**Verified fact:** LibreOffice packages on inventory host sum ~381 MiB installed size.

**Recommendation:** do not include LibreOffice in the 0.1 base image. Revisit after Discover Flatpak install path works; document “install LibreOffice from store” in Welcome only when that path is verified.

### Codec implications

- Base image uses Fedora free codecs (`ffmpeg-free` if pulled by deps, openh264 plugins where Fedora provides).
- Do not enable RPM Fusion in the 0.1 base decision.
- Do not claim Netflix/Widevine/hardware bitstreams without tests.

### Update and rollback

- RPM defaults update only with the atomic image.
- Flatpak apps (when enabled) update independently and survive system rollback — must be explained in user docs later.
- Removing an RPM default requires a new image version.

---

## 8. Mesa, Vulkan, video decoding

### Recommendation

| Component | Packages (names) | Role |
| --- | --- | --- |
| OpenGL/DRI | `mesa-dri-drivers`, `mesa-libGL`, `mesa-libEGL`, `mesa-libgbm`, `mesa-filesystem` | AMD/Intel/virtio render |
| Vulkan | `mesa-vulkan-drivers`, `vulkan-loader` | Vulkan ICDs including virtio |
| VA-API core | `libva` | API |
| Intel media | `libva-intel-media-driver` | iHD VA-API |
| Tools (debug optional) | `vulkan-tools`, `wayland-utils` | Not required on end-user path; useful in Developer Preview image or debug overlay |

**Verified fact (host inventory):** `mesa-dri-drivers` provides `mesa-va-drivers` and contains `*_drv_video.so` for radeonsi, virtio_gpu, iHD, etc. Vulkan ICDs include intel, radeon, virtio.

### Alternatives

| Option | Decision |
| --- | --- |
| Minimal swrast only | Too weak for product desktop evidence |
| AMDVLK / other non-Mesa ICDs | Out of scope |
| NVIDIA proprietary stack | Separate experimental variant later |

### Security and privacy

Mesa and libva are userspace; GPU vulnerabilities are patched via image updates. No extra telemetry.

### Package / update / image-size

Rough host installed sizes: `mesa-dri-drivers` ~52 MiB, `mesa-vulkan-drivers` ~169 MiB, `libva-intel-media-driver` ~11 MiB. Vulkan drivers dominate; still required for modern desktops and testing.

### Rollback and recovery

Graphics stack rolls back with deployment. Broken GPU stack: previous deployment or text mode.

### Accessibility

GPU acceleration improves compositor smoothness for magnifiers; not a substitute for a11y features.

### Uncertainty

- **No Winnux test has proven OpenGL, Vulkan, or VA-API success.**
- QEMU virtio-gpu capabilities differ from physical AMD/Intel GPUs.
- Exact Mesa NEVRA must be pinned per image build, not trusted from this document forever.

---

## 9. Firmware and microcode

### Recommendation (AMD/Intel Developer Preview image)

| Package | Include | Rationale |
| --- | --- | --- |
| `linux-firmware` | Yes | Broad device firmware |
| `amd-gpu-firmware` | Yes | AMD GPU firmware |
| `intel-gpu-firmware` | Yes | Intel GPU firmware |
| `nvidia-gpu-firmware` | No (default image) | Belongs with NVIDIA variant discussion; large (~100+ MiB host inventory) |
| `microcode_ctl` | Yes | CPU microcode |
| `fwupd` + UEFI capsule plugin | Yes (Developer Preview) | Firmware update tooling present; **no claim** that LVFS updates are tested on Winnux |

### Alternatives

| Option | Decision |
| --- | --- |
| Empty firmware set | Breaks many physical devices; poor future path |
| Full nvidia firmware in main image | Size + variant boundary confusion |

### Source / provenance

Fedora linux-firmware packaging split; host inventory 2026-07-26.

### Security and privacy

Firmware blobs are vendor-supplied via Fedora. Microcode updates are security-relevant. fwupd talks to LVFS when used — user/network initiated; not automatic silent payload in this decision.

### Package / update / image-size

`linux-firmware` ~50 MiB, `amd-gpu-firmware` ~27 MiB, `intel-gpu-firmware` ~12 MiB, `microcode_ctl` ~16 MiB on host inventory (approximate installed sizes). Dominant cost after Mesa/Firefox.

### Rollback and recovery

Firmware packages roll back with image; device firmware flashed via fwupd may **not** roll back with bootc — document this limitation clearly in user-facing recovery docs later.

### Uncertainty

- Physical device coverage unknown.
- fwupd on bootc atomic systems needs dedicated verification before recommending firmware updates to users.

---

## 10. Fonts

### Recommendation

Minimum set for English and Swedish UI and documents:

- `default-fonts-core-sans`, `default-fonts-core-mono`, `default-fonts-core-emoji`, `default-fonts-core-math`, `default-fonts-core-serif` (meta packages),
- Noto Sans / Mono VF as resolved by defaults,
- `liberation-fonts-all` or sans/serif/mono components,
- `langpacks-en`, `langpacks-sv`,
- `google-noto-color-emoji-fonts` (or core emoji default resolution).

Defer bulk CJK and full world script packs if image size measurement requires a cut; architecture for RTL remains in apps even if fonts are incomplete.

### Alternatives

| Option | Decision |
| --- | --- |
| Full Fedora default-fonts world set | Excellent coverage, large; second-pass if size allows |
| Only Liberation | Weak UI coverage |

### Security and privacy

Fonts are data packages; low risk.

### Image-size

Core Noto VF packages are moderate; full Noto script collection is large — control explicitly in the package manifest.

### Uncertainty

- Swedish-specific typographic preferences not yet reviewed by localization owners beyond langpacks.

---

## 11. Networking and audio (image-relevant)

### Recommendation

| Area | Packages |
| --- | --- |
| Network core | `NetworkManager`, `NetworkManager-wifi`, `NetworkManager-bluetooth`, `NetworkManager-wwan` as needed |
| VPN plugins | Include common NM VPN plugins used by Fedora KDE defaults if size allows; otherwise document optional set |
| Plasma UI | `plasma-nm`, `plasma-pa` |
| Firewall | `firewalld` |
| Audio | `pipewire`, `pipewire-pulseaudio`, `wireplumber`, `plasma-pa` |
| Bluetooth UI | `bluedevil`, `bluez` |

Headless QEMU smoke continues with networking disabled. Graphical 0.1 network tests use an explicit, documented network backend.

### Alternatives

| Option | Decision |
| --- | --- |
| systemd-networkd only | Poor Plasma integration for target users |
| PulseAudio classic | Fedora path is PipeWire |

### Security and privacy

- No captive-portal credential storage design in 0.1 beyond NetworkManager defaults.
- Connectivity checks: Fedora ships `NetworkManager-config-connectivity-fedora`; evaluate privacy (HTTP check to Fedora) — **Recommendation:** keep for Developer Preview compatibility but document that it performs network connectivity checks; revisit if stricter privacy default is required before wider release.
- Firewalld on; do not open development ports in the image.

### Uncertainty

- Exact VPN plugin subset still tunable at implementation time.
- Connectivity-check privacy trade-off needs human product confirmation.

---

## 12. Virtual and physical hardware baseline (labels)

### Recommendation — virtual (primary 0.1 evidence)

| Item | Baseline |
| --- | --- |
| Arch | x86-64 |
| Firmware | UEFI via OVMF |
| Hypervisor | QEMU/KVM only for official evidence (no silent TCG) |
| Chipset | q35 |
| GPU for graphical tests | virtio-gpu preferred; document actual device used in evidence |
| RAM (graphical) | minimum 4 GiB recommended |
| Disk (graphical) | minimum 20 GiB recommended qcow2 |
| Input | virtio keyboard/tablet or USB tablet |
| Network (graphical tests) | explicit user/virtio net when testing browser; none for security smoke |
| Guest tools optional | `qemu-guest-agent`, `spice-vdagent` for Developer Preview convenience — not proof of product quality |

### Recommendation — physical

All physical classes remain **`unknown`** until documented tests exist. Planned variant naming:

- **AMD/Intel Developer Preview image** (this package),
- **NVIDIA open experimental** (later; never “certified” without evidence),
- Support labels only from AGENTS.md vocabulary: `certified`, `supported`, `limited`, `experimental`, `unsupported`, `unknown`.

### Minimum vs recommended (product wording)

| Class | CPU | RAM | GPU | Storage |
| --- | --- | --- | --- | --- |
| Minimum (VM evidence intent) | x86-64 with virtualization | 4 GiB | virtio-gpu or basic VGA sufficient to start greeter | 20 GiB |
| Recommended (future physical DP) | dual-core+ | 8 GiB | AMD or Intel GPU with Mesa | 40 GiB+ |

These are planning numbers, **not** validated hardware requirements.

### Uncertainty

- No physical machine has a Winnux support label from test evidence in this repository.

---

## 13. Kernel (1.6 boundary — not decided here)

### Verified fact

Phase 4 guest kernel inventory was `7.1.4-204.fc44.x86_64` from the Fedora bootc base, not a Winnux-selected LTS pin.

### Recommendation

Do **not** treat that kernel as the production Winnux baseline. Kernel pin, config, and update policy remain `winnux-kernel` work. Image builds continue to consume whatever kernel the pinned bootc base and future Winnux kernel integration provide, with explicit version recording in release notes.

---

## 14. Image-size and reproducibility implications

### Conclusions

- Moving from minimal bootc tracer bullet to Plasma desktop will dominate image size (Plasma + Qt + Firefox + Mesa + firmware).
- Reproducibility evidence from Phase 3 applies only to the minimal image and **must be re-run** after package addition (ADR 0002).
- Avoid `dnf update` broad upgrades during build; install explicit package lists.

### Rough size drivers (host inventory, approximate installed)

| Area | Order of magnitude |
| --- | --- |
| Firefox + langpacks | ~330 MiB |
| Mesa DRI + Vulkan | ~220 MiB |
| Firmware + microcode | ~100+ MiB |
| LibreOffice (excluded) | ~381 MiB avoided |
| Plasma desktop/workspace alone | ~70 MiB + large dependency closure |

Dependency closure is much larger than leaf package sizes; measure on actual image builds.

---

## 15. Cross-links to parallel work (do not modify here)

| Topic | Owner |
| --- | --- |
| Flatpak/Flathub as primary app distribution | Parallel application-distribution documentation branch / future ADR |
| Winnux Essentials catalog | Parallel branch |
| Network storage / Windows switcher research | Parallel `docs/network-storage-design` branch |
| Kernel pin | `winnux-kernel` |

This package only requires that the **image** contain Discover Flatpak backend RPMs and Flatpak runtime packages so implementation of a store path is not blocked.

---

## 16. Implementation sequence after acceptance

1. Land RED contract tests for package manifest, PLM/graphical.target, Plasma Wayland session, smoke target non-default.
2. Extend `images/base` (or desktop image Containerfile) with pinned package set — no broad upgrades.
3. Add Winnux panel/look-and-feel/Plymouth branding packages.
4. Build image; re-run lint and reproducibility.
5. Extend QEMU harness for graphical milestones without weakening disk/network safety defaults for security smoke.
6. Record evidence; keep ADR Proposed until human acceptance criteria are met.

---

## 17. Document control

| Field | Value |
| --- | --- |
| Created | 2026-07-26 |
| Authors | Architecture decision package for human review |
| Supersedes | Informal open items in PRODUCT-BLUEPRINT “Open product decisions” for desktop defaults and 0.1 apps |
| Review checklist | [`PHASE-5-HUMAN-REVIEW-CHECKLIST.md`](PHASE-5-HUMAN-REVIEW-CHECKLIST.md) |
