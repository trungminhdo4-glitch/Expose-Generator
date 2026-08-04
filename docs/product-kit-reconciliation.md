# Product-Kit Reconciliation — Phase 1D

**Datum:** 2026-08-04
**Kit:** docs/product-kit-v1/ (14 Dateien, SHA-256 in KIT-MANIFEST.json)
**Bestehender Prototyp:** 184 Tests bestanden, 1 Skip (WeasyPrint)
**Ersteller:** OpenCode (Senior Product Engineer)

---

## 1. Reconciliation-Matrix

| Abk. | Bedeutung |
|------|-----------|
| DIREKT | Direkt ubernehmen (bereits vorhanden oder trivial adaptierbar) |
| MAKLER | Erst nach Maklertest ubernehmen |
| ANWALT | Erst nach anwaltlicher Prufung ubernehmen |
| KORR | Technisch korrigieren (falsche Annahme) |
| VERTAG | Ablehnen oder vertagen (kein MVP-Scope oder Produktrisiko) |

### 1.1 Blockbibliothek

| Anforderung | Kit-Source | Kat. | Begrundung |
|-------------|-----------|------|------------|
| 6 Blocke MVP | MASTER_PROMPT | KORR | Kit listet "6 Blocke" aber zahlt 7 auf (inkl. Floorplan). Der bestehende Prototyp hat 9 Abschnitte (EXPECTED_SECTIONS). |
| Blockversionierung | 02-data-model | VERTAG | Kein nachgewiesener Bedarf. Erst wenn Makler aktiv Blockvarianten vergleicht. |
| Block-Reihenfolge (blocks[] mit order) | 02-data-model | MAKLER | Kit definiert blockseigene Reihenfolge (blocks[].order). Dies ist GETRENNT von der Medienreihenfolge (media[]/sort_order). Der bestehende Prototyp ordnet nur Bilder, nicht typisierte Dokumentblocke. Eine editierbare Blockreihenfolge wird erst implementiert, wenn Maklertests zeigen, dass sie gebraucht wird. |
| Kurzexpose (1-2 Seiten) | MASTER_PROMPT | MAKLER | Produkthypothese unvalidiert. Tests messen. |

### 1.2 Dokumentvarianten

| Anforderung | Kit-Source | Kat. | Begrundung |
|-------------|-----------|------|------------|
| 3 Varianten: kurz/standard/premium | MASTER_PROMPT, 02 | MAKLER | Unvalidiert. Benennung "premium" = Up-Sell. |
| Kurzexpose braucht Blocke ausserhalb MVP | MASTER_PROMPT/02 | KORR | Widerspruch W3: 2 Seiten + Pflichtblocke kaum realisierbar. |
| price.mode abhangig von Variante | 02-data-model | DIREKT | Plausibel; marketing_type verfeinert das. |

### 1.3 Theme-Modell

| Anforderung | Kit-Source | Kat. | Begrundung |
|-------------|-----------|------|------------|
| JSON-basiertes Theme | 03-themes, MASTER | DIREKT | Bestehend: DESIGN_TOKENS + COLOR_SCHEMES. |
| Theme darf Geometrie nicht andern | MASTER_PROMPT | KORR | Widerspruch W1: Density andert Margins -> Geometrie. |
| Density: compact/normal/spacious | 03-themes | KORR | Empfohlene Entscheidung: Theme darf Farben, Logo, Font-Familien und kontrollierte Markenwerte andern. Theme darf KEINE Margins, Seitengeometrie, Blockhohen oder Schriftgroessen andern. compact/normal/spacious waren ggf. separate versionierte Layoutvarianten, keine Theme-Werte. Endgultige Owner-Entscheidung offen. |
| Override-Whitelist | schema/theme, 03 | DIREKT | Gutes Sicherheitsprinzip. |
| OFL-Fonts nur lokal | 03-themes | DIREKT | Bereits eingehalten. |

### 1.4 Datenmodell

