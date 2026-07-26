# Winnux 0.1 desktop package manifest (proposed)

- **Status:** Proposed — contract-test target for Phase 2 desktop image work
- **Decision package:** [`docs/product/PHASE-5-DESKTOP-DECISIONS.md`](../../product/PHASE-5-DESKTOP-DECISIONS.md)
- **ADR:** [`docs/adr/0005-desktop-and-image-baseline.md`](../../adr/0005-desktop-and-image-baseline.md) (Proposed)
- **Base image:** digest-pinned Fedora 44 bootc per ADR 0002
- **Architecture:** `linux/amd64` / x86-64
- **Inventory date for example NEVRAs:** 2026-07-26 (local Fedora 44 host packaging reference only)

## Reading rules

1. **Package names** are the implementation contract. Exact NEVRAs are frozen at image build time and recorded in build evidence — not forever frozen in this file.
2. Example NEVRAs below are **Verified facts about a non-Winnux host inventory**, useful for size and naming. They are **not** evidence that the Winnux image contains them.
3. Groups marked **REQUIRED** must appear in the desktop image. **RECOMMENDED** should appear unless a human review amends this manifest. **EXCLUDED** must not be installed by default.
4. Do not run general `dnf update` / `dnf upgrade` during image build (ADR 0002).
5. Dependency closure will pull additional packages; the image lockfile/manifest produced by the build is the ground truth for CI.

---

## A. Session, compositor, and desktop shell

| Package | Class | Example NEVRA (inventory) | Notes |
| --- | --- | --- | --- |
| `plasma-desktop` | REQUIRED | `plasma-desktop-6.7.3-1.fc44` | Desktop shell |
| `plasma-workspace` | REQUIRED | `plasma-workspace-6.7.3-1.fc44` | Workspace |
| `plasma-workspace-common` | REQUIRED | (dep) | Shared files |
| `plasma-workspace-wallpapers` | RECOMMENDED | (dep) | May replace with Winnux wallpapers later |
| `kwin` | REQUIRED | `kwin-6.7.3-1.fc44` | Compositor |
| `kscreen` | REQUIRED | `kscreen-6.7.3-1.fc44` | Display config |
| `kscreenlocker` | REQUIRED | `kscreenlocker-6.7.3-1.fc44` | Lock screen |
| `polkit-kde` | REQUIRED | (dep via comps) | Auth agent |
| `plasma-breeze` | REQUIRED | `plasma-breeze-6.7.3-1.fc44` | Breeze integration |
| `breeze-icon-theme` | REQUIRED | `breeze-icon-theme-6.28.0-1.fc44` | Icons |
| `kf6-breeze-icons` | REQUIRED | (dep) | KF6 icons |
| `breeze-cursor-theme` | REQUIRED | (dep) | Cursors |
| `breeze-gtk-gtk3` | RECOMMENDED | (dep) | GTK3 apps |
| `breeze-gtk-gtk4` | RECOMMENDED | (dep) | GTK4 apps |
| `qqc2-breeze-style` | RECOMMENDED | (dep) | QtQuick controls |
| `qt6-qtwayland` | REQUIRED | `qt6-qtwayland-6.11.1-1.fc44` | Qt Wayland |
| `xorg-x11-server-Xwayland` | REQUIRED | `xorg-x11-server-Xwayland-24.1.13-1.fc44` | X11 clients |
| `kf6-kirigami` | REQUIRED | (dep) | Winnux apps |
| `kf6-kirigami-addons` | REQUIRED | (dep) | Winnux apps |
| `plasma-workspace-x11` | EXCLUDED | — | No supported X11 session in 0.1 |

---

## B. Graphical login

| Package | Class | Example NEVRA (inventory) | Notes |
| --- | --- | --- | --- |
| `plasma-login-manager` | REQUIRED | `plasma-login-manager-6.7.3-4.fc44` | Greeter; service `plasmalogin` |
| `kcm-plasmalogin` | REQUIRED | `kcm-plasmalogin-6.7.3-4.fc44` | Settings KCM |
| `kde-settings-plasmalogin` | REQUIRED | `kde-settings-plasmalogin-43.101-3.fc44` | Fedora defaults seed; override with Winnux config |
| `sddm` | EXCLUDED (default) | — | Fallback only via ADR amendment |
| `sddm-kcm` | EXCLUDED (default) | — | |

