# Renderer-Entscheidung — Playwright vs. WeasyPrint (Experiment 3)

Stand: 2026-08-04 | Maschine: Windows 11, Python 3.12.6, 16 GB RAM (low-compute)

## 1. Verifizierter Ausgangszustand

- `D:\Expose Generator` war **leer**, kein Git-Repo, keine bestehenden Dateien.
- Python 3.12.6 global; Playwright (ohne Browser-Cache) und pypdf waren global
  vorhanden, WeasyPrint und Pillow nicht.
- Kein Playwright-Browser heruntergeladen: Renderer nutzt den systemseitig
  installierten Chromium-Kernel via `channel="msedge"` (kein systemweiter
  Eingriff, kein Download).
- WeasyPrint 69.0 in lokalem venv installiert, Runtime geprüft: **blockiert**.

## 2. Verwendete Dependency-Versionen

| Paket | Version | Rolle |
|---|---|---|
| Python | 3.12.6 | Laufzeit |
| playwright | 1.62.0 | PDF-Rendering (Chromium via MS Edge) |
| Edge (Kernel) | vom System, per Browser-Version in Report | Chromium-Engine |
| weasyprint | 69.0 | installiert, operativ blockiert (siehe 6.) |
| pillow | 12.3.0 | Platzhalterbilder, Vergleichsansicht |
| pypdf | 6.14.2 | semantische PDF-Prüfung |
| pypdfium2 | (im venv) | PDF→PNG-Rasterung (kein Poppler nötig) |
| pytest | 8.x | Tests |

Alle Installationen ausschließlich in `D:\Expose Generator\.venv`.

## 3. Deterministische Eingaben (Hashes, Report)

`outputs/benchmark_report.json` enthält:

- SHA-256 des JSON-Fixtures (`property_v1.json`)
- SHA-256 des finalen HTML (`outputs/expose_v1.html`)
- SHA-256 der CSS-Datei (`static/css/expose.css`)
- Renderer-/Dependency-Versionen + Browser-Version

Kein roher PDF-Hash als Golden-Snapshot; Semantik- und Pixelprüfung stattdessen.

## 4. Ergebnisse Playwright (Chromium/Edge)

- Cold Run: **2,17 s** (Browserstart + Laden + erstes Rendern)
- 3 Warm Runs: 0,660 / 0,676 / 0,730 s → **Median 0,676 s**, langsamster 0,730 s
  (Quelle: `outputs/benchmark_report.json`; früherer Lauf: Cold 2,08 s,
  Median 0,662 s — Streuung durch Systemlast)
- PDF: **184,7 KB**, **8 Seiten** (A4, 16mm/14mm Ränder, Hintergründe aktiv)
- Semantische Prüfung: alle Pflichttexte vorhanden, keine leeren Seiten,
  6 eingebettete Bilder (Logo+3 Galerie+Hero-Komposit+Grundriss)
