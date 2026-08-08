# Expose Generator — PDF-Renderer-Shootout + lokaler Workflow-Prototyp

POC: Aus strukturiertem JSON + einem statischen HTML/CSS-Template ein
professionelles Immobilienexposé als PDF erzeugen. Vergleich von
**Playwright (Chromium via MS-Edge-Kanal)** und **WeasyPrint** mit exakt
denselben Quelldaten, Bildern, HTML und CSS.

**Ergebnis: WeasyPrint 69 ist auf Windows ohne GTK/Pango-Runtime operativ
blockiert** (kein systemweiter Eingriff); alle Prüfungen liefen mit
Playwright → Empfehlung: **Playwright** (Details: `docs/renderer-decision.md`).

**Phase 1B:** Lokaler klickbarer Prototyp (FastAPI + Vanilla-JS) — Objektdaten
bearbeiten, Bilder sortieren, Branding wählen, Vorschau, validierter
PDF-Export, lokaler JSON-Zustand. Vorschau und PDF kommen aus derselben
gerenderten HTML-Quelle.

## Schnellstart

```powershell
# venv einrichten
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"

# Fixtures + Platzhalterbilder (deterministisch) erzeugen
.\.venv\Scripts\python.exe -m expose_poc.fixture
.\.venv\Scripts\python.exe -m expose_poc.assets

# Lokalen Prototyp starten -> http://127.0.0.1:8765
.\.venv\Scripts\python.exe run_app.py

# Gemeinsames HTML bauen, dann rendern (PoC-Pipeline, unveraendert)
.\.venv\Scripts\python.exe -m expose_poc.render_html
.\.venv\Scripts\python.exe -m expose_poc.render_playwright   # -> outputs/playwright/expose_playwright.pdf
.\.venv\Scripts\python.exe -m expose_poc.render_weasyprint   # -> dokumentierter Blocker-Bericht

# Kompletter Benchmark (Cold + 3x Warm, Hashes, Rasterung, Report)
.\.venv\Scripts\python.exe -m expose_poc.benchmark

# Tests
.\.venv\Scripts\python.exe -m pytest
```

## Layouts (Phase 1F)

- **premium** (Standard): Editorial-Design auf Referenzniveau — dunkles
  Cover, Serif-Display, Goldakzente, Datenzeilen, 10 feste A4-Seiten,
  full bleed. Überlauf bricht den Export hart ab (`page_overflow`).
- **classic**: bisheriges v1-Layout (Playwright-Header/Footer, 16/14mm).
- Umschalten je Draft: `branding.layout`. Details:
  `docs/master-instructions-reconciliation.md`.

## Prototyp (Phase 1B)

- **Start:** `.\.venv\Scripts\python.exe run_app.py` → http://127.0.0.1:8765
- **Zustand:** `workspace/draft.json` (atomisches Schreiben, Schema
  `expose-draft.v1`, Zeitstempel). Reset-Button stellt den synthetischen
  Ausgangszustand wieder her; `fixtures/property_v1.json` bleibt unverändert.
- **Vorschau:** `/preview/expose.html` — live aus `expose_poc.render_html`
  (gleiche Quelle wie der PDF-Export).
- **Export:** nur über die Export-Schaltfläche (Playwright/Edge startet erst
  dann); blockierende Validierungsfehler verhindern den Export.
- **Nicht-Ziele:** Auth, DB, SaaS, Upload, öffentliche Links.

## Struktur

```text
D:\Expose Generator\
  README.md / AGENTS.md / pyproject.toml / run_app.py
  src\expose_poc\        models, fixture, assets, render_html,
                         render_playwright, render_weasyprint, metrics,
                         visual_check, benchmark
  src\expose_app\        draft (Formular-Modell + Mapping), validation,
                         store (atomisches JSON), app (FastAPI)
  templates\expose_v1.html   (ein gemeinsames Exposé-Template)
  templates\app.html         (Prototyp-Oberfläche)
  static\css\expose.css      (Design-Tokens als Literale)
  static\css\app.css         (Oberflächen-Styles)
  static\images\             (5 Platzhalterbilder + Grundriss + Logo)
  static\fonts\README.md     (Font-Strategie: nur lokale Systemfonts)
  fixtures\property_v1.json  (versioniertes Schema property.v1)
  workspace\draft.json       (Nutzerzustand, nur im Prototyp)
  outputs\                   (HTML, PDFs, Seiten-PNGs, benchmark_report.json,
                              outputs/prototype/ = Exports des Prototyps)
  tests\                     (74 Tests + 1 erwarteter Skip)
  docs\renderer-decision.md  (Entscheidungsbericht Renderer)
  docs\broker-prototype-test.md (Leitfaden Nutzertests mit Maklern)
```

## Wichtige Regeln

- **Keine externen Ressourcen** beim Rendern (Test erzwingt: keine URLs im
  HTML/CSS, Laufzeit-Guard bricht http/https/ws ab).
- **Keine echten Daten**: alle Kontakte fiktiv (Domain `.example`, Telefon
  mit Nullen), Bezirk `Berlin-Mustergarten` ist erfunden.
- **Determinismus**: festes `generated_at` + Seed; gleicher Input → gleiches
  HTML und gleiches PDF-Layout.
- **WeasyPrint-Blocker**: keine GTK-Installation ohne Owner-Freigabe.
- **Eine HTML-Quelle**: Vorschau und PDF nutzen `expose_poc.render_html`
  (ggf. mit `RenderExtras`); keine zweite Vorschauvorlage.
- **Prototyp-Zustand**: `workspace/draft.json`, atomisches Schreiben;
  Reset über die UI oder `POST /api/reset`.
- Keine Commits/Pushes ohne Owner-Freigabe.

## Messergebnisse (2026-08-04, Windows 11, 16 GB RAM)

| Renderer | Cold | Warm-Median | langsamster Warm | PDF | Seiten |
|---|---|---|---|---|---|
| Playwright (msedge) | 2,17 s | 0,68 s | 0,73 s | 184,7 KB | 8 |
| WeasyPrint | — | — | — | — | operativ blockiert |

## Prototyp-Messung (Phase 1B, 2026-08-04)

| Export | Laufzeit |
|---|---|
| Erster Export inkl. Browserstart (kalt) | ~2,7–3,4 s |
| Folge-Export (warm) | ~2,4 s |
| Vorschau-Update (nur HTML-Rendering, kein Browser) | < 50 ms pro Request (serverseitig) |
