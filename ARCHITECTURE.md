# Winnux Architecture

## Status

Detta dokument beskriver målarkitekturen för den första Developer Preview. En komponent är inte produktionsgodkänd förrän dess ADR, build och testbevis är klara.

## Lager

1. **Kernel** — fastlåst stable/LTS-bas, Winnux-konfiguration och minsta möjliga patchkö i `winnux-kernel`.
2. **Systemimage** — Fedora/bootc-baserad, reproducerbar och atomiskt uppdaterbar image i detta repository.
3. **Hårdvaruvarianter** — AMD/Intel, NVIDIA open, framtida legacyvariant och recovery; gemensam bas ska maximeras.
4. **Desktop** — KDE Plasma/Wayland samt Winnux-applikationer byggda med QML/Kirigami.
5. **Systemtjänster** — små testbara Rusttjänster med dokumenterade D-Bus-gränssnitt och Polkit-policyer.
6. **Data** — versionshanterad hårdvaru- och kompatibilitetsinformation med källa, testdatum och stödnivå.
7. **Leverans** — CI bygger osignerade kandidater; betrodd separat releaseprocess producerar signerade artefakter.

## Uppdatering och rollback

Systemuppdateringar ska vara atomiska. En misslyckad uppdatering får inte skriva sönder föregående startbara deployment. Bootval, health check och rollback ska testas i QEMU innan fysisk testning.

## Säkerhetsgränser

Agent- och CI-miljöer saknar produktions-, release- och Secure Boot-nycklar. Obetrodd kod byggs separat från signerande miljö. UI kör utan privilegier; privilegierade åtgärder går genom smala D-Bus-API:er och Polkit.

## Repositorygränser

- Kernelkällor och patchkö: `winnux-kernel`.
- OS-komposition och images: `winnux-os`.
- Agentprofiler och orkestrering: `winnux-agent-fleet`.
- Desktop, installerare, databas och infrastruktur delas ut först när stabila gränssnitt finns; undvik för tidig repositorysplittring.

## Öppna beslut

Följande kräver ADR och tracer-bullet-test:

- exakt Fedora/bootc-bas och releasekadens,
- vald stable/LTS-kernelversion,
- imageverktyg och reproducerbarhetskrav,
- partitionerings- och recoverydesign,
- NVIDIA-variantstrategi,
- Secure Boot- och signerande pipeline,
- telemetripolicy (standard är ingen telemetri).
