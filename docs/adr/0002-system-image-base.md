# ADR 0002: Fedora bootc som första systemimagegrund

- **Status:** Proposed
- **Datum:** 2026-07-25
- **Beslutsområde:** Systemimage för Winnux 0.1 Developer Preview

## Kontext

Winnux 0.1 ska bevisa en reproducerbar, atomiskt uppdaterbar och bootbar systemgrund för x86-64 med UEFI i QEMU/KVM. Roadmapen anger Fedora/bootc som planerad riktning, men arkitekturen kräver ett tracer-bullet-test innan den kan accepteras som produktionsgrund.

Den första imagevertikalen får inte innehålla en installerare, partitionera diskar, skriva till Windowsvolymer eller beskrivas som bootbar innan en verklig QEMU-boot har verifierats.

## Föreslaget beslut

Använd Fedora 44 bootc för den första isolerade imagevertikalen, låst till:

`quay.io/fedora/fedora-bootc@sha256:19a98766eb2c6ecc30aafd2d8fe1e0ae3b05f6030dca9d9c063a10df26792820`

Den låsta digesten är ett OCI-index. Registryinspektion den 2026-07-25 valde amd64-manifestet `sha256:2162e41f1678b7ed289135354be661c3ef96712fcf6ff82a6e41682888dd6c7c` och visade Fedora-imageversion `44.20260725.0`, bootc `1.16.4` och kernelpaket `7.1.4-204.fc44.x86_64`. Dessa observationer är inventering, inte ett separat beslut om Winnux slutliga kernelbaseline.

Den initiala Winnux-identiteten lagras i `/usr/lib/winnux-release` och OCI-labels. Fedora `/usr/lib/os-release` lämnas oförändrad under tracer-bullet-fasen för att inte riskera DNF:s releaseidentifiering eller felaktigt antyda att en komplett distribution redan finns.

Standardlabeln `org.opencontainers.image.base.digest` anger det valda amd64-manifestet som delar baslagren. Den separata Winnux-labeln `org.winnux.base.digest` anger OCI-indexdigesten som användes som låst build-input.

Imagebygget ska:

- använda digest, aldrig flytande tagg,
- välja `linux/amd64` explicit vid bygget,
- undvika generellt `dnf update` eller `dnf upgrade`,
- köra `bootc container lint`,
- kunna verifieras som vanlig OCI-container,
- tydligt märkas Developer Preview,
- sakna installerar- och diskoperationslogik.

## Alternativ

### Fedora Atomic Desktop som direkt bas

Ger mer färdig KDE-funktion men gör första felsökningen och reproducerbarhetsanalysen större. Avvisas för den minimala tracer bullet-en.

### Egen image från scratch

Ger maximal kontroll men kräver att projektet omedelbart äger kernel-, bootloader-, initramfs- och paketkompositionskedjan. Avvisas tills bootc-flödet är verifierat.

### Traditionell ISO-/paketbaserad image

Är välkänt men motsvarar inte den beslutade atomiska update-/rollbackmodellen. Avvisas som primär 0.1-grund.

## Konsekvenser

### Positiva

- OCI-verktyg kan användas för byggning och transport.
- Basen kan låsas med digest.
- bootc tillhandahåller en väg mot atomiska uppdateringar och rollback.
- Den minimala vertikalen kan byggas rootless utan verkliga diskoperationer.

### Negativa och risker

- En digestlåst bas räcker inte ensam för full reproducerbarhet när senare DNF-paket läggs till från föränderliga repositories.
- Fedora 44 har en begränsad supportperiod och kräver ett senare releasekadensbeslut.
- Containerlint bevisar inte UEFI-boot, grafisk inloggning, update eller rollback.
- En framtida ändring av `os-release` måste testas mot DNF, bootc och supportverktyg.

## Säkerhets- och dataskyddspåverkan

Denna vertikal bygger endast en OCI-image. Den kör inte `bootc install`, partitioneringsverktyg eller skrivning till blockenheter. Framtida QEMU-installationstester får endast använda uttryckligt skapade virtuella testdiskar.

## Underhåll

Basdigest, observerad Fedora-imageversion och verifieringsresultat ska uppdateras tillsammans. Ett basbyte kräver ny lint, metadataanalys och QEMU-verifiering. Winnux kernelbaseline beslutas separat och får inte härledas enbart från den kernel som råkar finnas i denna Fedora-build.

## Verifieringsstatus

Före eventuell statusändring till Accepted krävs minst:

1. rootless OCI-build från den låsta basen,
2. godkänd statisk imagepolicy,
3. `bootc container lint`,
4. verifierad Winnux release-metadata,
5. automatisk x86-64 UEFI-boot i QEMU/KVM,
6. dokumenterade bootloggar och begränsningar.

Vid detta ADR:s skapande är OCI-basens lint verifierad, men **ingen QEMU-boot**, grafisk inloggning, update eller rollback har genomförts för Winnux-imagen.

Två rootless `--no-cache`-byggen för `linux/amd64` med fast epoch verifierades den 2026-07-25. De gav identiskt image-ID `281e6a3a2160c0c5a74526d1ca9fe37c05b2b304e033465b539aecf31a057f24`, identiska RootFS-lager och identisk created-metadata. Detta bevis gäller den minimala vertikalen utan extra DNF-paket; reproducerbarheten måste mätas om när paket eller fler artefakter läggs till.
