# AGENTS_PHASE2_PATCH.md — Patch-Vorschlag fur Phase 2 (Kit-Entwurf)

**Status: VORSCHLAG — ersetzt nicht das bestehende AGENTS.md.**

## Zweck

Dieses Dokument schlagt Erganzungen zum bestehenden AGENTS.md vor, die fur
Phase 2 (SaaS-basierte Multi-Tenant-Plattform) notig waren. Keine dieser
Anderungen wurde auf die bestehende Codebasis angewandt.

## Erganzende Befehle (vorgeschlagen)

```powershell
# Docker-Compose-Stack starten
docker-compose up -d

# Tenant-DB-Migration
.\.venv\Scripts\python.exe -m expose_app.migrations migrate

# Ingest-Pipeline testen
.\.venv\Scripts\python.exe -m expose_poc.ingest test-data\brochure.pdf

# Compliance-Audit-Log einsehen
.\.venv\Scripts\python.exe -m expose_app.compliance audit --tenant demo

# Theme validieren
.\.venv\Scripts\python.exe -m expose_poc.themes validate theme.json
```

## Erganzende Gotchas / Regeln (vorgeschlagen)

- PostgreSQL mindestens v15; pgvector-Extension fur semantische Suche
- Redis v7+; persistente Queue (Streams) fur Render-Jobs
- LLM-Gateway: OpenAI-kompatible API; Modell konfigurierbar
- De-Branding: Markennamen-Erkennung via Regex-Dictionary; keine Bilderkennung
- Theme-Density-Werte: compact/normal/spacious (nur Margin/Padding, nicht
  Seitenformat)
- Compliance-Regeln: versioniert (ruleset_version), Status draft/reviewed/approved
- Usage-Ledger: monatlich, tenant-gescoped, atomisch (REDIS INCR + DB-Sync)
- Bitgleicher PDF-Hash ist nicht erreichbar unter plattformabhangigem Rendering
  (siehe Widerspruche im Reconciliation-Report)
- Tenant-Scoping ab Tag 1 (RPC/DB/Storage/Queue)

## Nicht uberschriebene bestehende Regeln

Alle Regeln aus dem bestehenden AGENTS.md gelten weiterhin unverandert.
Insbesondere:

- Keine echten Daten in Fixtures
- Keine Commits/Pushes ohne Owner-Freigabe
- WeasyPrint-Blocker bleibt dokumentiert
- Eine HTML-Quelle fur Vorschau und PDF
- Atomisches Schreiben des Draft-Zustands
- Session-Isolation fur Tests