| Anforderung | Kit-Source | Kat. | Begrundung |
|-------------|-----------|------|------------|
| Provenance je Kernwert | 02, schema | DIREKT | Entscheidend fur Ingest-Qualitatsmessung. |
| Asset-IDs statt Dateipfade | 02 | DIREKT | Sicherheit: verhindert Path-Traversal. |
| UUID-Object-ID | 02 | DIREKT | Globale IDs; jetzt einfuhren spart Migration. |
| Price-Objekt (amount, currency, mode) | schema | DIREKT | Sauberer als price_eur int. |
| Energy.context | 02 | DIREKT | Relevant fur Energiepflichtfelder. |
| Genau ein Standardkontakt | 02 | DIREKT | Ein Hauptkontakt pro Tenant. |
| Usage-Ledger (getrennt) | 02 | VERTAG | Kein Usage-Tracking vor bezahltem Pilot. |
| ruleset_version (Pflicht) | schema | DIREKT | Compliance muss versioniert sein. |

### 1.5 Provenance

| Anforderung | Kit-Source | Kat. | Begrundung |
|-------------|-----------|------|------------|
| Provenance alle Kernwerte | schema, 02 | DIREKT | Zwingend fur Ingest-Qualitat. |
| Confidence-Score | 02 | MAKLER | Erst sinnvoll mit echtem LLM-Ingest. |
| Source-Taxonomie | 02 | DIREKT | manual/manual_override/llm_ingest/llm_copy/system_default. |

### 1.6 Compliance-Regeln

| Anforderung | Kit-Source | Kat. | Begrundung |
|-------------|-----------|------|------------|
| 41 Pflichtregeln | 04-compliance | ANWALT | Keine anwaltlich gepruft. |
| Compliance-Hard-Blocker | MASTER_PROMPT | ANWALT | Falsche Blockade -> Haftung. |
| Regelversionierung | 04 | DIREKT | Standard Engineering. |
| Regelstatus: draft/reviewed/approved | schema | DIREKT | Transparent. |
| Compliance-Check vor Export | MASTER_PROMPT | DIREKT | Bereits im Bestand: validate(). |

### 1.7 Ingest

| Anforderung | Kit-Source | Kat. | Begrundung |
|-------------|-----------|------|------------|
| PDF/DOCX-Upload -> LLM | 05-ingest | MAKLER | Zentrale These. Erst validieren, dann bauen. |
| Text-Extraktion (pdfplumber/docx) | 05 | VERTAG | Neue Deps. Nach validiertem Bedarf. |
| LLM-Ingest Prompt | prompts/ | MAKLER | Prompt-Qualitat muss getestet werden. |
| Vorbefullung Draft | 05 | MAKLER | Kern-Workflow; erst nach Test bauen. |

### 1.8 Copy-Engine

| Anforderung | Kit-Source | Kat. | Begrundung |
|-------------|-----------|------|------------|
| LLM generiert Texte | 05, prompts | MAKLER | Makler schreiben selbst um. Test: Vertrauen schaffen oder senken? |
| LLM-Copy-Qualitat prufbar | (nicht im Kit) | MAKLER | Metrik: Wie viele Makler korrigieren Texte? |

### 1.9 De-Branding

| Anforderung | Kit-Source | Kat. | Begrundung |
|-------------|-----------|------|------------|
| Textbasierte Markennamen-Erkennung | 05, 04 | MAKLER | Regex-Dictionary ungetestet. |
| Fremdmarken-Neutralisierung | MASTER, 05 | KORR | Widerspruch W10: XObject fur eigene Outputs irrelevant. |
| Logo-Erkennung ausgeschlossen | AGENTS_PATCH | DIREKT | Korrekt. |

### 1.10 Async Rendering

