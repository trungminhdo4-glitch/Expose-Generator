# Nutzer-Testleitfaden — lokaler Exposé-Prototyp (Phase 1C, Pre-Pilot)

Ziel: Mit 3–5 Immobilienmaklern testen, ob der lokale Workflow
(Objektdaten → Bilder/Branding → Vorschau → PDF-Export) verständlich ist
und wo er überflüssige Eingaben oder fehlende Funktionen hat.

**Grundregel für die Testleitung:** Keine suggestive Fragen. Nicht
vorformulieren, wie etwas „eigentlich" funktionieren sollte. Erst beobachten,
dann nachfragen. Dem Testenden nichts aus der Hand nehmen.

## Datenschutz (verbindlich)

- **Keine echten Immobilien- oder Kundendaten** in den Tests verwenden.
- Drei synthetische Testszenarien werden mitgeliefert (siehe unten).
- Alle Szenarien verwenden ausschließlich fiktive Adressen, Namen,
  Telefonnummern und E-Mail-Adressen unter `.example`.
- Keine Eigentümer- oder Interessentendaten erfassen.
- Keine Bildschirmaufzeichnung oder Audioaufnahme ohne separate,
  dokumentierte Einwilligung.
- Testergebnisse werden unter anonymer Session-ID gespeichert; keine
  Klarnamen, Unternehmen, E-Mail-Adressen oder Telefonnummern im
  Ergebnisschema.
- Ein späterer Test mit echten Objektdaten wäre eine eigene Phase mit
  separatem Datenschutz- und Löschkonzept.

## Vorbereitung (Testleitung)

1. Gewünschtes Szenario auswählen und Session starten:
   ```powershell
   cd "D:\Expose Generator"
   .\.venv\Scripts\python.exe run_app.py --test-session test-001 --scenario apartment
   # Browser: http://127.0.0.1:8765
   ```

   Verfügbare Szenarien: `apartment`, `house`, `rental`

2. Beobachtungsbogen bereitlegen (Schema: `src/expose_app/result_schema.py`).
3. Stoppuhr bereitlegen.
4. Erklären: „Sie sehen einen frühen Entwurf. Es gibt keine falschen Klicks.
   Sagen Sie laut, was Sie erwarten würden."
5. Session wird automatisch isoliert; Reset betrifft nur die aktuelle Session.

## Testszenarien

### Szenario 1: Eigentumswohnung in Berlin (`apartment`)

**Ausgangsdaten (teilweise vorausgefüllt):**

| Feld | Wert |
|---|---|
| Objektart | Eigentumswohnung |
| Vermarktungsart | Kauf |
| Adresse | Musterweg 42, 12047 Berlin (fiktiv) |
| Bezirk | Neukölln-Fiktiv |
| Kaufpreis | 385.000 EUR |
| Wohnfläche | 72 m² |
| Zimmer | 3 |
| Baujahr | 2015 |
| Etage | 2. OG |
| Zustand | Gut |
| Energieausweis | Verbrauchsausweis, Klasse C, 110 kWh/(m²·a), Erdgas, gültig bis 2028-06 |
| Ausstattung | Einbauküche, Balkon, Aufzug, Kellerabteil |

**Fehlende Angaben (absichtlich):** Titel, Beschreibung, Lagebeschreibung,
Kontaktdaten.

**Arbeitsauftrag:** „Bitte ergänzen Sie die fehlenden Angaben mit fiktiven
Daten. Füllen Sie die Kontaktdaten mit einem frei erfundenen Namen und
einer E-Mail-Adresse unter `.example` (z. B. `test@makler.example`).
Schreiben Sie einen kurzen Beschreibungstext und legen Sie Reihenfolge
und Titelbild der Bilder nach eigenem Ermessen fest. Ziel: ein
druckfertiges PDF."

### Szenario 2: Einfamilienhaus im Berliner Umland (`house`)

**Ausgangsdaten (teilweise vorausgefüllt):**

| Feld | Wert |
|---|---|
| Objektart | Wohnhaus |
| Vermarktungsart | Kauf |
| Adresse | Am Waldrand 8, 14532 Kleinmachnow-Fiktiv |
| Bezirk | Potsdam-Mittelmark-Fiktiv |
| Kaufpreis | 680.000 EUR |
| Wohnfläche | 145 m² |
| Grundstück | 920 m² |
| Zimmer | 5 |
| Baujahr | 2003 |
| Etage | 0 (EG) |
| Zustand | Modernisiert |
| Energieausweis | Bedarfsausweis, Klasse D, 145 kWh/(m²·a), Fernwärme, gültig bis 2029-11 |

