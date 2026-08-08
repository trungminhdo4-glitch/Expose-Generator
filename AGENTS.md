# AGENTS.md — Expose Generator (Experiment 3 + Phase 1B–1F: Pre-Pilot)

## Zweck

Experiment 3: POC — aus strukturiertem JSON + statischem HTML/CSS ein
professionelles Immobilienexpose als PDF erzeugen. Vergleich Playwright
(Chromium/Edge-Kanal) vs. WeasyPrint.

Phase 1B: Kleinster lokaler klickbarer Prototyp (FastAPI + Vanilla-JS) fuer
die Produkt-/Workflow-Validierung: Objektdaten, Medien/Branding, Vorschau,
validierter PDF-Export, JSON-Arbeitsstand. Keine Produktarchitektur, kein
Web-/SaaS-Scope.

Phase 1C: Pre-Pilot-Haertung — Energieeffizienzklassen A+..H, Features
ohne Mindestanzahl, flexible Kontaktvalidierung, 3 synthetische Makler-
Testszenarien, Session-Isolation, Beobachtungsbogen, visuelles Owner-Gate.

## Befehle

```powershell
# venv (Pflicht)
.\.venv\Scripts\python.exe

# Fixtures + Bilder deterministisch erzeugen
.\.venv\Scripts\python.exe -m expose_poc.fixture
.\.venv\Scripts\python.exe -m expose_poc.assets

# Lokalen Prototyp starten -> http://127.0.0.1:8765
.\.venv\Scripts\python.exe run_app.py

# Prototyp mit Testsession starten
.\.venv\Scripts\python.exe run_app.py --test-session test-001 --scenario apartment
# Szenarien: apartment | house | rental | rebranding

# Gemeinsames HTML bauen
.\.venv\Scripts\python.exe -m expose_poc.render_html

# Renderer
.\.venv\Scripts\python.exe -m expose_poc.render_playwright
.\.venv\Scripts\python.exe -m expose_poc.render_weasyprint   # erwartet: Blocker-Bericht

# Kompletter Benchmark (HTML -> Cold+3xWarm -> Hash -> Raster -> Vergleich)
.\.venv\Scripts\python.exe -m expose_poc.benchmark

# Tests
.\.venv\Scripts\python.exe -m pytest

# Visuelles Abnahmepaket (Referenz-PDF + PNGs + Kontaktansicht)
.\.venv\Scripts\python.exe -m expose_poc.visual_review_package
.\.venv\Scripts\python.exe -m expose_poc.visual_review_package --scenario apartment
```

## Gotchas / Regeln

- WeasyPrint 69 ist unter Windows OHNE Pango/GTK-Runtime nicht importierbar
  (`libgobject-2.0-0`). Klassifikation: operativ blockiert, nicht technisch
  gescheitert. KEINE systemweiten GTK-Installationen ohne Owner-Freigabe.
- Playwright nutzt `channel="msedge"` (bereits installierter Chromium-Kernel);
  kein `playwright install` noetig. Browser-Download fuer spaeteren Docker-
  Betrieb: `playwright install chromium --with-deps` (dort dokumentieren).
- Waehrend des Renderns KEINE externen Ressourcen: alle Bilder/Fonts lokal,
  keine URLs im HTML/CSS (Test erzwingt das).
- Renderer-spezifische Ausnahme (dokumentiert in `docs/renderer-decision.md`):
  Header/Footer via Playwright `header_template`/`footer_template`; CSS
  `@page`-Margins sind der WeasyPrint-Pfad; Werte identisch (16mm/14mm),
  Konsistenz per Test abgesichert.
- Design-Tokens sind LITERALE Werte in `static/css/expose.css`; Quelle der
  Wahrheit `DESIGN_TOKENS` in `src/expose_poc/render_html.py`; Test sichert
  Konsistenz. Branding-Farben der App werden per Inline-`<style>`-Block
  ueberlagert (expose.css bleibt unveraendert).
- Fixtures deterministisch: festes `generated_at`, fester Seed. Keine echten
  Daten, keine echten Kontakte (alle Kontaktdaten fiktiv, Domain `.example`).
- **Eine HTML-Quelle**: Vorschau (`/preview/expose.html`) und PDF-Export
  nutzen dieselbe `expose_poc.render_html(prop, extras)`-Quelle.
- **Exportpfad**: HTML nach `outputs/expose_latest.html` (relative
  `../static/...`-Pfade loesen NUR vom outputs-Root korrekt auf).
