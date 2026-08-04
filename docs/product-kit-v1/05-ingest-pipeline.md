# 05 — Ingest-Pipeline (Kit-Entwurf)

**Status: VORSCHLAG.**

## Ingest-Workflow

1. Upload: PDF, DOCX oder strukturierte JSON-Datei
2. Format-Erkennung: MIME-Typ + Magic-Byte-Check
3. Text-Extraktion: pdfplumber (PDF) / python-docx (DOCX)
4. LLM-Extraktion: strukturierte JSON-Ausgabe gemaess Expose-v2-Schema
5. Konfidenzbewertung: Confidence-Score je Feld (0.0-1.0)
6. Vorbefullung: Draft-Formular mit extrahierten Daten befullen
7. Manuelle Prufung: Makler bestatigt/korrigiert extrahierte Werte
8. Provenance: Jeder Wert tragt ingest_meta mit Quelle und Confidence

## LLM-Promptstruktur

Drei Runtime-Prompts (in prompts/ abgelegt):

- system-prompt.txt: System-Kontext fur LLM (Rolle, Schema, Regeln)
- extract-prompt.txt: Extrahiere Objektdaten aus Rohtext
- describe-prompt.txt: Generiere Beschreibungstext aus extrahierten Daten

## De-Branding-Strategie

- Textbasierte Markennamen-Erkennung: Regex-Dictionary mit bekannten
  Bautrager-/Projektentwickler-Namen
- Automatische Schwärzung/Ersetzung durch {BRAND_NEUTRAL}
- KEINE Logo- oder Wasserzeichenerkennung im MVP
- Manuelle Freigabe aller de-brandeten Werte bevor Export moglich

## Simulation fur Maklertests (Pre-Ingest)

Da kein echter Ingest existiert, wird der Ablauf fur Maklertests simuliert:

1. Synthetische Fremdunterlage (foreign-brochure.json) als "Upload"
2. Vorbefullte strukturierte Daten mit erkennbarer Fremdmarke
3. Fremdmarke NUR in der Testunterlage, NIE im Ergebnis-Fixture
4. Teilnehmer pruft Daten, korrigiert Konflikte, wahlt eigenes Branding
5. Keine echten Kunden- oder Objektdaten

## Referenzbilder (realer Exposes)

Der Ordner reference-images/ enthalt Verweise auf reale, bereits ausgelieferte
Exposes zur Qualitatssicherung und als visuelle Zielvorgabe.

Hinweis: Die tatsachlichen Bilddateien liegen aus Datenschutzgrunden nicht im
Repository. Nur die Referenzliste (reference-images/README.md) ist enthalten.