| Anforderung | Kit-Source | Kat. | Begrundung |
|-------------|-----------|------|------------|
| Redis Job-Queue | MASTER_PROMPT | VERTAG | Over-Engineering fur <50 PDFs/Tag. |
| Async API | 01-architecture | VERTAG | Async UX komplexer. |
| Render-Worker-Pool | MASTER_PROMPT | VERTAG | Kein Bedarf vor >10 Nutzern. |

### 1.11 Tenant-Modell

| Anforderung | Kit-Source | Kat. | Begrundung |
|-------------|-----------|------|------------|
| Multi-Tenant ab Tag 1 | MASTER, 01 | KORR | Designprinzip ok, aber kein Tenant ohne validierte These. |
| Tenant-Scoping Invariante | MASTER | KORR | Widerspruch W8: Pre-Pilot hat keine Tenants. |
| JWT mit tenant_id | 01 | VERTAG | Auth nicht vor Pilot. |

### 1.12 Usage-Modell, Pricing, GTM

| Anforderung | Kit-Source | Kat. | Begrundung |
|-------------|-----------|------|------------|
| PDF-Zahlung pro Monat | MASTER | VERTAG | Kein Tracking vor Pilot. |
| Pricing-Tiers | MASTER | VERTAG | Spekulation. |
| Stripe-Integration | MASTER | VERTAG | Kein Billing vor Zahlungsbereitschaft. |
| GTM: Zielgruppe "kleine Makler" | KIT-IMPORTFEHLER: 04_product-spec.md fehlt im Kit; einzige GTM-Quelle ist MASTER_PROMPT (Produktthese Z. 11-15) | MAKLER | Kit-Manifest listet 14 Dateien; 04_product-spec.md mit Abschnitt "Go-to-Market: die ersten 20 Kunden" wurde beim Kit-Import nicht eingeschlossen. Der Prefix "04" ist im Kit durch 04-compliance-rules.md belegt. Die Produktthese in MASTER_PROMPT (Z. 11-15) ist die de-facto-GTM-Aussage des Kits: Zielgruppe = kleine Immobilienmakler, Vertriebsansatz = Fremdunterlagen-Uberfuhrung als Einstieg. Dies sind unvalidierte Vertriebshypothesen, keine bestatigte Strategie. Keine automatische Kontaktaufnahme oder Vertriebsimplementierung. Erst Maklertests validieren die These. |

### 1.13 Teststrategie

| Anforderung | Kit-Source | Kat. | Begrundung |
|-------------|-----------|------|------------|
| Testbasis-Zahl | AGENTS.md | KORR | Aktuell 184+1. Keine hartkodierte Zahl. |
| Phase-2-Tests | (nicht im Kit) | VERTAG | Keine Teststrategie fur Ingest/Copy/Compliance. |

---

## 2. Bestatigte Widerspruche (Schritt 4)

### W1: Theme darf Geometrie nicht andern vs. Theme-Dateien andern Margin/Density

- **Typ:** Architekturwiderspruch
- **Quelle:** MASTER_PROMPT Invarianten vs. 03-themes.md, default-theme.json
- **Beschreibung:** Invariante verbietet Geometrieanderung, aber Density-Werte andern Margins (12/10mm vs 16/14mm vs 20/18mm) und Schriftgroessen. Margin-Anderung -> andere Seitenflache -> andere Seitenzahl bei gleicher Blockanzahl.
- **Empfehlung:** Theme darf Farben, Logo, Font-Familien und kontrollierte Markenwerte andern. Theme darf KEINE Margins, Seitengeometrie, Blockhohen oder Schriftgroessen andern. compact/normal/spacious waren separate versionierte Layoutvarianten, keine Theme-Werte. Endgultige Owner-Entscheidung offen.
- **Keine stille Auflosung** — Owner-Entscheidung notig.

### W2: Sechs angekundigte MVP-Blocke, sieben gelistet

- **Typ:** Zahlfehler (Dokumentation)
- **Quelle:** MASTER_PROMPT "6 Blocke" vs. Tabelle mit 7 (Cover, Facts, Description, Gallery, Energy, Floorplan, Contact)
- **Empfehlung:** Auf 7 korrigieren. Floorplan ist ein eigener Block.

