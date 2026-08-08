### 2026-08-04 - Experiment 3: PDF-Renderer-Shootout (Playwright vs. WeasyPrint)
| Feld | Wert |
|---|---|
| Agent | OpenCode |
| Task | POC-Experiment: Exposé-PDF aus JSON+HTML/CSS mit Playwright (msedge) vs. WeasyPrint; Messung, Tests, Entscheidungsbericht |
| Commit | - (kein Git-Repo; keine Commits ohne Freigabe) |
| Ergebnis | OK. 30 Tests bestanden, 1 erwarteter Skip (WeasyPrint operativ blockiert: Pango/GTK-DLLs fehlen, Owner-Gate verhindert Systeminstallation). Playwright: Cold 2,17 s, Warm-Median 0,676 s, 8 Seiten, 184,7 KB PDF, alle semantischen Checks gruen. Empfehlung: Playwright. Details: docs/renderer-decision.md |

### 2026-08-04 15:20 - Phase 1B: Lokaler klickbarer Workflow-Prototyp
| Feld | Wert |
|---|---|
| Agent | OpenCode |
| Task | FastAPI+Vanilla-JS-Prototyp: Objektdaten-Formular, Medien/Branding, Live-Vorschau, validierter PDF-Export, atomisches JSON-Workspace, Reset, 62 neue Tests, Makler-Testleitfaden |
| Commit | - (kein Git-Repo; keine Commits ohne Freigabe) |
| Ergebnis | OK. 92 Tests bestanden + 1 erwarteter Skip (WeasyPrint). Echter Export ueber die API: 8 Seiten, Semantik ok, ~2,4-3,4 s inkl. Browserstart. Eine HTML-Quelle fuer Vorschau und PDF. Offenes Owner-Gate: visuelle Sichtpruefung der PDF-PNGs (Modell ohne Bild-Input); Pixel-Hilfsmetriken identisch zum PoC (keine Regression). Bekannter Bug gefixt: Export-HTML muss im outputs-Root liegen (relative Assets), sonst 3 statt 8 Seiten. Details: README.md |

### 2026-08-04 17:45 - Phase 1C: Pre-Pilot-Haertung und Maklertest-Paket
| Feld | Wert |
|---|---|
| Agent | OpenCode |
| Task | 6 Korrekturen fuer beaufsichtigte Maklertests: Energieklassen A+..H, Features ohne Mindestanzahl, flexible Kontaktvalidierung, 3 synthetische Szenarien, Session-Isolation, strukturierter Beobachtungsbogen, visuelles Owner-Gate, Testmodus |
| Commit | - (kein Git-Repo; keine Commits ohne Freigabe) |
| Ergebnis | OK. 165 Tests bestanden + 1 erwarteter Skip (WeasyPrint). 73 neue Phase-1C-Tests. Keine Regression in bestehenden 92 Tests. Git-Baseline-Vorschlag (.gitignore) angelegt; kein git init ohne Owner-Freigabe. Naechster Schritt: beaufsichtigte Maklertests mit `--test-session test-001 --scenario apartment`.

### 2026-08-04 18:00 - Phase 1C.1: Visuelles Abnahmepaket
| Feld | Wert |
|---|---|
| Agent | OpenCode |
| Task | Referenz-PDF aus Apartment-Szenario, 8-seitige PNG-Rasterung, vollstaendige Kontaktansicht mit Hashes/Metadaten, Review-JSON mit 8 Kriterien (alle null), Archive bei Hash-Aenderung, visual_review_package CLI, Owner-Guide |
| Commit | - (kein Git-Repo; keine Commits ohne Freigabe) |
| Ergebnis | OK. 185 Tests collected, 184 passed + 1 Skip. 19 neue Phase-1C.1-Tests. Referenz-PDF 8 Seiten, 178.6 KB, SHA-256: f104aadc... Kontaktansicht: outputs/prototype/contact_sheet.html. Review: pending. Naechster Schritt: Owner-Sichtpruefung gemaess docs/visual-review-guide.md.

### 2026-08-04 20:00 - Phase 1D: Produktions-Kit Reconciliation
| Feld | Wert |
|---|---|
| Agent | OpenCode |
| Task | Produkt-Kit (14 Dateien) als Vorschlag abgelegt, vollstandig reconciliert: 55 Anforderungen klassifiziert (DIREKT/MAKLER/ANWALT/KORR/VERTAG), 11 Widerspruche erfasst, Schema-Audit + Patch-Vorschlag, 41 Compliance-Regeln klassifiziert (39% legal_candidate), Maklertest um Rebranding-Szenario erweitert, 5 Entscheidungs-Gates fur Phase 2A definiert |
| Commit | - (kein Git-Repo) |
| Ergebnis | OK. 212 Tests passed + 1 Skip. 28 neue Phase-1D-Kit-Integritatstests. Keine neuen Features implementiert. Kit SHA-256 in KIT-MANIFEST.json. Nachster Schritt: Owner-Sichtprufung + Maklertests.

