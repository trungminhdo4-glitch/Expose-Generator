# Pilot-Session-Kommandos — Maklertest-Paket

**Stand:** 2026-08-04
**Status:** Vorbereitet, noch nicht ausgefuhrt
**Mindestanzahl:** 3 beaufsichtigte Tests
**Testregeln:** siehe `docs/broker-prototype-test.md`

---

## Verfugbare Szenarien

| Szenario-ID | Titel | Typ |
|---|---|---|
| apartment | Eigentumswohnung Berlin | Kauf |
| rebranding | Fremdunterlage Hamburg (Rebranding) | Kauf |
| house | Einfamilienhaus Umland | Kauf |
| rental | Mietwohnung Berlin | Miete |

---

## Session-Plan (empfohlene Rotation)

| Session | Primares Szenario | Prioritat |
|---|---|---|
| test-001 | apartment | Hoch (einfachster Einstieg) |
| test-002 | rebranding | Hoch (Kern-These validieren) |
| test-003 | house | Mittel |
| test-004 | rental | Mittel (Miet-Szenario) |

**Keine Zuordnung von Namen im Repository.** Die Session-IDs sind neutral
und konnen beliebig rotiert werden.

---

## Startbefehle

### Session test-001 — Apartment

```powershell
cd "D:\Expose Generator"
.\.venv\Scripts\python.exe run_app.py --test-session test-001 --scenario apartment
# Browser: http://127.0.0.1:8765
```

### Session test-002 — Rebranding

```powershell
cd "D:\Expose Generator"
.\.venv\Scripts\python.exe run_app.py --test-session test-002 --scenario rebranding
# Browser: http://127.0.0.1:8765
```

### Session test-003 — House

```powershell
cd "D:\Expose Generator"
.\.venv\Scripts\python.exe run_app.py --test-session test-003 --scenario house
# Browser: http://127.0.0.1:8765
```

### Session test-004 — Rental

```powershell
cd "D:\Expose Generator"
.\.venv\Scripts\python.exe run_app.py --test-session test-004 --scenario rental
# Browser: http://127.0.0.1:8765
```

---

## Ergebnisspeicherorte

| Session | Ergebnisdatei |
|---|---|
| test-001 | `workspace/sessions/test-001/result.json` |
| test-002 | `workspace/sessions/test-002/result.json` |
| test-003 | `workspace/sessions/test-003/result.json` |
| test-004 | `workspace/sessions/test-004/result.json` |

Ergebnisschema: `src/expose_app/result_schema.py` (BrokerTestResult).

---

## Reset-Befehle

Reset stellt den synthetischen Ausgangszustand fur die jeweilige Session
wieder her. Die Original-Fixtures (`fixtures/property_v1.json`) bleiben
unverandert.

Reset erfolgt uber die API:
```
POST /api/reset
```

Oder manuell: Session-Verzeichnis loschen und neu initialisieren.

**Achtung:** Reset verwirft den aktuellen Arbeitsstand der Session.

---

## Testregeln (verbindlich)

1. **Keine echten Objekte** verwenden. Nur die synthetischen Daten aus
   dem geladenen Szenario.
2. **Keine Klarnamen** im Ergebnisschema speichern.
3. **Keine E-Mail-Adresse oder Telefonnummer des Teilnehmers** speichern.
4. **Keine Video-, Audio- oder Bildschirmaufnahme** ohne separate
   dokumentierte Einwilligung.
5. **Nicht erklaren**, wie die Oberflache "eigentlich" funktioniert.
   Erst beobachten, dann fragen.
6. **Keine Preisanker** vor der offenen Preisfrage nennen.
7. **Testleitfaden beachten:** `docs/broker-prototype-test.md`.
8. **Session-IDs nicht mit Teilnehmernamen verknupfen.**

---

## Abbruchkriterien

- Wenn zwei Personen denselben Ablauf nicht losen konnen: Sitzung
  abbrechen, Befund dokumentieren, vor dem nachsten Termin beheben.
- Bei technischem Abbruch: Session-Daten sichern (Workspace bleibt
  erhalten), Lock prufen.

---

## Anonymisierte Erfassung

- Alle Ergebnisse werden unter anonymer Session-ID gespeichert.
- Keine personenbezogenen Daten im Ergebnisschema.
- `result.json` enthalt nur kodierte Werte und Freitext ohne PII.
- PII-Check: `src/expose_app/result_schema.py::validate_result()`.

---

## Nachster Schritt nach allen Tests

Ergebnisse aggregieren und gegen die Entscheidungs-Gates G1–G5 auswerten
(gemass `docs/product-kit-reconciliation.md`, Abschnitt 6).
