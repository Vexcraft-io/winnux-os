# Winnux Product Blueprint

## Status

Detta är Winnux styrande produktdefinition under tidig utveckling. Den skiljer mellan beslutade produktprinciper, planerade funktioner och öppna beslut. Dokumentet är inte bevis för att en image, enhet, drivrutin eller applikation fungerar.

## Målgrupp

Winnux byggs i första hand för Windows-användare som byter till Linux och som vill använda sin dator utan att först bli Linuxexperter.

Målgruppen omfattar användare som:

- känner igen Windows arbetssätt men inte Linux terminologi,
- behöver skydda befintliga filer och ofta vill behålla Windows under en övergång,
- använder vanliga Windowsprogram, webbtjänster och spel,
- vill ha ett lugnare, säkrare och enklare system,
- förväntar sig grafiska verktyg i stället för terminalkommandon.

## Produktlöfte

> Winnux ska vara den enklaste och tryggaste vägen från Windows till Linux.

Systemet ska kännas bekant utan att kopiera Windows identitet. Användaren ska känna igen grundläggande mönster som startmeny, aktivitetsfält, skrivbord, filhantering, systemfält, genvägar och grafiska inställningar. Winnux ska samtidigt minska avbrott, kontotvång, reklam, teknisk jargong och rädsla för uppdateringar.

## Beslutade kärnprinciper

### 1. Trygg övergång före snabb installation

Winnux får inte pressa en osäker användare att radera Windows eller riskera personliga filer.

Den rekommenderade vägen är:

1. kontrollera datorns hårdvara,
2. inventera viktiga program, spel och filer,
3. prova Winnux utan installation,
4. installera bredvid Windows under en övergångsperiod,
5. migrera data med verifiering,
6. ersätta Windows först när användaren uttryckligen är redo.

En ren installation ska finnas som avancerat alternativ. Den ska visa exakt vad som raderas, kräva tydlig bekräftelse och ha en dokumenterad backup- och recoveryväg. Agenter får aldrig självständigt partitionera eller radera verkliga diskar.

### 2. Linuxapplikationer först, begriplig Windowskompatibilitet

Winnux rekommenderar en verifierad Linuxversion när den finns. I annat fall ska användaren få ett begripligt besked:

- Linuxversion finns,
- rekommenderat Linuxalternativ finns,
- Windowsversion fungerar i Winnux,
- fungerar med dokumenterade begränsningar,
- fungerar inte ännu,
- kräver en separat Windowsmiljö.

Wine, Proton, prefix och kompatibilitetsmotorer är implementationstermer och ska normalt inte krävas av användaren. Kompatibilitetsstatus får bara påstås när den stöds av dokumenterade testresultat.

### 3. Lokal användning utan kontotvång

Winnux ska fungera med ett lokalt konto och utan obligatorisk internetanslutning under grundinstallationen.

- Winnux-konto är inte ett krav för att använda datorn.
- Molnbackup och synkronisering är frivilliga funktioner.
- Användaren väljer själv tjänst och vilka data som delas.
- Personliga filer laddas inte upp utan uttryckligt val.
- Reklam och marknadsföringsprofiler hör inte hemma i operativsystemet.
- Telemetri är avstängd som standard.

### 4. Atomiska uppdateringar och begriplig rollback

Winnux ska uppdateras som en sammanhängande, återställningsbar systemversion.

- Uppdateringar kan hämtas i bakgrunden.
- Användaren bestämmer när omstart sker.
- Föregående fungerande deployment bevaras.
- Upprepade startproblem ska leda till ett begripligt recoveryflöde.
- Systemrollback ska normalt inte radera personliga filer.
- Status och fel förklaras med användarord, inte paket- eller transaktionsjargong.

### 5. Bekant skrivbord med egen Winnux-identitet

Winnux standardskrivbord ska använda en klassisk panel längst ned. Winnux-menyn och sökningen ligger till vänster, fästa och öppna program visas i panelen och systemstatus som nätverk, ljud, batteri, notifieringar och klocka ligger till höger.

Layouten ska vara begriplig för användare från både Windows 10 och Windows 11 utan att kopiera Microsofts visuella identitet. En centrerad panellayout kan erbjudas som ett frivilligt senare val, men första starten ska inte kräva att en ny användare förstår eller väljer mellan skrivbordslayouter.

Linuxspecifika funktioner som virtuella skrivbord och avancerad panelanpassning får finnas tillgängliga utan att dominera standardupplevelsen.

### 6. Lokalisering från första användartexten

Winnux egna gränssnitt ska vara byggda för flera språk från början. Engelska används som tekniskt källspråk och svenska är det första fullständigt granskade översättningsspråket. Nya språk ska kunna läggas till genom översättningskataloger utan ändringar i programlogiken.

Språk, region och tangentbord är separata val. Datum, tid, tal, måttenheter och pluralformer ska följa lokaldata. Layouten ska arkitektoniskt stödja höger-till-vänster-språk och längre översatta texter. Språk visas med sina egna namn, inte med nationsflaggor.