**Fehlende Angaben (absichtlich):** Beschreibung, Ausstattungsmerkmale,
Kontaktdaten.

**Arbeitsauftrag:** „Bitte ergänzen Sie die fehlenden Angaben mit fiktiven
Daten. Tragen Sie 3–6 fiktive Ausstattungsmerkmale ein und füllen Sie die
Kontaktdaten mit frei erfundenen Angaben. Legen Sie Reihenfolge und
Titelbild der Bilder nach eigenem Ermessen fest. Ziel: ein druckfertiges PDF."

### Szenario 3: Mietwohnung in Berlin (`rental`)

**Ausgangsdaten (teilweise vorausgefüllt):**

| Feld | Wert |
|---|---|
| Objektart | Eigentumswohnung |
| Vermarktungsart | Miete |
| Adresse | Kaiserdamm 100, 14057 Berlin (fiktiv) |
| Bezirk | Charlottenburg-Fiktiv |
| Mietpreis | 1.450 EUR (Kaltmiete) |
| Wohnfläche | 58 m² |
| Zimmer | 2 |
| Baujahr | 1968 |
| Etage | 1. OG |
| Zustand | Gut |
| Energieausweis | Verbrauchsausweis, Klasse F, 195 kWh/(m²·a), Erdgas, gültig bis 2027-03 |
| Ausstattung | Dielenboden, Hohe Decken, Südausrichtung |

**Fehlende Angaben (absichtlich):** Titel, Beschreibung, Lagebeschreibung,
Kontaktdaten.

**Arbeitsauftrag:** „Bitte ergänzen Sie die fehlenden Angaben mit fiktiven
Daten. Schreiben Sie einen kurzen Beschreibungstext und eine
Lagebeschreibung. Füllen Sie die Kontaktdaten mit frei erfundenen Angaben.
Legen Sie Reihenfolge und Titelbild der Bilder nach eigenem Ermessen fest.
Ziel: ein druckfertiges PDF."

### Szenario 4: Fremdunterlage in eigenes Expose uberfuhren (`rebranding`)

**Simulationsmodus (kein echter Ingest).** Eine synthetische
Fremdunterlage (Bautrager-Prospekt) liegt als vorbefulltes Draft-Formular
vor. Fremdmarken-Hinweise sind in der Testunterlage sichtbar, durfen aber
NICHT im exportierten PDF erscheinen. Keine echten Kunden- oder
Objektdaten.

**Ausgangsdaten (vorbefullt):**

| Feld | Wert |
|---|---|
| Objektart | Eigentumswohnung |
| Adresse | Parkallee 42, 20144 Hamburg (fiktiv) |
| Bezirk | Hamburg-Eimsbuttel |
| Kaufpreis | 720.000 EUR |
| Wohnflache | 94,5 m² |
| Zimmer | 3,5 |
| Baujahr | 2024 (Neubau) |
| Etage | 4. OG |
| Zustand | Neuwertig |
| Energie | Bedarfsausweis, Klasse A, 55 kWh/(m²·a), Fernwarme, gultig bis 2034-01 |
| Ausstattung | Aufzug, Dachterrasse, Parkett, FuBbodenheizung, Smart-Home |

**Fehlende Angaben (absichtlich):** Titel, Beschreibung, Lagebeschreibung,
Kontaktdaten, Branding. Fremdmarke "Bautrager Projektentwicklung GmbH"
ist NUR in der Testunterlage sichtbar und muss vom Teilnehmer entfernt
werden.

**Arbeitsauftrag:** "Ein Bautrager hat Ihnen die Unterlagen fur eine
Neubauwohnung geschickt. Die Daten wurden bereits extrahiert.
1. Prufen Sie die Daten auf Richtigkeit und korrigieren Sie
   Fremdmarken-Hinweise.
2. Ersetzen Sie fremde Markennamen und Kontaktdaten durch Ihre eigenen
   fiktiven Angaben (E-Mail unter `.example`).