### W3: Kurzexpose benotigt Blocke ausserhalb MVP-Build

- **Typ:** Anforderungslucke
- **Quelle:** MASTER_PROMPT vs. 02-data-model
- **Beschreibung:** Kurzexpose (1-2 Seiten) braucht Energy + Contact + Facts. Alle Pflichtblocke + 2 Seiten = kaum realisierbar. Keine Kurzexpose-Blockauswahl definiert.
- **Empfehlung:** Kurzexpose-Blockauswahl definieren ODER aus MVP streichen.

### W4: Aktuelle Testbasis 184+1 statt alter Zahl

- **Typ:** Aktualisierungsnotwendigkeit
- **Beschreibung:** Aktuelle Baseline: 184 passed, 1 skipped (WeasyPrint).
- **Empfehlung:** Keine hartkodierte erwartete Testzahl.

### W5: Bitgleicher PDF-Hash vs. plattformabhangiges Rendering

- **Typ:** Technische Unmoglichkeit (BESTATIGTER FEHLER)
- **Quelle:** MASTER_PROMPT Invarianten vs. AGENTS_PHASE2_PATCH
- **Beschreibung:** Chromium-basiertes Rendering kann plattformubergreifend keinen bitgleichen PDF-Hash liefern (Font-Metriken, GPU-Text-Rendering, Build-Unterschiede). Selbst identischer Chromium-Build auf Windows vs. Linux = unterschiedliche PDF-Hashes.
- **Empfehlung:** Anforderung STREICHEN. Ersetzen durch semantische Aquivalenzprufung (pypdf, wie im Bestand) oder Pixel-Vergleich mit Toleranz.
- **Einstufung:** Wird in keiner Form ubernommen.

### W6: Rechtssicherheitsbehauptung vs. ungeprufter Regelkatalog

- **Typ:** Rechtliches Risiko
- **Quelle:** MASTER_PROMPT vs. 04-compliance-rules
- **Beschreibung:** "41 gesetzliche Pflichtregeln" als Blockade-Grundlage, aber keine Regel hat Status "approved". Falsche Blockade = Haftungsfrage.
- **Empfehlung:** Alle BLOCKER-Regeln auf WARNING zuruckstufen bis zur anwaltlichen Prufung.

### W7: Phase-2-Vollausbau vs. geforderte Vorabvalidierung

- **Typ:** Scope-Konflikt
- **Quelle:** MASTER_PROMPT (12 Prinzipien, SaaS-Stack) vs. Aufgabe (nichts vor Validierung bauen)
- **Empfehlung:** Kit-Scope klar als "spateren Vorschlag" kennzeichnen (erledigt). Phase 2A auf Minimum reduzieren.

### W8: Tenant-Scoping Invariante vs. spat im Bauplan

- **Typ:** Architekturrisiko
- **Quelle:** MASTER_PROMPT vs. 01-architecture
- **Beschreibung:** "Ab Tag 1" aber Pre-Pilot hat keine Tenants. Design fur unvalidierte Anforderung = voreilige Abstraktion.
- **Empfehlung:** Designprinzip notieren, nicht vor validiertem Bedarf implementieren.

### W9: Unveranderliches Layout vs. Theme-Density

- **Typ:** Abhangig von W1
- **Quelle:** MASTER_PROMPT vs. 03-themes
- **Empfehlung:** Empfohlen: Density als separate Layoutvariante, nicht als Theme-Wert. Siehe W1.

### W10: Source-XObject-Neutralisierung vs. sauber neu gerenderter Output