- **Zustand**: `workspace/draft.json` (Schema `expose-draft.v1`,
  atomisches Schreiben via tmp + os.replace). `fixtures/property_v1.json`
  bleibt unveraendert; Reset stellt den synthetischen Ausgangszustand her.
- **Phase 1C — Energieklassen**: `A+, A, B, C, D, E, F, G, H`; Modell
  validiert gegen `ENERGY_CLASSES` in render_html.py.
- **Phase 1C — Features**: Keine Mindestanzahl; 0 Features = Warnung;
  Duplikate = Warnung; Leerzeichen-Eintraege = Hinweis.
- **Phase 1C — Kontakt**: Telefon flexibel (Ziffern/Leerzeichen/-/);
  E-Mail muss `.example`-Domain haben; mindestens ein Kontaktweg erforderlich;
  Reset stellt fiktiven Standardkontakt wieder her.
- **Phase 1C — Session-Isolation**: `workspace/sessions/<id>/` pro Testlauf;
  atomischer Draft, Szenario-Doku, Startzeit, Ergebnis-JSON, Lock-Datei.
  Session-Reset nur auf Scenario-Default (Fixtures unveraendert).
- **Phase 1C — Ergebnisschema**: `src/expose_app/result_schema.py`
  (BrokerTestResult); maschinenlesbar, manuell ausfuellbar, PII-Check.
- **Phase 1C — Visuelles Owner-Gate**: `outputs/prototype/visual_review.json`
  (Status pending/approved/approved_with_findings/rejected);
  Kontaktansicht: `outputs/prototype/contact_sheet.html`.
- **Phase 1C — Testmodus**: `run_app.py --test-session <id> --scenario <id>`;
  Session per Umgebungsvariable `EXPOSE_TEST_SESSION` gesteuert.
- **Phase 1C.1 — Visuelles Abnahmepaket**: `expose_poc.visual_review_package`
   erzeugt Referenz-PDF + 8 PNG-Seiten + Kontaktansicht + Review-JSON.
   Review-Status `pending`; alle Checks `null` bis Owner-Prüfung.
   PDF-Hash-Änderung → automatisches Archiv + Reset auf `pending`.
   `outputs/prototype/review_archive/` hält alte Reviews.
