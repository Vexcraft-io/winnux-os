# Winnux Brand Asset Inventory

## Status

The assets are Winnux's visual starting point and come from `pics/Winnux-Brand-Assets` in the original local project tree. Unmodified copies have been imported under `assets/brand/` in this repository.

The project owner has confirmed ownership and approved their use within Winnux. At the same time, the source README describes the graphics as an initial design concept and requires trademark and similarity checks before a public or commercial launch. This inventory therefore does not constitute legal launch approval. See also [`assets/brand/ASSET-POLICY.md`](../../assets/brand/ASSET-POLICY.md).

## Inventoried assets

| Asset | Dimensions/format | Intended use | SHA-256 |
|---|---:|---|---|
| `winnux-logo-primary.png` | 1448×1086 PNG RGB | Primary logo and wordmark | `fce63cb592b49e8c9b66a4ce26e6bd2ff949dbe3f56a27db584088c37b45b6c8` |
| `winnux-favicon-master-1024.png` | 1024×1024 PNG RGBA | Master for favicon export | `ac387c516e405e5696a5629684e813cd955991b76bc288c7ff2a522344c16814` |
| `winnux-favicon-16x16.png` | 16×16 PNG RGBA | Browser icon | `02003417a0a4e45258f489cfde9843c1a8448df5d477b9aeb1b7581f47d336cc` |
| `winnux-favicon-32x32.png` | 32×32 PNG RGBA | Browser icon | `1cee89ea5d67caa78b40d2c0ab53911a1f72f1c19a64a0a8f7b0084b693022f0` |
| `winnux-favicon-48x48.png` | 48×48 PNG RGBA | Browser/system icon | `ba06b0281cb72eeb699bcb7b642f17f683aded13d256b33a319210cdcc4db658` |
| `winnux-favicon-180x180.png` | 180×180 PNG RGBA | Apple Touch Icon | `f5abf5a2d154bd13208bae251c1981937ba47ebfa63c673b90223380e2b3a2f8` |
| `winnux-favicon-192x192.png` | 192×192 PNG RGBA | PWA/web app icon | `899bb1feb7576fb0e5b02c033f22922e4c5f4ab15cfe9ac3e75fe69ecc373b56` |
| `winnux-favicon-512x512.png` | 512×512 PNG RGBA | PWA/web app icon | `48b654716b6cfcb655c5885737c1b40ae973dfb7a6067d5eabff5e1f87854386` |
| `favicon.ico` | Multi-size ICO | Classic web favicon | `722d4cf1ab58116dcce9617efceeb6be84fac59afb2857be8bce29e580b5213c` |
| `winnux-os-app-icon-64x64.png` | 64×64 PNG RGBA | Small system/app icon | `1a943a73afdc125e90cb97e2becd25eb7511670d34b3021643b53254fe17d548` |
| `winnux-os-app-icon-128x128.png` | 128×128 PNG RGBA | System/app icon | `357b3cb117fd6a1f6a4f23d94a64d803562c3b400580f324519386dea20c38b5` |
| `winnux-os-app-icon-256x256.png` | 256×256 PNG RGBA | System/app icon | `de9b67f4b84ddffb2e0d0516d8e97174a6491382fd12189f22b5e487bcd04cc7` |
| `winnux-os-app-icon-512x512.png` | 512×512 PNG RGBA | High-resolution app icon | `89b2427bb06ac7a4ed3a0d3fe3ce8abf0d171c89be23c48103425e4b6d585fd0` |
| `winnux-os-app-icon-1024.png` | 1024×1024 PNG RGBA | App icon master | `e639d15eb94bc7a7f0acfee7392ab6e2eb3f805518caac05f832a855786ddcb8` |
| `winnux-bios-boot-splash-16x9.png` | 1672×941 PNG RGB | Dark boot/firmware splash | `335ee8de4fe49e2ea6360ca628e3770e2c76b02016cdbb0da6d4340131d6a690` |

## Repository structure

The imported files are categorized under:

```text
assets/brand/logo/
assets/brand/icons/
assets/brand/web/
assets/brand/boot/
```

Master files must be preserved without rescaling. Generated sizes must be reproducible from a documented source and tool version.

## Intended integration surfaces

1. README and project documentation.
2. Winnux website, favicon, and future PWA metadata.
3. Winnux Welcome and other first-party applications.
4. Desktop menu, system information, and package metadata.
5. Boot splash only after verification in QEMU and on the intended test hardware.
6. Installer and recovery environment only when they have separate test evidence.

## Requirements before public release

- perform name, trademark, and similarity checks,
- establish the final reuse policy for Winnux's own visual assets,
- check legibility on light and dark backgrounds,
- check contrast and accessibility,
- create vector originals where required for scalable use,
- document the color palette, clear space, and minimum size,
- verify that imported files match the inventoried checksums.

## Prohibited

- do not replace the identity with AI-generated graphics without a product decision,
- do not modify master files destructively,
- do not claim that the boot splash is firmware- or Secure Boot-verified,
- do not describe the assets as approved for launch before the trademark/similarity check is documented.
