# 01 — Architektur (Kit-Entwurf)

**Status: VORSCHLAG.**

## Systemubersicht

Die Phase-2-Plattform besteht aus sechs Services:

1. API-Service (FastAPI) — HTTP-API, Tenant-Authentifizierung, Formularlogik
2. Ingest-Service — Datei-Upload, Format-Erkennung, LLM-Extraktion
3. Copy-Service — LLM-basierte Textgenerierung (Beschreibung, Lage)
4. Compliance-Service — Regel-Engine (41 Regeln), Audit-Log
5. Render-Service — Playwright-basierte PDF-Erzeugung, Block-Rendering
6. Usage-Service — Metering, Limit-Enforcement, Stripe-Webhooks

Kommunikation: synchron (REST/gRPC) fur API -> Ingest/Copy/Compliance,
asynchron (Redis-Queue) fur Render-Jobs.

## Datenflusse

- Upload: [Browser] -> POST /ingest/upload -> [Ingest-Service] -> [LLM] -> JSON-Draft
- Copy: POST /copy/generate -> [Copy-Service] -> [LLM] -> Description/Location text
- Render: POST /render -> [API] -> [Redis Queue] -> [Render-Worker] -> PDF -> S3/MinIO
- Export: GET /export/{id} -> Presigned URL -> PDF-Download

## Tenant-Isolation

- Jeder Tenant hat eine eigene DB-Schema-Partition (PostgreSQL row-level security)
- Redis-Keys sind tenant-gescoped: `tenant:{id}:*`
- Datei-Storage: `tenants/{tenant_id}/objects/{object_id}/`
- API-Schlussel: JWT mit tenant_id-Claim

## Deployment (MVP)

- Ein einzelner VPS (Hetzner CX41: 4 vCPU, 8 GB, 160 GB SSD)
- docker-compose mit: app, worker, redis, postgres, minio
- Keine Kubernetes, keine Auto-Scaling, kein CDN