- **Typ:** Technischer Kategorienfehler (BESTATIGTER FEHLER)
- **Quelle:** MASTER_PROMPT Invarianten vs. 05-ingest-pipeline
- **Beschreibung:** "Source-XObject-Neutralisierung" = PDF-Manipulation. Unser System rendert NEU (HTML -> Playwright -> PDF). Keine fremden XObjects. De-Branding findet auf DATENEBENE statt.
- **Empfehlung:** Invariante umformulieren: "Fremdmarken auf Datenebene entfernt; Output = vollstandig neu gerendertes PDF ohne fremde PDF-Objekte."

### W11: LLM-Hinweisgeber vs. LLM-basierter Versandblocker

- **Typ:** Designentscheidung
- **Quelle:** MASTER_PROMPT vs. 04-compliance-rules
- **Beschreibung:** LLM als Compliance-Erkenner + automatischer Export-Blocker = gefahrlich ohne Rechtsgrundlage.
- **Empfehlung:** LLM = Hinweisgeber. Blockade nur fur schema-validierbare Regeln.

---

## 3. Schema-Audit (Schritt 5)

### 3.1 Metaschema-Validierung

| Schema | Konform | Probleme |
|--------|---------|----------|
| expose-v2.schema.json | Bedingt | $ref in $defs ohne $id-Auflosung. Hinweis: rooms hat `type: "number"` (akzeptiert auch 3.5); `"integer"` wurde ganzzahlige Werte ohne Dezimalpunkt erzwingen. Da halbe Zimmer fachlich zulassig sind, ist `number` passend. Die fachliche Plausibilitat wird separat in der Python-Validierung gepruft. |
| theme.schema.json | Bedingt | font_h1/h2/body_size ohne pattern-Constraint |

### 3.2 Fixture-Validierung

foreign-brochure.json vs. expose-v2.schema.json:

| Feld | Status |
|------|--------|
| object_id | FEHLT (UUID required) |
| tenant_id | FEHLT (UUID required) |
| ruleset_version | FEHLT (required) |
| blocks | FEHLT (required array) |
| compliance | FEHLT (required object) |
| provenance | FEHLT (required object) |
| source_material, debranded_data | ZUSATZLICHE Properties (additionalProperties: false) |

**Beabsichtigt:** Fixture ist Rohtext vor Schema-Normalisierung.

### 3.3 Patch-Vorschlag

Empfohlen, nicht implementiert:

1. `additionalProperties: false` auf allen Unterobjekten — bereits im Schema. OK.
2. `ruleset_version` Pflichtfeld — bereits in `required`. OK.
3. Asset-IDs mit Pattern `^asset-[a-f0-9]{8}$` — bereits umgesetzt. OK.
4. Provenance auf ALLE Kernwerte ausweiten (nicht nur features). PATCH: `$defs/provenance` + $ref.
5. Cross-Field-Validierung (Python): price.mode vs. document_variant, energy.context vs. Pflichtfelder, is_default count, media[].order Kontinuitat.
6. Eindeutige IDs (block_id, asset_id) — Python-Check.
7. Medien-Referenzen — Storage-Layer-Check.
8. price.mode von marketing_type ableiten, nicht von document_variant.
9. Energiepflichtfelder abhangig von energy.context.
10. Usage-Ledger NICHT ins Expose-Schema integrieren. OK.
11. Genau ein Standardkontakt: Tenant-Service-Logik.
12. Theme-Override-Whitelist: Merge respektiert allowed_fields.
13. Regelwerks-Status draft/reviewed/approved. OK.

**Keine Migration implementiert.**

---

## 4. Compliance-Klassifizierung (Schritt 6)

Alle 41 Regeln klassifiziert (10 exemplarisch dokumentiert + 31 analog):

