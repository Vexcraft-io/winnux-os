# Winnux minimal bootc image foundation

Detta är en tracer bullet för Winnux 0.1:s systemimage. Den är inte en komplett Linuxdistribution och har ännu inte verifierats som bootbar.

## Omfattning

Den aktuella vertikalen:

- bygger på en digestlåst Fedora 44 bootc-image,
- lägger till maskinläsbar Winnux Developer Preview-metadata,
- behåller Fedora `os-release` oförändrad,
- kör `bootc container lint`,
- installerar inga ytterligare paket,
- innehåller ingen installerare eller diskhantering.

## Bygg och verifiera

Från repositoryroten:

```bash
scripts/build-base-image.sh
```

Scriptet bygger `localhost/winnux-base:0.1-dev` explicit för `linux/amd64` med `--pull=never` och kör både statiska kontraktstester och runtime-verifiering. Den exakt digestlåsta basimagen måste därför redan finnas i den lokala Podman-lagringen; scriptet avbryter annars med ett explicit pull-kommando.

För en ren tvåbyggnadsjämförelse:

```bash
scripts/check-image-reproducibility.sh
```

Byggscriptet använder fast epoch och omskrivna lagertimestamps. Kontrollscriptet avvisar identiska användarreferenser och sparar en separat inspektionssnapshot omedelbart efter varje bygge. Snapshots måste ha identiskt image-ID, identiska RootFS-lager och identisk created-metadata.

## Ärligt ej verifierat

- ingen QEMU/KVM-boot,
- ingen UEFI-verifiering,
- ingen KDE Plasma eller grafisk inloggning,
- ingen Winnux Welcome i imagen,
- ingen update eller rollback,
- ingen fysisk hårdvara,
- inga installerar- eller diskoperationer.

Det föreslagna arkitekturbeslutet finns i [`docs/adr/0002-system-image-base.md`](../../docs/adr/0002-system-image-base.md).
