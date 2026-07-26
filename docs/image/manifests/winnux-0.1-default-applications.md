# Winnux 0.1 default application manifest (proposed)

- **Status:** Proposed product defaults for the Developer Preview image
- **Decision package:** [`docs/product/PHASE-5-DESKTOP-DECISIONS.md`](../../product/PHASE-5-DESKTOP-DECISIONS.md)
- **ADR:** [`docs/adr/0005-desktop-and-image-baseline.md`](../../adr/0005-desktop-and-image-baseline.md) (Proposed)
- **Scope reference:** [`docs/releases/VERSION-0.1-SCOPE.md`](../../releases/VERSION-0.1-SCOPE.md) §5

## Rules

1. Exactly **one default** is selected per 0.1 need.
2. **Working** may be claimed only after documented tests on a Winnux image.
3. Flatpak IDs listed under “Store recommendation” are curation hints for later store work; they are **not** owned by the parallel Flatpak ADR file set and do not install automatically unless a future decision says so.
4. Sandbox column: `host` means image RPM (same privilege model as the desktop); `flatpak` means user-installable sandbox app.

---

## Default matrix

| Need | Default application | ID / package | Source / provenance | Delivery | Sandbox | Permissions / data notes | Codec implications | Update path | Rollback behavior | Accessibility notes | Verification status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Web browser | Firefox | RPM `firefox` | Mozilla via Fedora; Fedora KDE default | Image RPM | host | Full user session; profile in home | Fedora free codecs + openh264 plugins as packaged; DRM/Widevine **unverified** | Atomic image update | Previous image restores previous Firefox RPM; profile in home survives | Keyboard UI mature upstream; Winnux untested | **Unverified on Winnux** |
| File manager | Dolphin | RPM `dolphin` | KDE Gear via Fedora | Image RPM | host | Full filesystem access per user ACLs | Thumbnails may pull free codecs (`ffmpegthumbs` if installed) | Atomic image | Home view settings survive | Keyboard navigation upstream; Winnux untested | **Unverified on Winnux** |
| PDF reader | Okular | RPM `okular` | KDE Gear via Fedora | Image RPM | host | Opens user-selected files | PDF JS/multimedia rare; no proprietary Adobe plugins | Atomic image | Home config survives | Screen reader support upstream-dependent | **Unverified on Winnux** |
| Image viewer | Gwenview | RPM `gwenview` | KDE Gear via Fedora | Image RPM | host | Opens user-selected images | Common formats via KDE image I/O | Atomic image | Home config survives | Basic viewer UX | **Unverified on Winnux** |
| Video player | Dragon Player | RPM `dragon` | KDE Gear via Fedora | Image RPM | host | Opens user-selected media | Depends on system free codecs; many commercial formats **unsupported** without extra codecs | Atomic image | Home config survives | Simple UI | **Unverified on Winnux** |
| Audio player | Elisa | RPM `elisa-player` | KDE Gear via Fedora | Image RPM | host | Music library scan needs folder access | Free codecs only in base | Atomic image | Library config in home survives | Reasonable keyboard UI | **Unverified on Winnux** |
| Simple text editor | KWrite | RPM `kwrite` | KDE Gear via Fedora | Image RPM | host | Local files | Text only | Atomic image | Home config survives | Good keyboard focus | **Unverified on Winnux** |
| Screenshot tool | Spectacle | RPM `spectacle` | KDE Plasma via Fedora | Image RPM | host | Screen capture portal/Wayland permissions | Image output formats only | Atomic image | Home config survives | Global shortcuts must be documented | **Unverified on Winnux** |
| Archive / ZIP tool | Ark | RPM `ark` | KDE Gear via Fedora | Image RPM | host | Full archive read/write in user locations | Compression formats from system libs | Atomic image | Home config survives | Standard dialogs | **Unverified on Winnux** |
| Graphical application installer | Plasma Discover | RPM `plasma-discover` + `plasma-discover-flatpak` + `flatpak` | KDE Plasma + Flatpak via Fedora | Image RPM infrastructure | host UI; apps it installs may be Flatpak | Discover runs as user; installs to user or system Flatpak locations per config | N/A for Discover itself | Discover/Flatpak app updates independent of ostree when Flatpak remote enabled; Discover RPM with image | System rollback does not remove user Flatpaks; image rollback restores Discover version | UI large-print via scaling | **Unverified on Winnux** |
| Office suite | *None in base image* | — | — | Deferred | — | — | — | — | — | — | **Explicit non-default** |

---

## MIME and panel pinning (proposed)

### Default pinned task-manager entries

1. Firefox  
2. Dolphin  
3. Plasma Discover  
4. Winnux Welcome (when integrated)

### Default MIME handlers (implementation intent)