Maskinöversättning räknas inte som färdig releaseöversättning utan mänsklig granskning. Saknade strängar ska falla tillbaka kontrollerat till engelska och upptäckas av automatiska kontroller.

## Avsedd användarresa

### Före installation

Winnux visar om datorns grafik, nätverk, ljud, Bluetooth, kamera, lagring, viloläge och andra relevanta funktioner har verifierats. Okänd status visas som okänd, aldrig som fungerande.

### Prova Winnux

Användaren kan starta från ett externt medium och prova skrivbord, nätverk, bildskärm, ljud och centrala program utan att ändra intern lagring.

### Planera bytet

Winnux Migrate sammanställer filer, program och spel. Resultatet ska vara en handlingsplan med kompatibilitetsstatus, alternativ och risker.

### Installera

Det rekommenderade installationsflödet bevarar Windows och data när verifierade förutsättningar finns. Alla lagringsåtgärder ska vara förhandsgranskade, reversibla där det är möjligt och testade i isolerade virtuella diskar före fysisk användning.

### Första starten

Winnux Welcome ska hjälpa användaren med:

- nätverk och uppdateringar,
- bildskärm, ljud och enheter,
- filer och webbläsardata,
- program och spel,
- konto- och integritetsval,
- backup, recovery och hur Windows nås under övergången.

### Daglig användning

Användaren ska kunna installera program, ändra vanliga systeminställningar, ansluta enheter, uppdatera och återställa systemet utan terminalkunskaper.

## Planerade produktkomponenter

- **Winnux Welcome** — första starten och övergångens checklista.
- **Winnux Migrate** — inventering och verifierad datamigrering.
- **Winnux Hardware** — begriplig hårdvaru- och drivrutinsstatus.
- **Winnux Store** — Linuxapplikationer och tydliga installationskällor.
- **Winnux Bridge** — testad Windowskompatibilitet utan Wine-jargong.
- **Winnux Gaming** — spelbibliotek och verifierad kompatibilitetsstatus.
- **Winnux Control** — samlade systeminställningar med användarspråk.
- **Winnux Repair** — diagnostik, recovery och rollback.

Namnen beskriver planerade produktområden. De är inte bevis för färdig implementation.

## Winnux får inte bli

- en Windowskopia som skapar varumärkesmässig eller teknisk sammanblandning,
- en Linuxdistribution som kräver terminalkunskaper för normal användning,
- en installerare som prioriterar hastighet framför användarens data,
- en samling okontrollerade compatibility hacks,
- ett reklambaserat eller kontotvingande operativsystem,
- ett system som döljer okänd hårdvaru- eller programstatus,
- en visuell demo som saknar testad boot, update och rollback.

## Framgångskriterier för första användbara testversionen

Dessa kriterier beskriver en senare produktorienterad testversion och är bredare än Winnux 0.1 Developer Preview. Den bindande 0.1-avgränsningen finns i [`docs/releases/VERSION-0.1-SCOPE.md`](../releases/VERSION-0.1-SCOPE.md).

I dokumenterade testscenarier ska en Windows-användare kunna:

1. förstå vad Winnux är och vad testversionen inte kan lova,
2. prova systemet utan att ändra intern lagring,
3. se verifierad eller okänd hårdvarustatus,
4. förstå vad som händer med Windows och personliga filer,
5. installera i en uttryckligt isolerad testmiljö,
6. genomföra första starten utan terminal,
7. installera en verifierad Linuxapplikation,
8. starta ett dokumenterat kompatibelt spel eller Windowsprogram,
9. installera en systemuppdatering,
10. återställa föregående fungerande systemversion.

## Öppna produktbeslut

Följande ska beslutas innan Winnux kan beskrivas som produktdefinierat:

- detaljerat visuellt skrivbordsspråk, tema och tillgänglighetsnivå inom den beslutade klassiska panellayouten,
- standardprogram och vilka filformat som måste täckas från dag ett,
- språkprioritering och mänsklig översättningskapacitet efter engelska och svenska i 0.1,
- minsta och rekommenderade hårdvarukrav,
- supportnivå för AMD, Intel, NVIDIA och ARM,
- backupmodell före partitionering och hur backup verifieras,
- vilka Windowsdata och programinställningar som får migreras,
- modell för compatibility database och testbevis,
- releasekanaler och hur länge versioner underhålls,
- support-, finansierings- och eventuell kontomodell,
- formell namn-, varumärkes- och likhetskontroll samt slutlig återanvändningspolicy för de ägargodkända visuella resurserna.

## Beslutsregel

Teknikval, gränssnitt och roadmap ska kunna spåras tillbaka till denna produktdefinition. Om ett teknikval inte förbättrar dataskydd, stabilitet, kompatibilitet eller begriplighet för en Windows-användare ska det omprövas.
