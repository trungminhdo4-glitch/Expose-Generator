# ADR: Theme-Layout-Trennung

**Status:** accepted
**Datum:** 2026-08-04
**Betrifft:** Widerspruch W1 und W9 aus der Product-Kit Reconciliation

## Kontext

Das Product-Kit (docs/product-kit-v1/) schlagt ein Theme-Modell vor, das
Farben, Typografie UND Density-Werte (compact/normal/spacious) als
Theme-Eigenschaften behandelt. MASTER_PROMPT Invarianten fordern gleichzeitig,
dass das Layout unveranderlich bleibt.

Architekturwiderspruch (W1): Theme darf Geometrie nicht andern vs. Theme-Dateien
andern Margin/Density. Density-Werte verandern Margins (12/10 mm vs. 16/14 mm
vs. 20/18 mm) und Schriftgroessen, was zu unterschiedlicher Seitenflache und
damit anderer Seitenzahl bei gleicher Blockanzahl fuhren kann.

Der bestehende Prototyp (Phase 1B-1D) kennt kein Density-Konzept; Farben und
Markenwerte sind die einzigen variablen visuellen Eigenschaften.

## Betrachtete Optionen

### Option A: Density als Theme-Token (Kit-Vorschlag)

Theme-Dateien enthalten density-Wert, der Margins und Schriftgroessen
verandert.

**Vorteile:**
- Einfaches Benutzermodell: "Layout wahlen" = ein Theme-Wert.
- Weniger Konfigurationsebenen.

**Nachteile:**
- Margins andern Seitenflache -> Seitenzahl variiert (regressionsgefahrdet).
- Schriftgrossenanderung betrifft Seitenumbruche und Lesbarkeit.
- Verletzt MASTER_PROMPT-Invariante: "Layout unveranderlich".
- Juristische Implikation: Pflichtangaben mussen bestimmte Sichtbarkeit
  und Lesbarkeit haben (EnEV, PAngV).

### Option B: Strikte Trennung Theme / Layout

Themes durfen nur Markenwerte andern (Farben, Logo, Font-Familie, Kontakt).
Density wird als separate, versionierte Layoutvariante behandelt und NICHT
mit dem Theme gekoppelt.

**Vorteile:**
- Layout bleibt bei Markenwechsel unverandert.
- Seitenumbrüche und Pflichtangaben bleiben deterministisch.
- Compliance-relevante Darstellung wird nicht versehentlich geandert.
- CSS-Pfade bleiben einfach validierbar.

**Nachteile:**
- Benutzer wunscht moglicherweise Layout-Anderung aus einer Hand.
- Zwei getrennte Benutzerkonzepte (Branding vs. Layout).

### Option C: Beschrankte Theme-Geometrie (Kompromiss)

Themes durfen Margins andern, aber keine Schriftgrossen oder Blockhohen.

**Nachteile:**
- Halbe MaBnahme: Margin-Anderung ohne Schriftgrossen-Anpassung
  fuhrt zu ungewollten visuellen Ergebnissen.
- Erfullt die "unveranderliches Layout"-Invariante nicht.
- Erfullt die "Density als Theme"-Anforderung nicht.

## Entscheidung

**Option B: Strikte Trennung Theme / Layout.**

### Themes durfen verandern:
- Primarfarbe
- Sekundarfarbe
- Akzentfarbe
- Logo
- Wortmarke
- freigegebene Font-Familien
- Kontakt- und Markendaten
- kontrollierte dekorative Tokens (z. B. Trennlinienfarbe, Abrundungsradius)

### Themes durfen NICHT verandern:
- Seitenformat (A4)
- Seitenrander (16 mm/14 mm)
- Footer-Zone
- Blockhohen
- Spaltenbreiten
- SchriftgroBen
- Zeilenhohen
- Blockreihenfolge
- Sichtbarkeit von Pflichtblocken
- Layout-Density
- CSS wie `display: none`

### Keine Theme-Werte:
- `compact`, `normal` und `spacious` sind bei spaterem Bedarf separate,
  versionierte Layoutvarianten und keine Theme-Werte.

## Begrundung

1. **Compliance-Sicherheit:** Pflichtangaben (EnEV, PAngV) mussen in
   bestimmter Mindestsichtbarkeit dargestellt sein. Theme-abhangige
   Margin- und Schriftgrossenanderung gefahrdet diese Anforderung.

2. **Testbarkeit:** Deterministisches Layout = deterministische Seitenumbrüche
   = deterministische Seitenzahl = validierbare Regressionstests.

3. **Fachliche Trennung:** Markenidentitat (wer) ist fachlich getrennt von
   Lesedichte (wie kompakt). Ein Makler kann seine Marke behalten und
   trotzdem zwischen Layoutvarianten wahlen.

4. **Einfachheit des Prototyps:** Der aktuelle Prototyp hat EIN festes Layout.
   Theme-Farben funktionieren bereits als separate Overlays. Das Modell
   wurde im Reconciliation-Patch (Abschnitt 3.3 Punkt 12) als Override-
   Whitelist skizziert und ist technisch ohne Architekturanderung umsetzbar.

5. **Vermeidung von voreiliger Abstraktion:** Kein Makler hat bisher nach
   Density-Varianten gefragt (unvalidierte Prämisse). Ohne Maklerfeedback
   ist jede Density-Spezifikation Spekulation.

## Konsequenzen

1. **Widerspruche W1 und W9 gelost.** Kit-Regel: Theme-Dateien durfen keine
   Geometrie-andern. Density ist keine Theme-Eigenschaft.

2. **Theme-Schema muss Override-Whitelist enthalten.** Nur deklarierte
   Tokens werden beim Theme-Merge uberschrieben (in Reconciliation
   Patch 3.3 Punkt 12 vorskizziert).

3. **Layoutvarianten sind VERTAGT.** compact/normal/spacious werden erst
   bei validiertem Maklerbedarf spezifiziert und dann als separate,
   versionierte Layoutvarianten implementiert, nie als Theme-Werte.

4. **ADR widerspricht Kit-Vorschlag (03-themes.md, default-theme.json).**
   Das Kit bleibt unverandert; diese ADR dokumentiert die vorgezogene
   Owner-Entscheidung, die der Kit-Vorschlag offengelassen hatte.

5. **Keine funktionalen Anderungen** an CSS, Rendering oder Theme-Code
   durch diese ADR. Kein Refactoring, keine Theme-Engine-Implementierung.

## Bedingungen fur Neubewertung

1. Maklertests zeigen klaren Bedarf an Layout-Density-Wahl.
2. Compliance-Prufung bestatigt, dass Density-Anderungen keine
   Pflichtangaben gefahrden.
3. Ein konkretes visuelles Problem wird durch fixe Margins verursacht
   und ist durch Theme-gebundene Density behebbar.
