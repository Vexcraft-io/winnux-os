# Contributing to Winnux

Winnux är i tidig bootstrap. Börja med ett avgränsat issue eller en godkänd etappspecifikation.

## Arbetsflöde

1. Läs `README.md`, `AGENTS.md`, `ARCHITECTURE.md` och relevanta ADR:er.
2. Skapa en branch med godkänt prefix.
3. Gör en liten, sammanhängande förändring med tester och dokumentation.
4. Kör repositoryts dokumenterade kvalitetskontroller.
5. Öppna en pull request med risker, testbevis, rollbackplan och AI-redovisning.
6. Vänta på oberoende granskning för säkerhets- eller leveranskritiska ändringar.

## Pull requests

En PR ska inte dölja ej körda tester. Hårdvarupåståenden kräver enhet, testmiljö, resultat och datum. AI-assisterat arbete granskas enligt samma krav som annat arbete.

## Commitmeddelanden

Använd `typ(område): kort beskrivning`, exempelvis `docs(architecture): define repository boundaries`.

## Developer Preview

Kör images endast i QEMU eller på uttryckligt avsedd testhårdvara. Använd aldrig en utvecklingsinstallerare mot en disk med värdefull data.
