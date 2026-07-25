# Winnux Roadmap

Roadmapen beskriver ordning, inte utlovade datum. Varje etapp kräver dokumenterad exit gate.

## Etapp 1 — styrning och agentmiljö

- repositorygränser och rootinstruktioner,
- fem kärnprofiler: lead, kernel, image, QA och auditor,
- OAuth-baserad modellåtkomst utan incheckade credentials,
- branch protection och PR-mall efter första bootstrap,
- isolerings- och behörighetsplan.

**Exit gate:** profiler kan installeras och valideras lokalt; inga hemligheter finns i repositories; skyddade grenar och mänskligt godkännande är konfigurerade.

## Etapp 2 — minimal bootbar Developer Preview

- välj och lås stable/LTS-kärna,
- reproducerbar kernelkonfiguration,
- minimal bootc-systemimage,
- automatisk QEMU-boot och smoke test,
- KDE Plasma, Mesa och firmware,
- AMD/Intel-variant,
- NVIDIA open-variant,
- verifierad rollback.

**Exit gate:** en osignerad image byggs reproducerbart, startar i QEMU och kan rullas tillbaka. Den publiceras endast som Developer Preview.

## Etapp 3 — produktupplevelse

- Winnux Welcome, Hardware, Control, Migrate, Repair, Gaming och Store,
- kompatibilitetsdatabaser,
- live-hårdvarutest före installation,
- tillgänglighet och fullständig lokalisering,
- fysisk testpark.

**Exit gate:** en Windows-användare kan prova, installera, använda, uppdatera och återställa systemet utan terminalkunskap och utan att riskera filer i dokumenterade testscenarier.

## Stable readiness

Stable kräver dessutom signerad leveranskedja, SBOM/provenance, incidentprocess, bred fysisk hårdvaruevidens och mänskligt releasegodkännande. En fungerande QEMU-image är inte stable readiness.