| Regel-ID | Severity (Kit) | Vorgeschlagene Kategorie | Rechtsprufung notig | Darf vor Prufung blockieren |
|----------|---------------|-------------------------|---------------------|----------------------------|
| COMPL-001 | BLOCKER | legal_candidate | Ja (GEG SS 79-88) | NEIN |
| COMPL-002 | BLOCKER | legal_candidate | Ja (EnEV SS 16a) | NEIN |
| COMPL-003 | BLOCKER | legal_candidate | Ja (EnEV SS 16b) | NEIN |
| COMPL-004 | BLOCKER | legal_candidate | Ja (GEG) | NEIN |
| COMPL-005 | WARNING | product_policy | Teilweise | NEIN |
| COMPL-006 | BLOCKER | product_policy | Ja (PaAngV) | NEIN |
| COMPL-007 | BLOCKER | product_policy | Ja (PaAngV) | NEIN |
| COMPL-008 | BLOCKER | product_policy | Ja | NEIN |
| COMPL-009 | WARNING | quality_hint | Nein | NEIN |
| COMPL-010 | INFO | quality_hint | Nein | NEIN |
| COMPL-036 | WARNING | debranding_integrity | Nein | NEIN |
| COMPL-037 | BLOCKER | legal_candidate | Ja (MaklerGewO) | NEIN |
| COMPL-038 | BLOCKER | product_policy | Nein | JA (im Bestand BLOCKER) |
| COMPL-039 | INFO | legal_candidate | Ja | NEIN |
| COMPL-040 | BLOCKER | product_policy | Nein | JA (im Bestand Pflichtfeld) |
| COMPL-041 | BLOCKER | legal_candidate | Ja (DSGVO) | NEIN |

**Zusammenfassung der 41 Regeln (vollstandige Klassifizierung in docs/product-kit-compliance-classification.csv):**

- 23 (56%): legal_candidate — brauchen anwaltliche Prufung
- 10 (24%): product_policy — Owner-Produktentscheidung
- 7 (17%): quality_hint — reine Qualitatsverbesserung
- 1 (2%): debranding_integrity — Produktintegritat

**Differenziertes Blockade-Modell:**

- `legal_candidate`: vor anwaltlicher Freigabe kein juristisch begrundeter Blocker. Rechtskandidaten erscheinen bis zur Freigabe nur als Hinweise oder quittierbare Warnungen.
- `product_policy`: darf nach ausdrucklicher Owner-Entscheidung deterministisch blockieren (z. B. fehlendes Pflichtfeld wie licence_note).
- `debranding_integrity`: darf bei eindeutig bestatigtem Fremdbranding blockieren (z. B. unveranderter Bautrager-Name im Bezirksfeld).
- `quality_hint`: blockiert nie.
- Schema- und Datenintegritatsfehler (leeres Pflichtfeld, falscher Typ, ungultiger Wertebereich) durfen unabhangig von der Kategorie blockieren — sie sind technische, keine rechtlichen Blocker.

**Produktwortlaut bis zur anwaltlichen Freigabe:**
"Hinweisfunktion und Vollstandigkeitsprufung, keine Rechtsberatung oder Rechtsprufung."

---

## 5. Maklertest-Szenario: Fremdunterlage (Schritt 7)

### Szenario 4: Fremdunterlage in eigenes Expose uberfuhren

**Simulationsmodus (kein echter Ingest).** Siehe separaten Leitfaden-Auszug unten.

Siehe Szenario-Daten in `docs/product-kit-v1/fixtures/foreign-brochure.json`

**Arbeitsauftrag (fur Teilnehmer):**

"Ein Bautrager hat Ihnen die Unterlagen fur eine Neubauwohnung geschickt.
Die Daten wurden bereits extrahiert und in das Formular ubertragen.

1. Prufen Sie die extrahierten Daten auf Richtigkeit.
2. Korrigieren Sie Fremdmarken-Hinweise.
3. Ersetzen Sie fremde Markennamen und Kontaktdaten durch Ihre fiktiven Angaben.
4. Wahlen Sie ein Farbschema fur Ihre fiktive Marke.
5. Schreiben Sie einen eigenen Beschreibungstext.
6. Legen Sie Titelbild und Bilder-Reihenfolge fest.
7. Exportieren Sie ein druckfertiges PDF."

