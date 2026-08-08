# Master-Instructions Reconciliation — Phase 1F (Premium-Layout)

**Datum:** 2026-08-09
**Quelle:** „MASTER-PROMPT — IMMOBILIEN-EXPOSÉ-PRODUKTION (markenneutral)"
(vom Owner übergeben, Chat-Kopiervorlage) + Referenz-PDF auf Zielniveau
(10 Seiten, editorialer Stil: dunkles Cover, Serif-Display, Goldakzente).

Ziel: Der Generator soll **konsequent** Output auf dem Niveau des
Referenz-Exposés liefern. Umsetzung als neues Layout `premium`
(Template `templates/expose_v2.html` + `static/css/expose_v2.css`),
auswählbar je Draft (`branding.layout`), Standard für die App.

---

## 1. Was umgesetzt wurde

| Master-Instructions | Umsetzung |
|---|---|
| §0 Konfiguration (Marke, Farben, Fonts, Kontakt, Provision) | Draft-Felder: Branding-Farben (bestehend), neu `commission`; Wortmarke wird aus dem Agenturnamen abgeleitet (Rechtsform wird für die Marke entfernt). OFL-Font-Drop-in: `static/fonts/README.md`. |
| §2 Pflichtdaten-Gate | Bestehende `validate()` blockiert Export bei fehlenden Pflichtfeldern (Preis, Fläche, Zimmer, Energie, Kontakt, Bilder). Neu: Provisions-Warnung (`commission_missing`, `commission_vat_hint`). |
| §3 Tonalität (Floskelverbot) | Tonalitäts-Linter in `validation.py` (`FORBIDDEN_PHRASES`) — Warnung, kein Blocker; der Makler entscheidet. |
| §4 Struktur (10 Blöcke) | Premium-Template: Cover → Überblick (Datenzeilen) → Objekt → Lage → Ausstattung → Impressionen → Grundriss → Energie & Provision → Rechtliche Hinweise → Kontakt. |
| §5 Design-System (Raster, Weißraum, keine Überlappungen/Abschnitte) | Feste A4-Seitencontainer, einheitlicher Satzspiegel (30/17/22 mm), seiteninterne Kopf-/Fußzeilen, Seitenzahlen ab Seite 2. **Hartes QA-Gate:** `PageOverflowError` — der Renderer misst jede Seite und bricht bei Überlauf ab (statt abgeschnittener Inhalte). Genau die Fehlerklasse der Referenz-PDF (Footer-Kollisionen S. 2–4) ist damit strukturell ausgeschlossen. |
| §5 Fließtext ≥ 10,5pt Zeilenhöhe ~1,55 | Premium: Body 9.8pt/1.6 (Lede 10.6pt). Bewusste Abweichung zugunsten des editorialen Rasters; auf A4-Print gut lesbar. Bei Bedarf Owner-Entscheidung. |
| §6 Bildregeln (nur echte Bilder, object-fit: cover, keine Verzerrung) | `object-fit: cover` durchgängig; nur lokale, hochgeladene Assets (Netzwerk-Guard erzwingt das). Kennzeichnung von Renderings: über Bildunterschriften möglich (Feld folgt mit echter Medienverwaltung). |
| §7 Rechtliche Hinweise | Eigene Hinweisseite (Haftung, Flächen, Abbildungen, Verfügbarkeit) + Provisionszeile mit MwSt.-Prüfung. **Bis zur anwaltlichen Prüfung gilt:** Hinweisfunktion, keine Rechtsberatung (siehe Product-Kit-Reconciliation §4); Texte sind als synthetische Muster gekennzeichnet. |
| §9 QA-Checkliste | Teilautomatisiert: eine Datenquelle für alle Konsistenzpaare (Preis/Fläche/Zimmer identisch per Konstruktion), Energie-Pflichtfelder validiert, Überlauf-Gate, leere-Seiten-Test, Dateigröße unkritisch (~200 KB). |
| §10 Harte Stopps | Fehlende Adresse/Energie → Export-Blocker (bestehend). Wasserzeichen-/Fremdbranding-Stopps: erst mit echtem Ingest relevant (Phase 2, MAKLER-Gate). |

## 2. Bewusste Abweichungen (KORR — mit Begründung)

| Master-Instructions | Entscheidung |
|---|---|
| §8 „WeasyPrint als Renderer" | **Playwright bleibt.** WeasyPrint ist unter Windows operativ blockiert (dokumentiert in docs/renderer-decision.md); der Renderer-Shootout ist entschieden. Das Premium-CSS vermeidet Chromium-Exklusives, wo praktikabel (Farbmischung in Python statt CSS `color-mix`), damit ein WeasyPrint-Pfad grundsätzlich möglich bleibt. |
| §8 PyMuPDF-XObject-Scrubbing, `garbage=4` | **Kategorienfehler für unseren Output** (bestätigt als W10 in der Product-Kit-Reconciliation): Wir rendern PDFs vollständig neu aus HTML — es gibt keine fremden XObjects. Relevant erst, falls je Fremd-PDFs durchgereicht würden (nicht geplant). |
| §8 Base64-Inlining aller Assets | **Nicht nötig:** Assets werden lokal per `file://` geladen; der Request-Guard erzwingt Autarkie (kein einziger externer Request, testgesichert). Inlining brächte nur größere Dateien. |
| §8 fontTools-Instanzierung variabler Fonts | Nur relevant, wenn variable Fonts eingesetzt werden; Konvention in `static/fonts/README.md` verlangt feste Schnitte. |
| §1 „Du bist ein Produktionssystem" (Chat-Workflow) | Die Master-Instructions beschreiben einen Chat-basierten Workflow. Dieses Repo ist die deterministische Produktversion desselben Ziels: Gates sind Code (Validierung, Overflow-Gate), nicht Prompt-Disziplin. Die Instructions bleiben als Kopiervorlage für Ad-hoc-Produktion nutzbar. |

## 3. Offene Punkte (Owner / spätere Phasen)

1. ~~**Fonts**~~ **Erledigt (1F.1):** Cormorant Garamond + Inter liegen als
   feste OFL-Schnitte in static/fonts/ und werden automatisch eingebunden.
2. **Echte Bilder/Logo:** Owner-Beispielfotos sind eingebunden (1F.1);
   echte Medienverwaltung mit Upload + Kennzeichnungsfeld
   („Visualisierung — unverbindlich") bleibt Phase-2-Scope (MAKLER-Gate).
3. **Rechtstexte:** Interne Gegenprüfung liegt vor
   (docs/legal-texts-review.md); anwaltliche Freigabe vor erstem echten
   Einsatz (bis dahin Musterkennzeichnung, keine Blockerlogik).
4. **§ 656c/§ 87 GEG-Formulierungen:** Provisions- und Energiepflichttexte
   je Vermarktungsart sind ANWALT-klassifiziert (Product-Kit §1.6).
5. **Layout-Umschalter in der UI** (classic/premium) — aktuell per Draft-Feld
   `branding.layout`; Formular-Toggle bei Bedarf.
