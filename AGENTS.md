# Winnux Project Instructions

## Syfte och omfattning

Winnux ska göra övergången från Windows till Linux trygg och begriplig utan att riskera användarens filer. Detta repository innehåller systemimage, paket, policyer, tjänster, tester och dokumentation. Kernelarbete hör hemma i `winnux-kernel`; agentdistributioner hör hemma i `winnux-agent-fleet`.

## Prioriteringsordning

1. Dataskydd och återställning.
2. Stabilitet och säkerhet.
3. Hårdvarukompatibilitet.
4. Begriplig användarupplevelse utan terminalkrav.
5. Kompatibilitet och nya funktioner.

Verifierade fakta, slutsatser och antaganden ska märkas tydligt. Påstå inte att en image, drivrutin, enhet eller applikation fungerar utan dokumenterat testresultat.

## Repository- och Gitregler

- Arbeta på en separat branch; ändra aldrig `main` direkt efter repositoryts initiala bootstrap.
- Tillåtna branchprefix: `feature/`, `fix/`, `docs/`, `test/`, `security/`, `release/`.
- En branch per etapp eller sammanhängande leverans, inte en branch per liten funktion.
- En pull request ska lösa ett tydligt avgränsat problem.
- Blanda inte refaktorering och beteendeförändring utan uttrycklig motivering.
- Force-pusha inte delade branches.
- Skaparen av en pull request får inte ensam godkänna och slå samman den.
- Kernel-, installer-, boot-, lagrings-, uppdaterings- och säkerhetskritiska ändringar kräver mänskligt godkännande.

Commitmeddelanden använder `typ(område): kort beskrivning` med typerna `feat`, `fix`, `docs`, `test`, `refactor`, `build`, `ci`, `security` eller `revert`.

## Arkitekturregler

- Produktionskärnan baseras på en fastlåst signerad stable- eller LTS-tag. Mainline används bara i en separat testkanal.
- Använd Rust för nya privilegierade systemtjänster när det är praktiskt.
- Använd QML och Kirigami för Winnux KDE-applikationer.
- Använd dokumenterade D-Bus-gränssnitt mellan UI och systemtjänster.
- Använd Polkit för privilegierade användaråtgärder.
- Validera all extern indata och använd fail-closed för säkerhetsbeslut.
- Lägg inte komplex eller säkerhetskritisk affärslogik i shellscript när en testbar implementation är rimlig.
- Shellscript använder strikt felläge (`set -euo pipefail`) när verktygskompatibiliteten tillåter det.
- Alla releaser ska ha en dokumenterad och testad rollbackväg.
- Nya publika gränssnitt ska dokumenteras.

## Förbjudna åtgärder

Agenter får aldrig självständigt:

- partitionera eller radera verkliga diskar,
- signera eller publicera en produktionsrelease,
- använda release- eller Secure Boot-nycklar,
- ändra DNS, donationskonton, integritetspolicy eller licenser,
- aktivera telemetri,
- rotera eller skriva ut hemligheter,
- köra okänd kod med produktionshemligheter,
- slå samman sina egna pull requests.

Destruktiva disk- och installerartester körs endast i uttryckligt isolerade virtuella diskar eller avsedd fysisk testmiljö.

## Kernel- och hårdvaruregler

- Importerad upstreamhistorik får aldrig omskrivas.
- Varje downstreampatch är separat, dokumenterad och länkad till ett Winnux-issue.
- Patchen anger kernelversioner, berörd hårdvara, reproduceringssteg och regressionstest.
- Status är `pending`, `submitted-upstream`, `accepted-upstream` eller `downstream-only`.
- Ta bort patchen när motsvarande fix finns i använd stable-version.
- Experimentella kernelalternativ aktiveras inte i stable-imagen utan ADR och testbevis.

Hårdvarustatus är exakt en av: `certified`, `supported`, `limited`, `experimental`, `unsupported`, `unknown`. `certified` kräver fysisk testning av relevanta funktioner.

Grafiktestning omfattar minst boot, grafisk inloggning, OpenGL, Vulkan, videodekodning, suspend/resume, flera skärmar, uppdatering, rollback och Secure Boot där det stöds.

## Tester och evidens

Före pull request:

- kör formattering och statisk analys,
- kör relevanta enhets- och integrationstester,
- bygg berörd image eller paketleverans,
- lägg till regressionstest för buggrättningar när det är praktiskt,
- dokumentera tester som inte kunde köras.

Ändringar i kernel, boot, diskhantering, installerare, NVIDIA-moduler eller uppdateringssystem kräver dessutom QEMU/VM-test eller avsedd fysisk testmiljö. Simulerat eller antaget testresultat får aldrig rapporteras som utfört.

## Säkerhet och hemligheter

- Läs inte `.env`, privata nycklar eller credential stores utan uttryckligt behov och godkännande.
- Lägg aldrig API-nycklar, tokens, lösenord, certifikat eller personuppgifter i loggar, issues, commits eller pull requests.
- Release- och Secure Boot-nycklar ska vara offline eller hårdvaruskyddade och är inte tillgängliga för agentprofiler.
- Kör secret scanning på den exakta staged diffen före push.
- Rapportera sårbarheter enligt `SECURITY.md` och publicera inte exploateringsdetaljer före samordnad disclosure.

## Dokumentation och ADR

Betydande arkitekturbeslut dokumenteras under `docs/adr/` med kontext, beslut, alternativ, konsekvenser, säkerhets-/underhållspåverkan och status. README, tester och användardokumentation uppdateras tillsammans med beteendeförändringar.

## Pull request-mall

Varje PR beskriver: problem, lösning, berörda komponenter, risker, utförda/ej utförda tester, testad hårdvara, rollbackplan, upstreamstatus och AI-användning.

## Definition of Done

Arbetet är klart först när implementation eller dokumentation är färdig, relevanta tester passerar, säkerhets- och datarisker är bedömda, dokumentationen är uppdaterad, staged innehåll är fritt från hemligheter och kända begränsningar är dokumenterade.

## Hermes-kontext

Hermes 0.19.x laddar `AGENTS.md` från den aktuella arbetskatalogen. Starta därför Winnux-profiler från repositoryts rot. Om en profil avsiktligt startas i en underkatalog ska den katalogen ha en egen komplett `AGENTS.md`; anta inte automatiskt arv från rootfilen.
