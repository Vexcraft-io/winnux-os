# Winnux Brand Asset Inventory

## Status

Resurserna är Winnux visuella utgångspunkt och kommer från `pics/Winnux-Brand-Assets` i det ursprungliga lokala projektträdet. Oförändrade kopior är importerade under `assets/brand/` i detta repository.

Projektägaren har bekräftat ägarskap och godkänt användning inom Winnux. Källans README beskriver samtidigt grafiken som ett första designkoncept och kräver varumärkes- och likhetskontroll före offentlig eller kommersiell lansering. Inventeringen innebär därför inte juridiskt lanseringsgodkännande. Se även [`assets/brand/ASSET-POLICY.md`](../../assets/brand/ASSET-POLICY.md).

## Inventerade resurser

| Resurs | Dimension/format | Avsedd användning | SHA-256 |
|---|---:|---|---|
| `winnux-logo-primary.png` | 1448×1086 PNG RGB | Primär logotyp och ordmärke | `fce63cb592b49e8c9b66a4ce26e6bd2ff949dbe3f56a27db584088c37b45b6c8` |
| `winnux-favicon-master-1024.png` | 1024×1024 PNG RGBA | Master för faviconexport | `ac387c516e405e5696a5629684e813cd955991b76bc288c7ff2a522344c16814` |
| `winnux-favicon-16x16.png` | 16×16 PNG RGBA | Webbläsarikon | `02003417a0a4e45258f489cfde9843c1a8448df5d477b9aeb1b7581f47d336cc` |
| `winnux-favicon-32x32.png` | 32×32 PNG RGBA | Webbläsarikon | `1cee89ea5d67caa78b40d2c0ab53911a1f72f1c19a64a0a8f7b0084b693022f0` |
| `winnux-favicon-48x48.png` | 48×48 PNG RGBA | Webbläsar-/systemikon | `ba06b0281cb72eeb699bcb7b642f17f683aded13d256b33a319210cdcc4db658` |
| `winnux-favicon-180x180.png` | 180×180 PNG RGBA | Apple Touch Icon | `f5abf5a2d154bd13208bae251c1981937ba47ebfa63c673b90223380e2b3a2f8` |
| `winnux-favicon-192x192.png` | 192×192 PNG RGBA | PWA-/webbappsikon | `899bb1feb7576fb0e5b02c033f22922e4c5f4ab15cfe9ac3e75fe69ecc373b56` |
| `winnux-favicon-512x512.png` | 512×512 PNG RGBA | PWA-/webbappsikon | `48b654716b6cfcb655c5885737c1b40ae973dfb7a6067d5eabff5e1f87854386` |
| `favicon.ico` | ICO med flera storlekar | Klassisk webb-favicon | `722d4cf1ab58116dcce9617efceeb6be84fac59afb2857be8bce29e580b5213c` |
| `winnux-os-app-icon-64x64.png` | 64×64 PNG RGBA | Liten system-/appikon | `1a943a73afdc125e90cb97e2becd25eb7511670d34b3021643b53254fe17d548` |
| `winnux-os-app-icon-128x128.png` | 128×128 PNG RGBA | System-/appikon | `357b3cb117fd6a1f6a4f23d94a64d803562c3b400580f324519386dea20c38b5` |
| `winnux-os-app-icon-256x256.png` | 256×256 PNG RGBA | System-/appikon | `de9b67f4b84ddffb2e0d0516d8e97174a6491382fd12189f22b5e487bcd04cc7` |
| `winnux-os-app-icon-512x512.png` | 512×512 PNG RGBA | Högupplöst appikon | `89b2427bb06ac7a4ed3a0d3fe3ce8abf0d171c89be23c48103425e4b6d585fd0` |
| `winnux-os-app-icon-1024.png` | 1024×1024 PNG RGBA | Appikonmaster | `e639d15eb94bc7a7f0acfee7392ab6e2eb3f805518caac05f832a855786ddcb8` |
| `winnux-bios-boot-splash-16x9.png` | 1672×941 PNG RGB | Mörk boot-/firmwaresplash | `335ee8de4fe49e2ea6360ca628e3770e2c76b02016cdbb0da6d4340131d6a690` |

## Repositorystruktur

De importerade filerna är kategoriserade under:

```text
assets/brand/logo/
assets/brand/icons/
assets/brand/web/
assets/brand/boot/
```

Masterfiler ska bevaras utan omskalning. Genererade storlekar ska kunna återskapas från dokumenterad källa och verktygsversion.

## Avsedda integrationsytor

1. README och projektdokumentation.
2. Winnux webbplats, favicon och framtida PWA-metadata.
3. Winnux Welcome och andra egna applikationer.
4. Skrivbordsmeny, systeminformation och paketmetadata.
5. Boot splash först efter verifiering i QEMU och på avsedd testhårdvara.
6. Installerare och recoverymiljö först när de har separata testbevis.

## Krav före offentlig release

- genomför namn-, varumärkes- och likhetskontroll,
- fastställ slutlig återanvändningspolicy för Winnux egna visuella resurser,
- kontrollera läsbarhet på ljus och mörk bakgrund,
- kontrollera kontrast och tillgänglighet,
- skapa vektororiginal där det krävs för skalbar användning,
- dokumentera färgpalett, frizon och minsta storlek,
- verifiera att importerade filer matchar inventerade kontrollsummor.

## Förbjudet

- ersätt inte identiteten med AI-genererad grafik utan produktbeslut,
- ändra inte masterfiler destruktivt,
- påstå inte att boot-splash är firmware- eller Secure Boot-verifierad,
- beskriv inte resurserna som lanseringsgodkända innan varumärkes-/likhetskontrollen är dokumenterad.