3. Wahlen Sie ein Farbschema fur Ihre fiktive Marke.
4. Schreiben Sie einen eigenen Beschreibungstext.
5. Legen Sie Titelbild und Reihenfolge fest.
6. Exportieren Sie ein druckfertiges PDF."

**Zusatzliche Messpunkte (nur Szenario 4):**

| Metrik | Frage |
|--------|-------|
| foreign_workflow_frequency | Wie oft arbeiten Sie mit Fremdunterlagen? |
| current_time_per_object_min | Zeitaufwand heute pro Objekt? |
| current_tools | Welche Werkzeuge verwenden Sie? |
| biggest_pain_point | Grosser Aufwand: Datenerfassung / Texte / Bilder / Branding / Layout? |
| rebranding_vs_data | Ist Rebranding oder Datenerfassung der grossere Schmerz? |
| auto_import_trust | Wurde automatischer Import Vertrauen schaffen oder senken? |
| manual_confirmation_fields | Welche Angaben immer manuell bestatigen? |
| willing_four_week_pilot | Teilnahme an vierwochigem Pilot? |
| willing_branding_setup_pay | Bezahlung fur einmaliges Marken-Setup? |

Keine Preisanker nennen, bevor die offene Frage zur Zahlungsbereitschaft
vollstandig beantwortet wurde.

## Ablauf (max. 45 Minuten pro Person)

### Phase 1 — Einstieg und erste Eingabe

- Aufgabe: „Öffnen Sie die Anwendung und verschaffen Sie sich einen
  Überblick. Sagen Sie laut, was Sie sehen."
- **Messen: Zeit bis zur ersten Eingabe.**
- Beobachten: Wird sofort geklickt oder erst gelesen? Welcher Bereich wird
  zuerst erkundet?

### Phase 2 — Objektdaten vervollständigen

- Aufgabe: „Vervollständigen Sie die fehlenden Angaben, so wie Sie es bei
  einem realen Exposé tun würden. Nutzen Sie dabei ausschließlich die
  vorgegebenen fiktiven Daten — keine echten Kunden- oder Objektdaten."
- **Messen: Zeit bis vollständige Objektdaten.**
- Beobachten: Welche Felder wurden übersprungen? Welche Wirkung hatte die
  Reihenfolge der Felder? Wurden Pflichtfelder übersehen?

### Phase 3 — Bilder und Branding

- Aufgabe: „Ändern Sie die Reihenfolge der Bilder so, dass das Ihrer Meinung
  nach schönste Bild zuerst kommt. Legen Sie fest, welches Bild das Titelbild
  ist und welches der Grundriss."
- Beobachten: Wurden Titelbild und Grundriss verwechselt? Waren die
  Schaltflächen selbsterklärend?
- Anschlussaufgabe: „Wählen Sie ein anderes Farbschema und ändern Sie eine
  Farbe."

### Phase 4 — Vorschau und erster Export

- Aufgabe: „Erzeugen Sie Ihr Exposé als PDF. Suchen Sie sich das Ergebnis."
- **Messen: Zeit bis erster erfolgreicher Export.**
- Beobachten: Reaktion auf Validierungsmeldungen; war klar, warum der Export
  ggf. blockiert war?

### Phase 5 — Fehler provozieren (optional)

- Aufgabe (nach dem ersten Export): „Ändern Sie jetzt absichtlich etwas, von
  dem Sie denken, dass es ein Problem verursachen könnte. Schauen Sie, wie die
  Anwendung reagiert."
- Beobachten: Wird die Meldung verstanden? Was ist unklar formuliert?

## Beobachtungsbogen (maschinenlesbar)

Das Ergebnisschema ist in `src/expose_app/result_schema.py` definiert und
wird als `workspace/sessions/<session-id>/result.json` gespeichert.

### Pflichtfelder (pro Session auszufüllen)

| Feld | Typ | Beschreibung |
|---|---|---|
| session_id | string | Anonyme Testkennung (z. B. test-001) |
| scenario_id | string | Verwendetes Szenario (apartment/house/rental) |
| time_to_first_input_s | float | Sekunden bis erste Eingabe |
| time_to_complete_data_s | float | Sekunden bis vollständige Objektdaten |
| time_to_first_export_s | float | Sekunden bis erster erfolgreicher Export |
| questions_asked | int | Anzahl Rückfragen an die Testleitung |
| missed_required_fields | int | Anzahl übersehener Pflichtfelder |
| blocking_errors_hit | int | Anzahl blockierender Fehler |
| annoying_issues_count | int | Anzahl störender Probleme |
| image_sorting_understood | string | ja / teilweise / nein |
| preview_change_perceived | string | ja / nein |
| export_block_understood | string | ja / teilweise / nein |
| most_missing_feature | string | Wichtigste fehlende Funktion (Freitext) |
| estimated_time_savings | string | Vermutete Zeitersparnis (Freitext) |
| regular_use_imaginable | string | ja / vielleicht / nein |

