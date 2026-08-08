# Rechtstexte im Premium-Exposé — interne Gegenprüfung vor anwaltlicher Freigabe

**Datum:** 2026-08-09
**Status:** Interne technische Gegenprüfung. **Keine Rechtsberatung.**
Dieses Dokument inventarisiert alle rechtlich relevanten Texte und Datenfelder
des Premium-Layouts (`templates/expose_v2.html`), ordnet sie der mutmaßlichen
Rechtsgrundlage zu und formuliert konkrete Prüffragen für die Kanzlei.
Klassifikation folgt der Product-Kit-Reconciliation (§ 4): bis zur Freigabe
gilt „Hinweisfunktion und Vollständigkeitsprüfung, keine Rechtsberatung".

---

## 1. Bereits im Zuge dieser Prüfung korrigiert (Code)

| Befund | Korrektur |
|---|---|
| Energieblock zeigte immer „Endenergiebedarf", auch bei Verbrauchsausweis. GEG unterscheidet Bedarf (§ 87 Abs. 1 Nr. 2) und Verbrauch (Nr. 3). | Label jetzt dynamisch: Bedarfsausweis → „Endenergiebedarf", Verbrauchsausweis → „Endenergieverbrauch". |
| Baujahr fehlte im Energieblock. § 87 Abs. 1 Nr. 4 GEG verlangt das Baujahr in Immobilienanzeigen für Wohngebäude. | Baujahr-Zeile im Energieblock ergänzt (stand bisher nur im Objektüberblick). |
| Mietexposé (Szenario „rental") zeigte „Kaufpreis 1.450 € zzgl. Erwerbsnebenkosten". | Labels jetzt vermarktungsabhängig: „Monatsmiete" ohne Kauf-Annotation; Provisionszeile „Provision" statt „Käuferprovision". |

## 2. Bestandsaufnahme der Textbausteine (Seite 9 + Provisionszeile)

Alle Texte tragen derzeit die Kennzeichnung „(synthetisches Beispiel)" bzw.
beziehen sich auf Platzhalterdaten. Für die Freigabe prüft die Kanzlei bitte
die folgenden **Produktionsfassungen** (Vorschlag = heutiger Text ohne
Synthetik-Marker):

1. **Rechtlicher Hinweis / Unverbindlichkeit** — „Dieses Exposé dient
   ausschließlich der unverbindlichen Information …" Prüffrage: reicht die
   Formulierung als Freizeichnung, oder Standardklausel der Kanzlei?
2. **Angaben und Haftung** — „Es gelten ausschließlich die Angaben des
   notariell beurkundeten Kaufvertrags. Der Makler übernimmt keine Gewähr …"
   Prüffrage: Zulässige Reichweite des Gewährleistungsausschlusses
   (AGB-Kontrolle, § 309 BGB); Referenzformulierung „Angaben beruhen auf
   Informationen des Eigentümers" ergänzen?
3. **Flächenangaben** — circa-Angaben, Verweis auf Wohnflächenberechnung.
   Prüffrage: Bezug zur Wohnflächenverordnung ausdrücklich nennen?
4. **Abbildungen** — Aufnahmezeitpunkt, schematische Grundrisse, Möblierung
   als Einrichtungsvorschlag. Prüffrage: genügt das als Kennzeichnung, wenn
   künftig Renderings/Staging einzeln beschriftet werden („Visualisierung —
   unverbindlich")?
5. **Verfügbarkeit und Zwischenverkauf** — freibleibend, Zwischenverkauf
   vorbehalten. Standard; bitte bestätigen.
6. **Provisionszeile** (Seite 8): Freitextfeld mit Validierungswarnung, wenn
   Prozentangabe ohne MwSt.-Hinweis. Prüffragen: a) Pflichtformulierung zu
   § 656c/d BGB (hälftige Teilung bei Verkauf an Verbraucher) — soll ein
   Standardsatz erzwungen werden („Verkäufer- und Käuferprovision sind gemäß
   §§ 656c f. BGB gleich hoch")? b) Fälligkeitsangabe aufnehmen?

## 3. Lücken / offene Blöcke (Entscheidung Kanzlei + Owner)

| Thema | Befund | Prüffrage an die Kanzlei |
|---|---|---|
| **Energieausweis nicht vorhanden** | Kein Textbaustein für „Ausweis liegt noch nicht vor". Referenz-Exposé nutzt: „…liegen zum Zeitpunkt der Erstellung nicht abschließend vor. Der Energieausweis wird vor Beurkundung vollständig vorgelegt." | Zulässig als Anzeige ohne Pflichtangaben (§ 87 GEG greift, sobald ein Ausweis vorliegt)? Formulierung freigeben; Produkt bräuchte dann einen „Ausweis fehlt"-Modus statt Blocker. |
| **Vertraulichkeits-/Weitergabeklausel** | Nicht vorhanden. Referenz enthält zusätzlich Schadensersatz bei unbefugter Weitergabe. | Aufnehmen? AGB-rechtliche Haltbarkeit der Schadensersatzklausel? |
| **Provisions-Anerkenntnisklausel** | Nicht übernommen. Referenz: „Mit Entgegennahme dieses Exposés … erkennt der Empfänger diesen Provisionsanspruch dem Grunde und der Höhe nach an." | Bewusst nicht übernommen — AGB-rechtlich riskant. Bitte bewerten, ob eine tragfähige Variante existiert; sonst dauerhaft streichen. |
| **Datenschutzhinweis (Art. 13 DSGVO)** | Nicht vorhanden. Referenz verweist auf Datenschutzerklärung der Website. | Ist ein Kurzhinweis im Exposé nötig, wenn personenbezogene Daten des Empfängers verarbeitet werden, oder genügt der Verweis im E-Mail-Anschreiben? |
| **Urheberrechtshinweis** | Nicht vorhanden. | Standardbaustein aufnehmen? |
| **Anbieterkennzeichnung** | Kontaktseite: Firma, Anschrift, § 34c-GewO-Hinweis (Feld `licence_note`). Keine Registerangaben (HRB, USt-IdNr., Aufsichtsbehörde). | Welche Angaben sind im PDF-Exposé pflichtig (Geschäftsbrief-Analogie § 35a GmbHG?), welche nur auf Website/Signatur? |
| **Mietexposé-Pflichtfelder** | `price_eur` trägt bei Miete die Monatsmiete; keine getrennten Felder für Kalt-/Warmmiete, Nebenkosten, Kaution, Provision nach WoVermRG (Bestellerprinzip). | Pflichtangaben-Katalog für Wohnraummiete definieren → wird als eigenes Datenmodell-Feature (Phase 2) gebaut. |
| **Situative Pflichthinweise** | Master-Instructions § 7: Zweckentfremdung, Milieuschutz/Erhaltungssatzung, Denkmalschutz, Erbbaurecht, Mietbindung, Sanierungsgebiet. Kein Feld/Baustein vorhanden. | Je Merkmal einen Standardtext freigeben; Produkt setzt sie später als bedingte Blöcke um (MAKLER/ANWALT-Gate, Phase 2). |
| **Classic-Layout (v1)** | Zeigt weiterhin statisch „Endenergiebedarf" und „Kaufpreis"; kein Baujahr im Energieblock. | Kein Fix nötig, falls v1 nur interner Vergleichsstand bleibt; sonst nachziehen. |

## 4. Was bewusst NICHT gebaut ist (Positionierung)

- **Keine Compliance-Hard-Blocker:** Rechtskandidaten erscheinen als Hinweise
  oder quittierbare Warnungen (Differenziertes Blockade-Modell, Product-Kit-
  Reconciliation § 4). Nur Schema-/Datenintegrität blockiert den Export.
- **Produktwortlaut** gegenüber Maklern bis zur Freigabe: „Hinweisfunktion
  und Vollständigkeitsprüfung, keine Rechtsberatung oder Rechtsprüfung."

## 5. Übergabepaket an die Kanzlei

1. Dieses Dokument (Inventar + Prüffragen).
2. Aktuelles Beispiel-PDF (Premium, 10 Seiten) — Seiten 8–10 sind die
   rechtsrelevanten.
3. `docs/product-kit-compliance-classification.csv` (41 Regeln, davon 23
   `legal_candidate`) für die spätere Regelwerks-Freigabe.