**Systemd configuration contracts (implementation):**

- `plasmalogin.service` enabled for graphical boot.
- Default target: `graphical.target` for desktop images.
- `winnux-qemu-smoke.target` remains available and **not** the normal default (Phase 4 contract).

---

## C. Panel, networking, sound, power, bluetooth

| Package | Class | Example NEVRA (inventory) | Notes |
| --- | --- | --- | --- |
| `plasma-nm` | REQUIRED | `plasma-nm-6.7.3-1.fc44` | Network applet |
| `NetworkManager` | REQUIRED | `NetworkManager-1.56.1-2.fc44` | |
| `NetworkManager-wifi` | REQUIRED | (dep) | |
| `NetworkManager-bluetooth` | RECOMMENDED | (dep) | |
| `NetworkManager-wwan` | RECOMMENDED | (dep) | Laptops |
| `NetworkManager-config-connectivity-fedora` | RECOMMENDED* | (dep) | *Privacy review item |
| `plasma-pa` | REQUIRED | `plasma-pa-6.7.3-1.fc44` | Audio applet |
| `pipewire` | REQUIRED | `pipewire-1.6.8-1.fc44` | |
| `pipewire-pulseaudio` | REQUIRED | (dep) | |
| `wireplumber` | REQUIRED | `wireplumber-0.5.14-1.fc44` | |
| `powerdevil` | REQUIRED | `powerdevil-6.7.3-1.fc44` | Power/battery |
| `bluedevil` | RECOMMENDED | `bluedevil-6.7.3-1.fc44` | Bluetooth UI |
| `bluez` | RECOMMENDED | (dep) | |
| `firewalld` | REQUIRED | `firewalld-2.4.4-1.fc44` | |
| `udisks2` | REQUIRED | (dep) | Removable media |

**VPN plugins (RECOMMENDED set, adjustable at implementation):**

- `plasma-nm-openvpn`, `NetworkManager-openvpn`
- `plasma-nm-vpnc` / `NetworkManager-vpnc` optional
- Larger enterprise VPN plugins may be deferred

---

## D. Default application RPMs

| Package | Class | Example NEVRA (inventory) | Role |
| --- | --- | --- | --- |
| `firefox` | REQUIRED | `firefox-153.0-3.fc44` | Default browser |
| `firefox-langpacks` | REQUIRED | (dep) | Includes en/sv coverage via langpacks model |
| `dolphin` | REQUIRED | `dolphin-26.04.3-1.fc44` | File manager |
| `okular` | REQUIRED | `okular-26.04.3-1.fc44` | PDF |
| `gwenview` | REQUIRED | `gwenview-26.04.3-1.fc44` | Images |
| `dragon` | REQUIRED | `dragon-26.04.3-1.fc44` | Video |
| `elisa-player` | REQUIRED | `elisa-player-26.04.3-1.fc44` | Audio |
| `kwrite` | REQUIRED | `kwrite-26.04.3-1.fc44` | Text editor |
| `spectacle` | REQUIRED | `spectacle-6.7.3-1.fc44` | Screenshots |
| `ark` | REQUIRED | `ark-26.04.3-1.fc44` | Archives |
| `kate` | EXCLUDED (default) | — | Prefer KWrite size/simplicity |
| `libreoffice-*` | EXCLUDED (default) | — | Optional Flatpak later (~381 MiB avoided) |

Supporting libs (`dolphin-libs`, `okular-part`, `ark-libs`, …) come via dependencies.

---

## E. Discover and Flatpak infrastructure

