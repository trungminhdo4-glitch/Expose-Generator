# 03 — Themes (Kit-Entwurf)

**Status: VORSCHLAG.**

## Theme-Modell

Ein Theme ist eine JSON-Datei, die das visuelle Erscheinungsbild eines Exposes
definiert. Es wird im Tenant-Profil referenziert und pro Expose-Variante
(Kurz/Standard/Premium) konfiguriert.

## Theme-Struktur (vorgeschlagen)

```json
{
  "theme_id": "marin-gold-v2",
  "theme_version": "1.0.0",
  "name": "Marine & Gold",
  "fonts": {
    "display": "Georgia",
    "body": "Segoe UI"
  },
  "colors": {
    "primary": "#1F4E5F",
    "secondary": "#C8A165",
    "text": "#2B2B2B",
    "muted": "#6B6B6B",
    "background": "#FFFFFF",
    "accent_bg": "#F4F1EA"
  },
  "density": {
    "compact": { "margin_top": "12mm", "margin_side": "10mm", "font_h1": "28pt" },
    "normal": { "margin_top": "16mm", "margin_side": "14mm", "font_h1": "34pt" },
    "spacious": { "margin_top": "20mm", "margin_side": "18mm", "font_h1": "40pt" }
  },
  "overrides": {
    "allowed_fields": ["colors", "fonts", "density"],
    "blocked_fields": ["theme_id", "theme_version", "page_size"]
  }
}
```

## Kritische Designprinzipien

- Ein Theme darf Geometrie nicht andern (Seitenformat, Block-Anzahl sind fix)
- Density regelt Margin/Padding/Font-Groessen, nicht die Seitenzahl
- Override-Whitelist: Tenant darf nur explizit erlaubte Felder uberschreiben
- Fonts mussen OFL-lizenziert sein (SIL Open Font License)
- Keine Google Fonts-URLs im CSS; Font-Dateien lokal ausliefern

## Widerspruchshinweis

Die Theme-Dateien andern Margin/Density-Werte — dies steht im Widerspruch zur
Invariante "Theme darf Geometrie nicht andern". Siehe Reconciliation-Report.
