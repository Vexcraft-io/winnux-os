# Winnux

<p align="center">
  <img src="assets/brand/logo/winnux-logo-primary.png" alt="Winnux" width="420">
</p>

**Den enklaste och tryggaste vägen från Windows till Linux.**

Winnux är en Linuxdistribution för människor som vill lämna Windows utan att behöva bli Linuxadministratörer. Projektet fokuserar på hårdvarukompatibilitet, Windows-migrering, gaming, begripliga systeminställningar och säkra, återställningsbara uppdateringar.

Webbplats: [winnux.org](https://winnux.org)

## Projektstatus

Winnux befinner sig i tidig utveckling och rekommenderas ännu inte för produktionsanvändning.

Utvecklingsimages kan innehålla allvarliga fel. Testa endast i en virtuell maskin eller på separat testhårdvara och säkerhetskopiera alltid viktiga data.

Den godkända omfattningen och de uttryckliga begränsningarna för den första versionen finns i [Winnux 0.1 Developer Preview Scope](docs/releases/VERSION-0.1-SCOPE.md).

## Produktmål

Winnux ska göra det möjligt att utan terminalkunskaper:

- testa hårdvarukompatibilitet före installation,
- installera bredvid eller i stället för Windows,
- migrera dokument och vanliga användarinställningar,
- välja rätt grafikdrivrutin,
- installera program genom en gemensam appbutik,
- köra verifierade Windowsprogram genom Winnux Bridge,
- hantera Steam och Proton genom Winnux Gaming,
- uppdatera systemet atomiskt,
- återställa föregående fungerande systemversion,
- diagnostisera och reparera vanliga problem.

## Teknisk grund

Den planerade plattformen omfattar:

- en fastlåst stable- eller LTS-kärna från [`Vexcraft-io/winnux-kernel`](https://github.com/Vexcraft-io/winnux-kernel),
- Fedora- och bootc-baserade systemimages,
- KDE Plasma och Wayland,
- Flatpak för skrivbordsapplikationer,
- Mesa för AMD- och Intelgrafik,
- separata images för lämpliga NVIDIA-drivrutiner,
- fwupd och LVFS för stödd firmware,
- Rustbaserade privilegierade systemtjänster,
- QML och Kirigami för Winnux egna skrivbordsprogram.

Arkitekturen är planerad och ska verifieras genom reproducerbara builds och QEMU-test innan den betraktas som beslutad produktionsgrund.

## Winnux-komponenter

- **Winnux Control** — gemensamma systeminställningar.
- **Winnux Hardware** — drivrutiner, firmware och hårdvarustatus.
- **Winnux Migrate** — migrering från Windows.
- **Winnux Bridge** — verifierade Windowsapplikationer.
- **Winnux Gaming** — Steam, Proton och spelkompatibilitet.
- **Winnux Store** — applikationsbutik.
- **Winnux Repair** — diagnostik och återställning.
- **[Winnux Welcome](apps/winnux-welcome/README.md)** — första körbara språk- och regionvertikalen för första uppstarten.

## Repositorykarta

- [`winnux-kernel`](https://github.com/Vexcraft-io/winnux-kernel) — kernel-upstream, konfiguration och patchhantering.
- [`winnux-os`](https://github.com/Vexcraft-io/winnux-os) — systemimage, paket, policyer och uppdateringar.
- [`winnux-agent-fleet`](https://github.com/Vexcraft-io/winnux-agent-fleet) — Hermes-profiler och agentorkestrering.
- Framtida repositories för desktop, installerare, hårdvarudata, kompatibilitetsdata, infrastruktur och webbplats skapas när gränssnitten är definierade.

## Utveckling

Läs före arbete:

1. [Winnux Product Blueprint](docs/product/PRODUCT-BLUEPRINT.md)
2. [Winnux 0.1 Developer Preview Scope](docs/releases/VERSION-0.1-SCOPE.md)
3. [AGENTS.md](AGENTS.md)
4. [ARCHITECTURE.md](ARCHITECTURE.md)
5. [CONTRIBUTING.md](CONTRIBUTING.md)
6. [SECURITY.md](SECURITY.md)
7. relevant ADR under `docs/adr/`

Den visuella utgångspunkten dokumenteras i [Winnux Brand Asset Inventory](docs/brand/ASSET-INVENTORY.md), och användningen regleras av [Winnux Visual Asset Policy](assets/brand/ASSET-POLICY.md). Projektägaren har godkänt användning inom Winnux, men formell varumärkes-/likhetskontroll och teknisk verifiering återstår före offentlig release.

Det första tekniska målet är en reproducerbar, osignerad Developer Preview som startar i QEMU. Det är inte samma sak som en publik stable-release.

## Hårdvarustöd

Stödnivåerna är **Certified**, **Supported**, **Limited**, **Experimental**, **Unsupported** och **Unknown**. Att en Linuxdrivrutin existerar innebär inte att hårdvaran är Winnux-certifierad. Certified kräver dokumenterade tester på fysisk hårdvara.

## AI-assisterad utveckling

AI-agenter används för forskning, implementation, testgenerering, dokumentation och granskning. AI-genererad kod är inte automatiskt betrodd kod. Agenter får inte direktändra skyddade produktionsgrenar, hantera signeringsnycklar, publicera stable-images eller slå samman sina egna pull requests.

## Säkerhet

Publicera inte säkerhetskritiska sårbarheter i ett offentligt issue. Följ [SECURITY.md](SECURITY.md).

## Licenser

Varje komponent ska ange sin licens. Kernelrelaterat material följer Linuxkärnans licens- och upstreamregler. Tredjepartsprogram och binära drivrutiner distribueras endast enligt respektive licensvillkor. Projektets licensval dokumenteras innan kod med ett nytt Winnux-upphovsrättsanspråk publiceras.