| Package | Class | Example NEVRA (inventory) | Notes |
| --- | --- | --- | --- |
| `plasma-discover` | REQUIRED | `plasma-discover-6.7.3-1.fc44` | Graphical installer UI |
| `plasma-discover-flatpak` | REQUIRED | `plasma-discover-flatpak-6.7.3-1.fc44` | Flatpak backend |
| `plasma-discover-notifier` | RECOMMENDED | (dep) | Update notifier |
| `flatpak` | REQUIRED | `flatpak-1.18.0-1.fc44` | Runtime |
| `flatpak-libs` | REQUIRED | (dep) | |
| `flatpak-session-helper` | REQUIRED | (dep) | |
| `flatpak-selinux` | REQUIRED | (dep) | SELinux |
| `fedora-flathub-remote` | RECOMMENDED | `fedora-flathub-remote-1-12.fc44` | Remote config; final trust policy is separate ADR |
| `flatpak-kcm` | RECOMMENDED | `flatpak-kcm-6.7.3-1.fc44` | Permissions UI |
| `plasma-discover-packagekit` | RECOMMENDED* | (dep) | *On atomic bootc, PackageKit system installs may be wrong UX — prefer Flatpak backend prominence; may exclude if it encourages layered RPMs |
| `plasma-discover-rpm-ostree` | RECOMMENDED if available | — | Only if package exists and matches bootc update story; verify before enabling |
| `plasma-discover-snap` | EXCLUDED | — | Snap not selected |

---

## F. Mesa, Vulkan, video decode

| Package | Class | Example NEVRA (inventory) | Approx installed size (inventory) |
| --- | --- | --- | --- |
| `mesa-dri-drivers` | REQUIRED | `mesa-dri-drivers-26.1.5-1.fc44` | ~52 MiB (provides `mesa-va-drivers`) |
| `mesa-libGL` | REQUIRED | `mesa-libGL-26.1.5-1.fc44` | small |
| `mesa-libEGL` | REQUIRED | `mesa-libEGL-26.1.5-1.fc44` | small |
| `mesa-libgbm` | REQUIRED | (dep) | small |
| `mesa-filesystem` | REQUIRED | (dep) | small |
| `mesa-vulkan-drivers` | REQUIRED | `mesa-vulkan-drivers-26.1.5-1.fc44` | ~169 MiB |
| `vulkan-loader` | REQUIRED | `vulkan-loader-1.4.341.0-1.fc44` | small |
| `libva` | REQUIRED | `libva-2.23.0-3.fc44` | small |
| `libva-intel-media-driver` | REQUIRED | `libva-intel-media-driver-26.1.5-1.fc44` | ~11 MiB |
| `vulkan-tools` | RECOMMENDED (DP) | `vulkan-tools-1.4.341.0-1.fc44` | debug aid |
| `wayland-utils` | RECOMMENDED (DP) | (optional) | debug aid |
| NVIDIA proprietary userspace | EXCLUDED | — | Experimental variant later |

**Codec note:** allow Fedora free multimedia deps as pulled (`ffmpeg-free`, `openh264`, `mozilla-openh264`, `gstreamer1-plugin-openh264`) when required by apps. Do **not** enable RPM Fusion in this manifest.

---

## G. Firmware and microcode

| Package | Class | Example NEVRA (inventory) | Approx installed size (inventory) |
| --- | --- | --- | --- |
| `linux-firmware` | REQUIRED | `linux-firmware-20260622-1.fc44` | ~50 MiB |
| `linux-firmware-whence` | REQUIRED | (dep) | |
| `amd-gpu-firmware` | REQUIRED | `amd-gpu-firmware-20260622-1.fc44` | ~27 MiB |
| `intel-gpu-firmware` | REQUIRED | `intel-gpu-firmware-20260622-1.fc44` | ~12 MiB |
| `microcode_ctl` | REQUIRED | `microcode_ctl-2.1-74.fc44` | ~16 MiB |
| `nvidia-gpu-firmware` | EXCLUDED (default AMD/Intel image) | ~101 MiB inventory | NVIDIA variant discussion |
| `fwupd` | RECOMMENDED (DP) | `fwupd-2.1.6-1.fc44` | tooling |
| `fwupd-plugin-uefi-capsule-data` | RECOMMENDED (DP) | (dep) | |

---

## H. Fonts and language packs