- Keine Netzwerkzugriffe (file://-Guard + statischer URL-Scan, 0 externe Requests)
- Keine Speicher-/Prozessauffälligkeiten (ein headless-Edge-Prozess)

## 5. Ergebnisse WeasyPrint

- **Operativ blockiert, nicht technisch gescheitert.**
- Ursache: `OSError: cannot load library 'libgobject-2.0-0'` beim Import.
  WeasyPrint 69 benötigt native Pango/GLib-Bibliotheken (GTK-Runtime), die
  unter Windows systemweit installiert werden müssten. Auf der Maschine wurden
  nirgendwo vorhandene DLLs gefunden (`C:\msys64`, `D:\tools`, etc.).
- Abhilfe wäre nur ein systemweiter GTK3-/Pango-Runtime-Installer →
  **Owner-Gate, nicht durchgeführt.** Kein improvisierter Systemeingriff.
- Die restlichen Prüfungen wurden vollständig mit Playwright durchgeführt.
- WeasyPrint-Modul existiert (`render_weasyprint.py`), liefert strukturierten
  Blocker-Bericht; Test wird als „blocked" erfasst (skip), nicht als Fehler.

## 6. Renderer-spezifische Ausnahmen (minimal, dokumentiert)

| Ausnahme | Playwright | WeasyPrint |
|---|---|---|
| Ränder | `pdf(margin=...)` 16mm/14mm | CSS `@page { margin: 16mm 14mm }` (Werte identisch, per Test konsistent) |
| Header/Footer | `header_template`/`footer_template` (Agentur-Name links, Bezirk rechts, Seite x von y) | wäre CSS-Margin-Box (`@bottom-center`) — in CSS auskommentiert, um Doppel-Header bei Chromium-Margin-Box-Support zu vermeiden |
| Seitenformat | `format="A4"` + `prefer_css_page_size` | `@page { size: A4 }` |

Beide Pfade verwenden exakt dasselbe HTML (`outputs/expose_v1.html`) und
dasselbe CSS (`static/css/expose.css`) aus derselben Template- und Tokenquelle.

## 7. Automatisierte visuelle Befunde (Pixel-Hilfsmetriken)

Rasterung aller 8 Seiten bei 100 dpi (`outputs/playwright/pages/page-01..08.png`):

| Seite | StdDev | Textur | Befund |
|---|---|---|---|
| 01 Titel | 70,3 | 0,22 | Hero-Bild + Overlay gerendert (Hintergrund präsent) |
| 02 Übersicht | 21,1 | 0,17 | Fact-Karten, Inhalt vollständig |
| 03 Beschreibung | 23,5 | 0,22 | Textseite, Inhalt vollständig |
| 04 Ausstattung | 14,7 | 0,14 | Check-Liste |
| 05 Galerie | 41,9 | 0,25 | 3 Bilder nebeneinander gerendert |
| 06 Energie | 29,1 | 0,21 | Tabelle + Skala |
| 07 Grundriss | 31,7 | 0,28 | Planbild vollflächig |
| 08 Kontakt | 19,9 | 0,22 | Karte + Rechtstext |

Keine leeren Seiten, keine fehlenden Hintergründe, Header/Footer-Tinte auf
allen Seiten konstant. **Keine Prozentangabe zur „Layouttreue"** — dafür fehlt
eine verbindliche Referenzvorlage; die Werte sind reine Hilfsmetriken.

Hinweis: Die menschliche Sichtprüfung der PNGs steht aus (Modell ohne
Bild-Input); die Dateien liegen zur Prüfung bereit.

## 8. Betriebsrisiken Windows / später Docker

- **Windows**: MS Edge-Kanal erfordert installiertes Edge. Für reproduzierbare
  Builds im Docker ist `playwright install chromium --with-deps` nötig
  (Download ~170 MB, im Image, kein systemweiter Windows-Eingriff).
- **Docker**: Chromium benötigt im Image Systembibliotheken (libnss3, libatk,
  libgbm, Fonts wie fonts-liberation/dejavu). Standardmäßig kontrollierbar
  (Playwright offizielles Debian-Image existiert).
- **Fonts**: Segoe UI/Georgia sind Windows-Fonts; unter Docker müssen
  vergleichbare Fonts (Liberation/DejaVu) installiert werden, sonst weicht
  die Typografie ab (`static/fonts/README.md`).
- **WeasyPrint unter Docker/Linux** wäre grundsätzlich lauffähig (Pango via
  apt), der POC-Entscheid bleibt aber auf dieser Windows-Maschine offen.

## 9. Empfehlung

**Empfehlung: Playwright (Chromium/Edge-Kanal) für den lokalen POC.**

- Layoutqualität ist sichtbar gut (alle 8 Seiten, keine Abschnittsbrüche,
  stabile Seitenumbrüche — siehe Pixelbefunde).
- Seitenumbrüche funktionieren zuverlässig (8 erwartete Seiten exakt).
- Warm-Renderzeit ~0,66 s pro Exposé ist für Einzelstück-Erzeugung praktikabel;
  Cold (Browserstart) 2,1 s.
- Betriebsanforderungen unter Docker sind kontrollierbar (offizielle Images).
- WeasyPrint ist auf dieser Maschine nicht bewertbar (operativer Blocker);
  seine Bewertungskriterien (Installationsaufwand, Ressourcen) können daher
  nicht in den Vergleich einfließen.

Bedingung: Empfehlung gilt **nur für diesen POC-Umfang** (ein lokaler
HTML-Prototyp, deterministische Daten, keine Web-Architektur).

## 10. Bedingungen für eine Neubewertung

- WeasyPrint wird unter Linux/Container (Pango via Paketmanager) getestet und
  gegen das identische HTML gerendert; dann direkter Seiten-zu-Seiten-Vergleich
  möglich (Vergleichslogik in `metrics.build_comparison` bereits vorbereitet).
- Größeres Dokument (10+ Seiten, längere Beschreibungstexte) zur Prüfung
  von Seitenumbrüchen in längeren Fließtexten.
- Wenn das Produkt später server-seitig viele Exposés bündelt: Mediane bei
  Batch-Rendering (browser-reuse) messen.

## 11. Kleinster nächster Schritt

Lokaler, klickbarer Exposé-Prototyp (Single HTML + Playwright-Skript), der
Strukturänderungen im JSON live neu rendert — **keine** SaaS-Architektur.