### 2026-08-04 20:30 - Phase 1D.1: Reconciliation-Korrektur und Baseline-Vorbereitung
| Feld | Wert |
|---|---|
| Agent | OpenCode |
| Task | 6 Korrekturen am Reconciliation-Bericht: JSON-Schema-number-Fix, GTM-Referenz korrigiert, Block-/Medienreihenfolge getrennt, Theme-Density auf KORR, Compliance-Blockade-Modell differenziert, vollstandige 41-Regel-CSV erstellt. 44 neue Tests + Konsistenzprufung. |
| Commit | - (kein Git-Repo) |
| Ergebnis | OK. 228 Tests passed + 1 Skip. Kit-Hashes unverandert. Kein Produktcode geandert. Offene Owner-Entscheidung: Theme-Geometrie. Nachster Schritt: Visuelle Owner-Freigabe + Maklertests (Szenarien 1-4).

### 2026-08-04 22:00 - FINAL PRE-PILOT: Visuelle Freigabe, Git-Baseline, Maklertests, Gate-Auswertung
| Feld | Wert |
|---|---|
| Agent | OpenCode |
| Task | Finales Pre-Pilot-Paket: Baseline-Test (228+1), GTM-Referenz-Korrektur, ADR-Theme-Layout-Trennung, visuelles Review-Paket erzeugt, Owner-Gate gepruft (pending), Maklertest-Paket (4 Szenarien + Session-Kommandos) vorbereitet, Gate-Auswertung (insufficient_evidence), Abschlussbericht |
| Commit | - (Git-Baseline blockiert durch pending visual review) |
| Ergebnis | WARN. 228 Tests passed + 1 Skip. Visuelles Review-Paket reproduziert (8 Seiten, PDF-Hash 0cf69d21...). ADR-theme-layout-separation erstellt. GTM-Referenz korrigiert (MASTER_PROMPT ist einzige GTM-Quelle im Kit; kein separates Produktspezifikations-Dokument). Maklertest-Paket fertig (4 Session-IDs, 4 Szenarien). Phase 2A GESPERRT: 0 von 3 benotigten Maklertests durchgefuhrt. Naechster Schritt: Owner-Sichtprufung (outputs/prototype/visual_review.json), dann Git-Baseline, dann Makler-Testsessions starten. |

### 2026-08-09 - Phase 1F: Premium-Layout auf Referenzniveau
| Feld | Wert |
|---|---|
| Agent | Claude Code |
| Task | Zweites Layout "premium" nach Owner-Referenz (Nobilis-Exposé) + Master-Instructions: expose_v2-Template/CSS (10 feste A4-Seiten, dunkles Cover, Serif-Display, Goldakzente, Datenzeilen), Full-Bleed-Rendering mit Ueberlauf-QA-Gate, Draft-Felder commission/branding.layout, Tonalitaets-Linter, OFL-Font-Drop-in, Master-Instructions-Reconciliation, 38 neue Tests |
| Commit | - (keine Commits ohne Owner-Freigabe) |
| Ergebnis | OK. 283 passed + 1 Skip (WeasyPrint) + 2 bekannte Kit-Hash-Fehler (Manifest veraltet, Owner-Entscheidung offen, unabhaengig von 1F). Premium-PDF: 10 Seiten, ~1,9 s, kein Ueberlauf, keine externen Requests. Fehlerklasse der Referenz-PDF (Footer-Kollisionen) strukturell ausgeschlossen. Naechster Schritt: OFL-Fonts einlegen (Cormorant/Inter), Owner-Sichtpruefung, Maklertests. |

### 2026-08-09 - Phase 1F.1: Fonts, Beispielfotos, Rechtstext-Gegenpruefung, Kit-Rebaseline
| Feld | Wert |
|---|---|
| Agent | Claude Code |
| Task | OFL-Fonts (Cormorant Garamond + Inter, fontTools-instanzierte feste Schnitte inkl. Lizenzen), 6 Owner-Beispielfotos aus dem Referenz-Expose als Standard-Medien (Grundriss bleibt Platzhalter), GEG/PAngV-Fixes im Premium-Layout (dynamisches Energie-Wertlabel, Baujahr im Energieblock, Miet-Labels), Rechtstext-Inventar + Anwalts-Prueffragen (docs/legal-texts-review.md), KIT-MANIFEST-Rebaseline, Modell akzeptiert .jpg |
| Commit | Phase-1F-Commit (Owner-Freigabe vom 2026-08-09) |
| Ergebnis | OK. 288 passed + 1 Skip, 0 Fehler. Premium-PDF final: 10 Seiten, ~2,1 s, 716 KB (mailfaehig), Cormorant/Inter aktiv, echte Fotos. Naechster Schritt: Anwalts-Freigabe der Rechtstexte, Owner-Sichtpruefung, Maklertests (Szenarien 1-4). |
