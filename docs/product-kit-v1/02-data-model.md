# 02 — Datenmodell (Kit-Entwurf)

**Status: VORSCHLAG.**

## Expose-v2-Domanenmodell

Das v2-Modell erweitert das bestehende property.v1 um:

- Provenance: Herkunft jedes Kernwerts (manual/manual_override/llm_ingest/llm_copy/system_default)
- Document-Variante: kurze_expose/standard_expose/premium_expose
- Block-Auswahl: Liste aktiver Blocke mit Reihenfolge
- Theme-Referenz: theme_id + theme_version
- Compliance-Status: alle 41 Regeln mit Status pass/fail/warning
- Tenant-ID: Eigentumer des Exposes
- Object-ID: UUIDv4, global eindeutig
- Media-Assets: Asset-IDs statt freier Dateipfade
- Ruleset-Version: compliance_ruleset_version

## Erweiterte Felder (Phase 2)

- price.mode: kauf/miete/pacht (abhangig von Dokumentvariante)
- energy.context: wohngebaude/nichtwohngebaude/denkmal (Energiepflichtfelder)
- contact.is_default: genau ein Kontakt pro Tenant als Default
- features.provenance: je Merkmal: Quelle und Confidence-Score
- images.provenance: je Bild: Original/Pfad/Ursprung

## Usage-Ledger (getrenntes Modell)

- tenant_id, month, pdf_count, ingest_count, llm_tokens_used
- Atomisch via Redis INCR + taglicher DB-Sync
- Keine Mischung mit Objektdaten
