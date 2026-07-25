# Winnux Governance

## Roller

- **Projektägare** fastställer produktmål, varumärke och releasebeslut.
- **Maintainers** granskar och integrerar arbete inom sina områden.
- **Säkerhetsansvarig** hanterar privata sårbarhetsrapporter och releasegrindar.
- **Releaseansvarig människa** godkänner, signerar och publicerar releaser.
- **AI-agenter** kan planera, implementera, testa och granska inom givna behörigheter men äger inga releasebeslut.

## Beslut

Betydande, långlivade eller svåråterkalleliga tekniska beslut kräver ADR. Säkerhets-, integritets-, licens-, telemetri- och diskhanteringsbeslut kräver uttryckligt mänskligt godkännande.

## Separation of duties

Den som implementerar en kritisk ändring ska inte vara enda granskare. Agenten som skapar en PR får inte själv slå samman den. Release- och signeringsmiljö är separerad från vanliga utvecklings- och CI-miljöer.

## Öppenhet

Kända begränsningar, ej körda tester och kompatibilitetsproblem dokumenteras. Releasepress motiverar aldrig att testfel eller datarisker döljs.
