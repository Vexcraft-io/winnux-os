# Winnux Essentials — Curated Application Catalog

## Status

- **Type:** Curation input and design document
- **Decision basis:** [ADR 0003 — Flatpak and Flathub as the primary desktop application distribution model](../adr/0003-flatpak-flathub-app-distribution.md)

This catalog lists applications that Winnux recommends to former Windows
users, organized by category. It is **curation input for the future Winnux
Store**, not evidence that an application works on Winnux. An application's
status may be claimed as working only when supported by documented test
results on a Winnux image.

## Purpose

The catalog serves three goals:

1. give the Winnux project a concrete, reviewable list of the applications
   Windows users expect to find immediately,
2. provide input data for the future Winnux Store's curated categories and
   compatibility status,
3. define a minimum verification surface: the applications Winnux must
   actually test before claiming a working application environment.

## Compatibility status model

Each entry uses the status model from
[PRODUCT-BLUEPRINT.md §2 — Linux applications first]:

| Status | Meaning |
|--------|---------|
| **Linux version available** | A native Linux Flatpak exists on Flathub. |
| **Recommended Linux alternative** | No native version; a vetted Linux alternative is recommended. |
| **Works with documented limitations** | Runs but with known caveats that must be disclosed to the user. |
| **Does not work yet** | Known not to run; no current workaround. |
| **Requires a separate Windows environment** | Needs Winnux Bridge / a Windows environment; not a Linux application. |

Status entries marked **unverified** have not been tested on a Winnux image.
Status may be upgraded to **verified** only with documented test evidence.

## Categories

### Gaming

| Application | Flatpak ID | Status | Notes |
|-------------|------------|--------|-------|
| Steam | `com.valvesoftware.Steam` | Linux version available (unverified) | Primary game distribution; Proton integrated. Winnux Gaming will manage Steam/Proton compatibility. |
| Lutris | `net.lutris.Lutris` | Linux version available (unverified) | Game library manager for non-Steam games and launchers. |
| Heroic Games Launcher | `com.heroicgameslauncher.hgl` | Linux version available (unverified) | Epic and GOG games. |

### Music and audio

| Application | Flatpak ID | Status | Notes |
|-------------|------------|--------|-------|
| Spotify | `com.spotify.Client` | Linux version available (unverified) | Direct Flathub Flatpak. |
| VLC media player | `org.videolan.VLC` | Linux version available (unverified) | Audio and video; common Windows-familiar player. |

### Communication

| Application | Flatpak ID | Status | Notes |
|-------------|------------|--------|-------|
| Discord | `com.discordapp.Discord` | Linux version available (unverified) | |
| Telegram | `org.telegram.desktop` | Linux version available (unverified) | |
| Signal | `org.signal.Signal` | Linux version available (unverified) | |

### Web browsing

| Application | Flatpak ID | Status | Notes |
|-------------|------------|--------|-------|
| Firefox | `org.mozilla.firefox` | Linux version available (unverified) | Also a candidate for the 0.1 default browser (see VERSION-0.1-SCOPE §5). |
| Google Chrome | `com.google.Chrome` | Linux version available (unverified) | Familiar to many Windows users. |
| Brave | `com.brave.Browser` | Linux version available (unverified) | |

### Media and creation

| Application | Flatpak ID | Status | Notes |
|-------------|------------|--------|-------|
| OBS Studio | `com.obsproject.Studio` | Linux version available (unverified) | Streaming and recording. |
| Kdenlive | `org.kde.kdenlive` | Linux version available (unverified) | Video editing. |
| GIMP | `org.gimp.GIMP` | Linux version available (unverified) | Image editing. |
| Blender | `org.blenderfoundation.Blender` | Linux version available (unverified) | 3D creation. |

### Productivity and office

| Application | Flatpak ID | Status | Notes |
|-------------|------------|--------|-------|
| LibreOffice | `org.libreoffice.LibreOffice` | Linux version available (unverified) | Office suite candidate for 0.1 (see VERSION-0.1-SCOPE §5). |
| OnlyOffice | `org.onlyoffice.desktopeditors` | Linux version available (unverified) | Office suite; strong MS Office format compatibility. |
| Thunderbird | `org.mozilla.Thunderbird` | Linux version available (unverified) | Email client. |

### Utilities and tools

| Application | Flatpak ID | Status | Notes |
|-------------|------------|--------|-------|
| Flatseal | `com.github.tchx84.Flatseal` | Linux version available (unverified) | Flatpak permission manager; useful for power users. |
| Bottles | `com.usebottles.bottles` | Linux version available (unverified) | Windows application compatibility frontend; Winnux Bridge will integrate this concept later. |
| KeePassXC | `org.keepassxc.KeePassXC` | Linux version available (unverified) | Password manager. |

## Windows-familiar applications with no native Linux version

The following are commonly requested by Windows users but have no native
Linux Flatpak. Their status must be communicated honestly to the user per
the PRODUCT-BLUEPRINT status model.

| Application | Status | Recommendation |
|-------------|--------|----------------|
| Microsoft Office (desktop) | Requires a separate Windows environment | LibreOffice or OnlyOffice as recommended Linux alternative; Office 365 web in browser. |
| Adobe Photoshop | Requires a separate Windows environment | GIMP or Photopea (web) as recommended alternative; Winnux Bridge for Photoshop is a future, tested-only path. |
| Adobe Premiere | Requires a separate Windows environment | Kdenlive as recommended alternative. |
| Microsoft Outlook | Requires a separate Windows environment | Thunderbird or web mail. |

## Verification plan

Before any entry's status is upgraded from **unverified** to **verified**,
the following must be documented:

1. the application installs from Flathub on a Winnux image,
2. the application launches without terminal use,
3. core functionality is exercised (e.g. Steam logs in and lists the
   library, Spotify plays a track, Discord connects),
4. any sandboxing or permission caveats are recorded,
5. the test is run in QEMU or on designated test hardware, and the
   environment is documented.

Verified results are recorded alongside the entry or in a linked test
report. QEMU results are not evidence of support on physical hardware.

## Maintenance

This catalog is a living document. Entries are added, updated, or
deprecated as:

- application status changes (new Linux version, broken Flatpak, etc.),
- test evidence is added or becomes stale,
- the Winnux product priorities evolve,
- the future Winnux Store requires additional curation metadata.

Changes to this catalog do not require an ADR, but material changes to the
distribution model (Flatpak/Flathub) or the compatibility status model do.