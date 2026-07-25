# Winnux 0.1 Developer Preview Scope

## Status

- **Beslut:** Godkänd produktomfattning
- **Releaseklass:** Developer Preview
- **Primärt mål:** x86-64 med UEFI i QEMU/KVM
- **Primära språk:** engelska och svenska

Detta dokument anger vad Winnux 0.1 ska innehålla, vad som uttryckligen ligger utanför versionen och vilka testbevis som krävs. En punkt är inte färdig enbart för att kod eller en skärm finns; relevant verifiering måste också passera.

## Syfte

Winnux 0.1 ska bevisa att projektets tekniska och användarorienterade grund fungerar tillsammans:

- reproducerbar och bootbar systemimage,
- grafiskt Winnux-skrivbord,
- lokaliserad första start,
- grundläggande programmiljö,
- atomisk uppdatering och rollback,
- automatiska QEMU-testbevis.

Versionen är inte avsedd att ersätta Windows på en vanlig användares huvuddator.

## Releasebegränsningar

Winnux 0.1 är:

- en osignerad utvecklingsversion,
- avsedd för QEMU/KVM och uttryckligt avsedd testhårdvara,
- inte stable eller produktionsklar,
- inte certifierad för någon fysisk konsumentdator,
- inte godkänd för automatisk hantering av verkliga diskar eller Windowspartitioner.

Alla gränssnitt ska visa Developer Preview-status och kända begränsningar tydligt.

## Ingår i 0.1

### 1. Bootbar systemgrund

- Fedora-/bootc-baserad systemimage efter separat accepterat ADR,
- fastlåsta bas- och komponentversioner,
- x86-64 och UEFI som första mål,
- automatisk boot i QEMU/KVM,
- KDE Plasma på Wayland,
- grafisk inloggning och startat skrivbord,
- Winnux logotyp, systemikon och testad boot-splash,
- sparade bygg-, boot- och smoke-testloggar.

Ingen image eller komponent får beskrivas som fungerande innan motsvarande test har körts och dokumenterats.

### 2. Winnux standardskrivbord

- en panel längst ned,
- Winnux-meny och sökning till vänster,
- fästa program och öppna fönster i panelen,
- nätverk, ljud, batteri, notifieringar och klocka till höger,
- egen Winnux-identitet utan att kopiera Microsofts visuella design,
- avancerade Linuxfunktioner tillgängliga utan att dominera standardupplevelsen.

### 3. Språk och region från första starten

- engelska som tekniskt källspråk,
- fullständig svensk översättning för Winnux egna 0.1-ytor,
- grafiskt språkval utan internetkrav,
- språkbyte och kontrollerad fallback till engelska,
- separata och begripliga val för språk, region och tangentbord,
- lokaliserade datum, tider, siffror och måttenheter,
- korrekt stöd för pluralformer,
- arkitektur för höger-till-vänster-layout,
- ett automatiskt testspråk som förlänger texter och avslöjar layoutfel,
- automatisk kontroll mot oöversättbara hårdkodade UI-strängar.

Språk ska visas med sina egna namn och inte representeras av nationsflaggor. Ett språk får endast beskrivas som officiellt stött när den aktuella releasens översättning och layout har granskats.

### 4. Winnux Welcome 0.1

Den första fungerande versionen ska omfatta:

- Winnux-identitet,
- val av språk och region,
- tydlig presentation av Winnux,
- synlig Developer Preview-varning,
- lokala integritetsval,
- dokumenterad hjälp,
- tydlig information om funktioner som ännu inte är verifierade.

Knappar eller statusindikatorer för ej implementerade funktioner får inte framställas som fungerande.

### 5. Grundläggande programmiljö

Den färdiga 0.1-imagen ska ha en enda tydlig standardlösning för:

- webbläsning,
- filhantering,
- PDF-läsning,
- bildvisning,
- video och ljud,
- enkel textredigering,
- skärmbilder,
- arkiv och ZIP-filer,
- grafisk programinstallation.

Kontorspaket får tas med när image-, dokumentformat- och uppdateringstester visar att det ryms inom 0.1 utan att försvaga exit gate. Exakta programval beslutas i ett separat beroende- och produktbeslut.

### 6. Atomisk uppdatering och rollback

- en testdeployment kan uppdateras atomiskt,
- föregående fungerande deployment bevaras,
- rollback kan initieras och verifieras i QEMU,
- personliga testfiler överlever uppdatering och rollback,
- misslyckad uppdatering ger begriplig status och dokumenterat recoveryflöde.

## Ingår inte i 0.1

- installation på en vanlig användares verkliga disk,
- automatisk partitionering,
- dual-boot mot en verklig Windowsinstallation,
- migrering av verkliga personliga filer,
- skrivning till verkliga Windows- eller BitLockerpartitioner,
- fullständig Winnux Switch Check,
- produktionslöften för Adobe, Microsoft Office, AutoCAD eller andra proprietära program,
- generell Windowsprogramkompatibilitet,
- fullständig spel- eller anti-cheatdatabas,
- NVIDIA-certifiering,
- Secure Boot- eller produktionssignering,
- stable-release eller rekommendation för daglig produktionsanvändning,
- bred fysisk hårdvarusupport,
- påstående om fullständig översättning till andra språk än de granskade 0.1-språken,
- obligatoriskt Winnux-konto, molnuppladdning eller telemetri.

Utelämnade funktioner får dokumenteras och designas, men ska inte visas som färdiga i imagen.

## Lokaliseringsmodell

Winnux egna QML-/Kirigami-applikationer använder KDE:s etablerade lokaliseringsverktyg och översättningskataloger. All användartext ska gå genom översättningssystemet. Datum, tid, siffror och pluraler ska använda lokaldata i stället för manuellt formaterade strängar.

KDE-, Qt- och Fedora-komponenternas befintliga översättningar återanvänds. Winnux får inte skapa egna dubbletter av upstreamtexter utan dokumenterat behov.

Efter 0.1 prioriteras fler språk efter tillgängliga mänskliga översättare, målgrupp och testkapacitet. Maskinöversättning kan vara arbetsunderlag men räknas inte som granskad releaseöversättning.

## Obligatorisk verifiering

Före 0.1-exit ska dokumenterade testkörningar visa att:

1. imagen byggs från fastlåsta indata,
2. imagen startar med UEFI i QEMU/KVM,
3. grafisk inloggning visas,
4. KDE-skrivbordet startar med beslutad standardlayout,
5. Winnux Welcome startar utan terminal,
6. engelska och svenska kan väljas och återställas,
7. fallback, pluralformer och förlängda teststrängar fungerar,
8. grundläggande QEMU-nätverk fungerar,
9. en atomisk testuppdatering kan installeras,
10. rollback återställer föregående deployment,
11. personliga testfiler överlever update och rollback,
12. inga credentials, privata nycklar eller produktionssigneringsdata finns i källor eller artefakter,
13. kända begränsningar och ej genomförda tester är dokumenterade.

Tester i QEMU är inte bevis för stöd på fysisk hårdvara.

## Exit gate

Winnux 0.1 är klart först när:

- alla obligatoriska verifieringar ovan har passerat,
- reproducerbarhetskravet är definierat och uppmätt,
- relevanta ADR:er är accepterade,
- säkerhets-, data- och rollbackrisker är dokumenterade,
- svenska och engelska 0.1-ytor har mänskligt granskats,
- en oberoende auditor har granskat leveransen,
- en människa har godkänt releasen,
- releasen publiceras och märks enbart som Developer Preview.