| Package | Class | Notes |
| --- | --- | --- |
| `default-fonts-core-sans` | REQUIRED | Meta → Noto |
| `default-fonts-core-mono` | REQUIRED | |
| `default-fonts-core-serif` | REQUIRED | |
| `default-fonts-core-emoji` | REQUIRED | |
| `default-fonts-core-math` | REQUIRED | |
| `google-noto-sans-vf-fonts` | REQUIRED if not pulled | UI |
| `google-noto-sans-mono-vf-fonts` | REQUIRED if not pulled | Mono |
| `google-noto-color-emoji-fonts` | REQUIRED if not pulled | Emoji |
| `liberation-fonts-all` | REQUIRED | Document metrics |
| `langpacks-en` | REQUIRED | |
| `langpacks-sv` | REQUIRED | |
| Full CJK/world `default-fonts-*` | OPTIONAL second pass | Include if size budget allows |

---

## I. Accessibility

| Package | Class | Example NEVRA (inventory) |
| --- | --- | --- |
| `orca` | REQUIRED | `orca-50.2-1.fc44` |
| `at-spi2-core` | REQUIRED | (dep) |
| `speech-dispatcher` | REQUIRED | `speech-dispatcher-0.12.1-6.fc44` |
| `speech-dispatcher-espeak-ng` | REQUIRED | (dep) |
| `espeak-ng` | REQUIRED | `espeak-ng-1.52.0-3.fc44` |
| `qt6-qtspeech` | RECOMMENDED | (dep) |
| `brltty` | RECOMMENDED | Braille |

---

## J. Boot splash

| Package | Class | Notes |
| --- | --- | --- |
| `plymouth` | REQUIRED | |
| `plymouth-core-libs` | REQUIRED | |
| `plymouth-graphics-libs` | REQUIRED | |
| `plymouth-plugin-two-step` | RECOMMENDED | Theme plugin family |
| `plymouth-plugin-label` | RECOMMENDED | |
| `plymouth-theme-spinner` | RECOMMENDED | Fallback theme |
| `plymouth-scripts` | REQUIRED | |
| Winnux theme package | REQUIRED (to be added) | Ships theme under `/usr/share/plymouth/themes/winnux/` |

---

## K. Virtual hardware convenience (Developer Preview image)

| Package | Class | Notes |
| --- | --- | --- |
| `qemu-guest-agent` | RECOMMENDED (DP) | Guest agent |
| `spice-vdagent` | RECOMMENDED (DP) | Clipboard/resolution when using SPICE |

These do not define product support levels for physical machines.

---

## L. Winnux-owned packages (to be added in implementation)

| Artifact | Class | Notes |
| --- | --- | --- |
| `winnux-release` metadata | REQUIRED | Already in minimal image |
| `winnux-desktop-settings` (name TBD) | REQUIRED | Panel layout, defaults, branding |
| `winnux-plymouth-theme` (name TBD) | REQUIRED | Splash |
| `winnux-welcome` | REQUIRED for 0.1 exit | Image integration is separate TODO section 3 |

---

## M. Explicit exclusions (default AMD/Intel DP image)

- SDDM as default greeter
- Plasma X11 session package as supported path
- LibreOffice RPM suite
- NVIDIA proprietary driver stack
- `nvidia-gpu-firmware` (default image)
- Snap backend for Discover
- RPM Fusion repositories
- Telemetry packages
- Games pack (KMahjongg, KMines, etc.) unless product explicitly adds later
- Fedora `plasma-welcome` as the primary first-run (Winnux Welcome is the product; avoid competing first-run UIs — EXCLUDE or disable autostart)

---

## N. Contract tests to add (implementation phase)

1. Every REQUIRED package name is present in the built image manifest.
2. Every EXCLUDED package name is absent.
3. `plasmalogin.service` unit exists; default target is `graphical.target` for desktop image tags.
4. Wayland session file provides Plasma Wayland; no enabled X11 Plasma session advertisement.
5. `winnux-qemu-smoke.target` is not the default target.
6. Headless smoke harness still disables network.
7. No secrets in image layers.

---

## O. Build pinning note

When implementing the Containerfile:

```text
# Conceptual only — not an executable build script
# FROM quay.io/fedora/fedora-bootc@sha256:<ADR0002-index>
# RUN dnf install -y --setopt=install_weak_deps=False <explicit package list> && dnf clean all
# Never: dnf update
```

Record resolved NEVRAs and repository metadata IDs in build evidence for reproducibility analysis.
