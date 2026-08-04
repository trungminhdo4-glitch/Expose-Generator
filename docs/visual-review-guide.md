# Visuelle PDF-Prüfung — Owner-Guide

Diese Anleitung beschreibt, wie der Owner die visuelle Qualität des
Exposé-PDFs prüft und das Ergebnis dokumentiert.

## Voraussetzung

Das visuelle Abnahmepaket wurde erzeugt:

```powershell
.\.venv\Scripts\python.exe -m expose_poc.visual_review_package
```

## Schritt 1: Kontaktansicht öffnen

Öffne folgende Datei im Browser:

```
outputs/prototype/contact_sheet.html
```

Die Kontaktansicht zeigt:
- Alle PDF-Seiten als Vorschaubilder (anklickbar zum Öffnen der Original-PNG)
- Metadaten: PDF-Hash, HTML-Hash, Daten-Hash, Szenario, Renderer-Version,
  Browser-Version, Seitenzahl, PDF-Dateigröße, Erstellungszeitpunkt
- Die Liste der acht Prüfkriterien

**Sicherstellen, dass der geprüfte PDF-Hash dem Review entspricht:**
In der Kontaktansicht ist der PDF-SHA-256-Hash unter "PDF SHA-256" ausgewiesen.
Öffne `outputs/prototype/visual_review.json` und prüfe, dass das Feld
`pdf_sha256` mit dem Hash in der Kontaktansicht übereinstimmt.

## Schritt 2: PDF öffnen

Öffne das PDF direkt:

```
outputs/prototype/reference_expose.pdf
```

Oder über die Kontaktansicht: klicke auf ein Seiten-Thumbnail.

## Schritt 3: Acht Kriterien prüfen

Gehe das PDF Seite für Seite durch. Prüfe jedes Kriterium:

| # | Kriterium | Worauf achten |
|---|---|---|
| 1 | Titelseite professionell | Cover wirkt ansprechend; Objektart, Adresse, Preis lesbar; keine schiefen oder abgeschnittenen Elemente |
| 2 | Texte nicht abgeschnitten | Kein Text endet mitten im Wort oder ragt über den Seitenrand |
| 3 | Bilder nicht verzerrt | Alle Bilder behalten ihre Proportionen; keine gestauchten oder gestreckten Darstellungen |
| 4 | Abstände konsistent | Einheitliche Ränder; keine ungewollten großen Lücken zwischen Abschnitten |
| 5 | Keine ungewollten Leerseiten | Jede Seite enthält Inhalt (Text oder Bilder); bei einer 8-seitigen Exposé-Struktur sollten alle 8 Seiten bedruckt sein |
| 6 | Header und Footer korrekt | Auf jeder Seite: Agenturname + Objektbezeichnung oben; Hinweis + Seitennummer unten; konsistent über alle Seiten |
| 7 | Energieangaben lesbar | Energieausweistabelle vollständig; Skala korrekt; Werte nicht abgeschnitten |
| 8 | Kontaktseite vollständig | Name, Agentur, Adresse, Telefon, E-Mail, Lizenzhinweis alle sichtbar und korrekt |

## Schritt 4: Befunde notieren

Öffne `outputs/prototype/visual_review.json` und trage Befunde ein.

**Prüfkriterien (`checks`):**
Jedes der acht Kriterien hat einen von vier Werten:
- `null` — noch nicht geprüft (Initialzustand)
- `"pass"` — Kriterium erfüllt, keine Beanstandung
- `"fail"` — Kriterium nicht erfüllt, siehe `findings`
- `"not_applicable"` — Kriterium für dieses PDF nicht anwendbar

**Befundliste (`findings`):**
Liste konkreter Beobachtungen als Text. Ein Eintrag pro Problem.
Beispiel: `"Seite 4: letzter Satz unter 'Lage' abgeschnitten"`

**Freitext (`notes`):**
Ergänzende Anmerkungen (optional).

**Beispiel einer teilweise ausgefüllten Review:**
```json
{
  "schema_version": "visual-review.v1",
  "status": "approved_with_findings",
  "scenario_id": "apartment",
  "pdf_sha256": "a1b2c3...",
  "checks": {
    "Titelseite professionell": "pass",
    "Texte nicht abgeschnitten": "fail",
    "Bilder nicht verzerrt": "pass",
    "Abstaende konsistent": "pass",
    "Keine ungewollten Leerseiten": "pass",
    "Header und Footer korrekt": "pass",
    "Energieangaben lesbar": "pass",
    "Kontaktseite vollstaendig": "pass"
  },
  "findings": [
    "Seite 4: letzter Satz unter 'Lage' auf ca. 3 Wörter abgeschnitten"
  ],
  "notes": "Grundsätzlich guter Eindruck. Titelseite sehr professionell."
}
```

## Schritt 5: Status setzen

Setze `status` auf einen der vier Werte:

| Status | Wann wählen |
|---|---|
| `pending` | Noch nicht geprüft (Initialzustand, NICHT vom Owner auf diesen Wert setzen) |
| `approved` | Alle acht Kriterien `pass` oder `not_applicable`; keine Beanstandungen |
| `approved_with_findings` | Grundsätzlich ok, aber eine oder mehrere konkrete Beanstandungen dokumentiert; Export kann trotzdem für Maklertests verwendet werden |
| `rejected` | Schwerwiegende Mängel (z. B. mehrere Leerseiten, Texte unlesbar, Bilder fehlen); Maklertests nicht ratsam vor Behebung |

## Schritt 6: Review-Datei speichern

Die Review-Datei ist `outputs/prototype/visual_review.json`.
Änderungen einfach speichern — die Datei wird durch den nächsten Lauf
von `visual_review_package` nur dann überschrieben, wenn sich der PDF-Hash
ändert. In diesem Fall wird der alte Review automatisch archiviert unter
`outputs/prototype/review_archive/visual_review_YYYYMMDD_HHMMSS.json`.

**Wichtig:** Setze vor dem Speichern `reviewed_at` auf den aktuellen
Zeitpunkt im ISO-Format (z. B. `"2026-08-04T18:00:00+02:00"`) und
`reviewed_by` auf dein Kürzel.

## Hash-Integrität prüfen

Um sicherzustellen, dass der von dir geprüfte PDF-Hash mit dem Review übereinstimmt:

```powershell
# Hash des referenzierten PDFs berechnen:
.\.venv\Scripts\python.exe -c "import hashlib; print(hashlib.sha256(open('outputs/prototype/reference_expose.pdf','rb').read()).hexdigest())"

# Hash in der Review-Datei anzeigen:
.\.venv\Scripts\python.exe -c "import json; r=json.load(open('outputs/prototype/visual_review.json')); print(r['pdf_sha256'])"
```

Beide Werte müssen identisch sein.

## Nach der Freigabe

Wenn der Status auf `approved` oder `approved_with_findings` gesetzt ist,
können die Maklertests beginnen. Das Review-Ergebnis dient als dokumentierte
Baseline, gegen die zukünftige Änderungen verglichen werden können.
