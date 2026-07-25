# Winnux Welcome

`winnux-welcome` är den första körbara vertikalen för Winnux 0.1 Developer Preview. Den provar Qt 6, QML, Kirigami, KI18n/gettext och KConfig genom en grafisk språk- och regionsida.

## Implementerat i denna vertikal

- engelskt källspråk och svensk gettextkatalog,
- direkt byte mellan engelska och svenska utan omstart,
- kontrollerad engelsk fallback för ogiltig eller saknad locale,
- språk med egna namn och utan nationsflaggor,
- separata val för språk, land/region och tangentbordslayout,
- lokal persistens under användarens XDG-konfigurationskatalog,
- regional förhandsvisning av datum och tal,
- Winnux-identitet och tydlig Developer Preview-varning,
- RTL-mirroring i QML-arkitekturen,
- offscreen-tester och installerbar KDE-skrivbordspost.

## Säkerhetsgräns

Programmet är oprivilegierat. Det sparar endast sina egna lokala val i `winnux/winnux-welcome.conf`. Det ändrar inte systemets globala locale eller tangentbord, partitionerar inte diskar och utför ingen migrering, installation, telemetri eller molnsynkronisering.

Detta är inte bevis för att en Winnux-image, QEMU-boot, installerare, uppdatering eller rollback fungerar. De verifieras i senare leveranser enligt repositoryts release-scope.

## Reproducerbar byggning och test

Buildern använder den digestlåsta Fedora 44-basen i `containers/welcome-builder/Containerfile`.

```bash
podman build \
  --tag localhost/winnux-welcome-builder:fedora44 \
  --file containers/welcome-builder/Containerfile \
  .

podman run --rm --userns=keep-id \
  --volume "$PWD:/workspace:Z" \
  localhost/winnux-welcome-builder:fedora44 \
  bash -lc 'cmake -S . -B build/welcome -G Ninja && cmake --build build/welcome && ctest --test-dir build/welcome --output-on-failure'
```

Starttest utan användarinteraktion:

```bash
podman run --rm --userns=keep-id \
  --env QT_QPA_PLATFORM=offscreen \
  --env XDG_CONFIG_HOME=/tmp/winnux-config \
  --env XDG_CACHE_HOME=/tmp/winnux-cache \
  --volume "$PWD:/workspace:Z" \
  localhost/winnux-welcome-builder:fedora44 \
  build/welcome/apps/winnux-welcome/winnux-welcome --smoke-test
```

## Installationstest

CTest bygger ett isolerat installträd och verifierar binären, svensk MO-katalog, KDE-skrivbordspost och fyra godkända Winnux-ikoner. Ingen installation sker på värdsystemet under testet.