| MIME / type | Handler |
| --- | --- |
| `text/html`, `x-scheme-handler/http(s)` | Firefox |
| `inode/directory` | Dolphin |
| `application/pdf` | Okular |
| `image/*` (common) | Gwenview |
| `video/*` (common) | Dragon |
| `audio/*` (common) | Elisa |
| `text/plain` | KWrite |
| `application/zip` and common archives | Ark |

Exact `.desktop` IDs must be asserted by contract tests once packages are installed in the image.

---

## Alternatives considered per need

### Web browser

| Option | Outcome |
| --- | --- |
| Firefox RPM | **Selected** |
| Firefox Flatpak `org.mozilla.firefox` | Strong sandbox; worse offline first-boot; optional later |
| Chromium / Chrome Flatpak | Familiarity; not default (licensing/integration) |
| GNOME Web | Rejected on Plasma image |

### File manager

| Option | Outcome |
| --- | --- |
| Dolphin | **Selected** |
| GNOME Files | Rejected |

### PDF

| Option | Outcome |
| --- | --- |
| Okular | **Selected** |
| Firefox built-in PDF | Secondary only |
| Evince | Rejected as default |

### Images

| Option | Outcome |
| --- | --- |
| Gwenview | **Selected** |
| gThumb / Eye of GNOME | Rejected |

### Video / audio

| Option | Outcome |
| --- | --- |
| Dragon + Elisa | **Selected** simple defaults |
| Haruna | Modern MPV frontend; optional later |
| VLC Flatpak `org.videolan.VLC` | Store recommendation after Flatpak works |
| Totem | Rejected |

### Text editor

| Option | Outcome |
| --- | --- |
| KWrite | **Selected** |
| Kate | More features, larger; power-user optional later |
| Gedit / GNOME Text Editor | Rejected |

### Screenshots

| Option | Outcome |
| --- | --- |
| Spectacle | **Selected** |
| Flameshot Flatpak | Optional later |

### Archives

| Option | Outcome |
| --- | --- |
| Ark | **Selected** |
| file-roller | Rejected as default |

### Graphical installer

| Option | Outcome |
| --- | --- |
| Plasma Discover + Flatpak backend | **Selected** for 0.1 exit gate |
| GNOME Software | Rejected |
| Terminal-only Flatpak | Fails 0.1 requirement |
| Full Winnux Store | Later product; not 0.1 |

### Office suite

| Option | Outcome |
| --- | --- |
| Omit from base image | **Selected** |
| LibreOffice RPM | ~381 MiB installed inventory; weakens size/repro focus |
| LibreOffice Flatpak `org.libreoffice.LibreOffice` | Preferred future optional path |
| OnlyOffice Flatpak | Future optional; format claims require tests |

---

## Security and privacy summary

| App | Telemetry default intent | Network | Notes |
| --- | --- | --- | --- |
| Firefox | Ship with Fedora packaging defaults; Winnux must **not** add telemetry; document first-run privacy checklist in Welcome later | Yes | Separate hardening pass possible after graphical boot works |
| Dolphin / Okular / Gwenview / Dragon / Elisa / KWrite / Spectacle / Ark | No Winnux telemetry | Only if user opens remote URLs/locations | |
| Discover / Flatpak | Talks to configured remotes when used | Yes when installing/updating | Remote trust policy is a separate decision |

No application in this manifest introduces a mandatory Winnux account.

---

## Image-size implications

| Item | Impact |
| --- | --- |
| Firefox RPM | Dominant application cost (~280 MiB app + langpacks on inventory host) |
| KDE Gear defaults | Moderate; shared with desktop |
| Omitting LibreOffice | Saves ~381 MiB installed vs host LibreOffice set |
| Flatpak runtimes | Not pre-seeded in this manifest except infrastructure; first app install downloads runtime |

---

## Store recommendations (not installed by default)

These are **not** 0.1 defaults. Listed so implementers do not invent conflicting guidance:

| Category | Flatpak ID (curation hint) | Relation to 0.1 |
| --- | --- | --- |
| Familiar video | `org.videolan.VLC` | Optional after Flatpak path works |
| Office | `org.libreoffice.LibreOffice` | Optional office path |
| Permissions UI | `com.github.tchx84.Flatseal` | Optional power-user |
| Alt browsers | `com.google.Chrome`, `com.brave.Browser` | Optional |

Curation catalogs on parallel branches may expand this list; this file remains the 0.1 **default** authority.

---

## Evidence required before “works” language

For each default application:

1. Launches from menu without terminal on Winnux image.  
2. Opens a representative file or URL for its role.  
3. Limitations documented (codecs, sandbox, network).  
4. Test environment recorded (QEMU device model or designated hardware).  

QEMU success is not physical hardware support.