**Zusatzliche Messpunkte (Szenario 4):**

- foreign_workflow_frequency: "Wie oft arbeiten Sie mit Fremdunterlagen?"
- current_time_per_object_min: "Zeit heute pro Objekt?"
- current_tools: "Welche Werkzeuge verwenden Sie?"
- biggest_pain_point: "GroBter Aufwand? (Datenerfassung/Texte/Bilder/Branding/Layout)"
- rebranding_vs_data: "Rebranding oder Datenerfassung groBerer Schmerz?"
- auto_import_trust: "Wurde automatischer Import Vertrauen schaffen oder senken?"
- manual_confirmation_fields: "Welche Angaben immer manuell bestatigen?"
- willing_four_week_pilot: "Teilnahme an vierwochigem Pilot?"
- willing_branding_setup_pay: "Bezahlung fur einmaliges Marken-Setup?"

**Keine Preisanker nennen** vor der offenen Frage zur Zahlungsbereitschaft.

---

## 6. Entscheidungs-Gates fur Phase 2A (Schritt 8)

Phase 2A nur empfohlen nach >= 3 beaufsichtigten Tests:

| Gate | Metrik | Schwellwert | Nichterfullung -> |
|------|--------|-------------|-------------------|
| G1 | Fremdunterlagen-Nutzung | >= 2 arbeiten regelmaBig damit | Keine Ingest-Implementierung |
| G2 | Zeitaufwand | >= 2 geben glaubhaft >= 90 Min./Objekt an | Anderer Use Case prufen |
| G3 | Zweiter Pilot | >= 2 sagen weiteren Pilot zu | Produkt hat kein Zugpferd |
| G4 | Marken-Setup | >= 1 Interesse an bezahltem Setup | Branding zuruckstellen |
| G5 | Formular-Workflow | Alle schlieBen ohne blockierende Probleme ab | Erst Usability fixen |

Bei Nichterfullung:

- Keine Multi-Tenant-/Ingest-Implementierung.
- Ursache analysieren (falsche Zielgruppe? Falscher Kaufausloser?).
- Zielgruppe oder These neu bewerten.
- Alternative Use Cases erwagen.

---

## 7. Phase-2A-Vorschlag (Schritt 9)

**NICHT jetzt implementieren.** Maximal zulassig:

| Komponente | Umfang |
|-----------|--------|
| Expose-v2-Domanenmodell | Versioniert, mit Provenance + Asset-IDs |
| Blockregistry | Genau 3 bewiesene Blocke |
| Theme | Ein festes OFL-Theme |
| Synthetisches Fixture | Migration auf v2 |
| Playwright-Renderer | Bestehender Pfad, unverandert |

Nicht in Phase 2A:

- Keine Auth, keine DB, kein LLM, kein Billing
- Keine Compliance-Hard-Blocker, keine Queue
- Keine neuen Dependencies

---

## 8. Ausdrucklich vertagte Komponenten

1. Multi-Tenancy (PostgreSQL, RLS, Redis-Scoping)
2. Authentifizierung (OAuth2, JWT)
3. LLM-Ingest und LLM-Copy
4. De-Branding Engine
5. Async Rendering / Redis Queue
6. Billing / Stripe
7. Usage-Modell / Pricing-Tiers
8. Docker / Container-Deployment
9. Compliance-Hard-Blocker (anwaltliche Prufung ausstehend)
10. Wasserzeichen- / Logoerkennung
11. Cloud-Deployment

---

## 9. Nachster Schritt

**Menschliche visuelle Freigabe (Owner-Gate)** gem. docs/visual-review-guide.md,
dann Durchfuhrung der Maklertests mit den Szenarien 1-4.

Phase-2-Build erst nach Gate-Erfullung (Abschnitt 6).

---

## Anhang: Kit-Integritat

SHA-256 aller Kit-Dateien dokumentiert in:
`docs/product-kit-v1/KIT-MANIFEST.json`