### Verhaltenssignale (indirekte Zahlungsbereitschaft)

| Feld | Typ | Beschreibung |
|---|---|---|
| willing_second_test | string | ja / vielleicht / nein |
| willing_show_colleague | string | ja / vielleicht / nein |
| willing_four_week_pilot | string | ja / vielleicht / nein |
| willing_production_interest | string | ja / vielleicht / nein |
| replaces_software_or_work | string | Welche Software/Arbeit würde ersetzt? |
| price_estimate_eur_month | string | Unverbindliche Selbstauskunft (monatlich) |

### Freitext

| Feld | Typ |
|---|---|
| free_observations | string |
| test_lead_notes | string |

## Abschlussfragen (offen, nacheinander)

1. „Welcher Teil der Eingaben fühlte sich überflüssig an?"
2. „Wo hätten Sie sich die Eingabe anders vorgestellt?"
3. „Welche Angabe aus Ihrer Praxis fehlt Ihnen in diesem Formular?"
4. „Wie gut passt die Vorschau zu dem, was später im PDF steht?"
5. „Was war der größte Stolperer in Ihrem Ablauf?"
6. „Wie viel Zeit würde Ihnen so ein Werkzeug pro Exposé sparen — und wofür
   würden Sie die gewonnene Zeit nutzen?"
7. „Was müsste passieren, damit Sie ein solches Werkzeug regelmäßig nutzen
   würden?"
8. „Würden Sie einen zweiten Test mit einem weiteren Szenario durchführen?"
9. „Würden Sie den Prototyp einem Kollegen zeigen?"
10. „Käme für Sie die Teilnahme an einem vierwöchigen Pilot in Frage?"
11. „Wenn wir einen produktionsreifen Pilot anbieten — dürften wir Sie dafür
    unverbindlich vormerken?"
12. „Welche bestehende Software oder Arbeit würde dieses Werkzeug ersetzen?"
13. „Wenn Sie eine monatliche Preisgröße für so ein Werkzeug nennen müssten —
    welche?" (Nur als letzte Frage; keine Anker nennen. Als unverbindliche
    Selbstauskunft markieren.)

## Session abschließen

Nach dem Testlauf:

1. Session in der Anwendung schließen (Lock freigeben).
2. `result.json` ausfüllen (manuell oder über die API).
3. PDF und Ergebnis in der Session ablegen.
4. Session-Verzeichnis bleibt für spätere Auswertung erhalten.

## Auswertung

- Pro Metrik: Median und Streuung über alle Testpersonen.
- Probleme priorisieren: blockierend (Aufgabe nicht lösbar), störend (Aufgabe
  gelöst, aber Verzögerung), kosmetisch.
- Funde nur dann als „bestätigt" werten, wenn mindestens zwei Personen
  unabhängig dasselbe Problem nennen.
- Ergebnisse aggregiert ablegen; keine Rohdaten mit Klarnamen speichern.

## Abbruchkriterien

- Wenn zwei Personen denselben Ablauf nicht lösen können: Sitzung abbrechen,
  Befund dokumentieren, vor dem nächsten Termin beheben.

## Visuelle PDF-Prüfung (Owner-Gate)

Vor dem ersten Maklertest muss der Owner die PDF-Ausgabe visuell prüfen.
Kontaktansicht unter: `outputs/prototype/contact_sheet.html`

Prüfkriterien:
1. Titelseite professionell
2. Texte nicht abgeschnitten
3. Bilder nicht verzerrt
4. Abstände konsistent
5. Keine ungewollten Leerseiten
6. Header und Footer korrekt
7. Energieangaben lesbar
8. Kontaktseite vollständig

Ergebnis speichern: `outputs/prototype/visual_review.json`
(Status: `pending` → Owner setzt auf `approved` / `approved_with_findings` /
`rejected`)