- **Phase 1D — Produktions-Kit Reconciliation**: Keine neuen Features. Das
  Produktions-Kit (docs/product-kit-v1/) wurde als externer Vorschlag
  abgelegt, vollstaendig reconciliert und klassifiziert. Keine Anforderung
  wurde implementiert. Zentrale Erkenntnis: Die Produktthese ("Makler zahlen
  fuer Fremdunterlagen-Ueberfuehrung") ist unvalidiert. Die Maklertests
  wurden um ein kontrolliertes Rebranding-Szenario erweitert.
  Entscheidungs-Gates definiert, die Phase-2A-Implementierung nur nach
  erfolgreichen Maklertests erlauben.
  Reconciliation: docs/product-kit-reconciliation.md
  Kit: docs/product-kit-v1/ (14 Dateien, SHA-256 in KIT-MANIFEST.json)
- Keine Commits/Pushes ohne Owner-Freigabe (kein Git-Repo vorhanden).
- **Phase 1E — KI-agnostischer Workflow**: AIProvider-Protokoll in `src/expose_app/ai_provider.py`. Drei Adapter: ManualInputAdapter, StructuredJsonAdapter, MockAIProvider. Mock extrahiert deterministisch aus dem synthetischen Rebranding-Szenario (Fremdunterlage), zeigt 2 Konflikte (Bezirk mit Fremdmarke, Wohnflache). Keine echten KI-Aufrufe, keine Netzwerkzugriffe. Dot-Draft enthaelt optionale Workflow-Felder (sources, extraction, copy_slots, workflow_step) — abwaertskompatibel.
- **Phase 1E — UI**: Vier-Schritt-Stepper (Quellen → Prufen → Texte → Export). Template: `templates/app.html`. CSS: `static/app.css` (Design-Tokens via CSS-Variablen, responsive). JS: `static/app.js` (Vanilla, kein Framework).
- **Phase 1E — Kontaktansicht-Fix**: `src/expose_app/contact_sheet.py` Z. 58-61 referenziert jetzt korrekt `pages/page-XX.png` (relativ zu OUTPUT_DIR) statt nur `page-XX.png`. Forward-Slash-Normalisierung fuer Windows-Pfade.
- **Phase 1F — Premium-Layout**: Zweites Layout `premium` (`templates/expose_v2.html` + `static/css/expose_v2.css`), editorialer Stil nach Owner-Referenz (dunkles Cover, Serif-Display, Goldakzente, Datenzeilen). Registry `LAYOUTS` in render_html.py; `render_html(prop, extras, layout=...)`. App-Default: premium (`branding.layout`, Fallback bei unbekannten Werten). Classic (v1) bleibt unveraendert und strikt tokengeprueft.
- **Phase 1F — Full-Bleed-Rendering**: Premium rendert mit `render_pdf(..., full_bleed=True)`: margin 0, keine Playwright-Header/Footer (Kopf/Fuss liegen im Dokument), feste A4-Seitencontainer (`.page`, 297mm, overflow hidden). **Ueberlauf-QA-Gate:** Renderer misst jede Seite (scrollHeight vs. clientHeight); Ueberlauf -> `PageOverflowError`, API antwortet 422 mit Code `page_overflow`. Kein Export mit abgeschnittenem Inhalt.
- **Phase 1F — Kapazitaetslogik**: Ab 1500 Zeichen Beschreibung (OBJEKT_FIGURE_MAX_DESCRIPTION) entfaellt das Bild der Objektseite und wandert zu den Impressionen; Impressionen fuellen sich bei wenig Bildern mit dem Titelbild auf. Validierung: Hint ab 1500, Warnung ab 2800 Zeichen.
- **Phase 1F — Neue Draft-Felder**: `commission` (Kaeuferprovision, Warnung wenn leer oder Prozent ohne MwSt.-Hinweis), `branding.layout` (classic|premium). Abwaertskompatibel via draft_from_dict-Defaults.
- **Phase 1F — Tonalitaets-Linter**: `FORBIDDEN_PHRASES` in validation.py (Master-Instructions §3); Treffer = Warnung, nie Blocker.
- **Phase 1F — Fonts**: Premium nutzt System-Serif (Palatino Linotype) mit optionalem OFL-Drop-in: `display-*.woff2` / `body-*.woff2` in static/fonts/ werden automatisch per @font-face eingebunden (fonts_style() in render_html.py). Kein Netzwerkzugriff.
- **Phase 1F — Master-Instructions**: Owner-Vorlage reconciliert in docs/master-instructions-reconciliation.md. Bewusste Abweichungen: Playwright statt WeasyPrint (Renderer-Entscheidung steht), kein XObject-Scrubbing (W10: Output wird neu gerendert), kein Base64-Inlining (file://-Autarkie testgesichert).
- **Phase 1F.1 — OFL-Fonts**: Cormorant Garamond (Display) + Inter (Body) als feste Schnitte in static/fonts/ (aus den variablen Google-Fonts-Dateien mit fontTools instanziert, wght 400/500/600/700, Inter mit opsz=max). Lizenzen: OFL-*.txt. fonttools/brotli sind nur Build-Werkzeuge, keine Laufzeit-Dependencies.
- **Phase 1F.1 — Beispielfotos**: 6 Owner-freigegebene Fotos aus dem Referenz-Exposé als static/images/beispiel_*.jpg (Rechte beim Owner). Standard-Draft nutzt sie (Cover Kueche, Galerie Wohnbereich/Wohnkueche/Bad); Grundriss bleibt synthetischer Platzhalter (Original-Grundrissfotos: Bildschirm-Moire + Fremdbeschriftung). Property-Modell akzeptiert .png UND .jpg. Szenarien (Maklertests) behalten bewusst Platzhalterbilder.
- **Phase 1F.1 — GEG/PAngV-Fixes (premium)**: Energie-Wertlabel dynamisch (Bedarfsausweis -> Endenergiebedarf, Verbrauchsausweis -> Endenergieverbrauch), Baujahr-Zeile im Energieblock (GEG SS 87), Miete: "Monatsmiete" ohne "zzgl. Erwerbsnebenkosten", Provisionslabel "Provision" statt "Kaeuferprovision". Classic (v1) bewusst unveraendert (Legacy-Vergleichsstand).
- **Phase 1F.1 — Rechtstexte**: Interne Gegenpruefung + Anwalts-Uebergabepaket in docs/legal-texts-review.md (Inventar, Prueffragen, Luecken wie Vertraulichkeitsklausel/DSGVO-Hinweis/Mietpflichtfelder). Keine Rechtsberatung; Blockade-Modell unveraendert.
- **Phase 1F.1 — Kit-Manifest-Rebaseline**: KIT-MANIFEST.json-Hashes auf den Git-Baseline-Stand (e17e68f) neu berechnet (Feld rebaselined_at/rebaseline_note). Das Original-Manifest passte nicht zu den committeten Dateien; falls auf Trungs Maschine eine eigene Korrektur existiert, beim Merge auf diese Version achten.
