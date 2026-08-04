# MASTER_PROMPT — Expose Generator Phase 2 (Kit-Entwurf)

**Status: VORSCHLAG — keine autoritative Spezifikation.**
**Adressaten: AI-Agenten (Claude Code / OpenCode / Codex), nicht Endanwender.**

## Projektkontext

Du arbeitest an Phase 2 des Expose Generators — einer SaaS-Plattform, mit der
kleine Immobilienmakler professionelle Exposes aus Fremdunterlagen erzeugen.

## Produktthese

Kleine Immobilienmakler zahlen vor allem dafur, Fremd- oder Bautragerunterlagen
schnell in ein eigenes markenkonformes, vollstandig gepruftes Expose zu
uberfuhren.

## Architekturprinzipien (Phase 2)

1. Multi-Tenant — Jeder Makler hat seinen eigenen Tenant mit Branding
2. Ingest-First — Workflow beginnt mit Upload einer Fremdunterlage
3. LLM-Ingest — LLM extrahiert strukturierte Objektdaten aus Upload-Datei
4. LLM-Copy — LLM generiert Beschreibungstexte und Lagebeschreibungen
5. De-Branding — Fremde Logos/Farben/Markennamen automatisch neutralisieren
6. Theme-System — Katalog von OFL-Themes (Farben, Typografie, Rander, Dichte)
7. Blockbibliothek — Expose besteht aus wahlbaren Inhaltsblocken
8. Async Rendering — PDF-Erzeugung uber Redis-basierte Job-Queue
9. Compliance-Hard-Blocker — 41 gesetzliche Pflichtregeln blockieren Export
10. Usage-Modell — Monatliche PDF-Generationen je Pricing-Tier
11. Billing — Stripe-Integration fur monatliche Abrechnung
12. Authentifizierung — OAuth2-basierte Anmeldung (Google, Microsoft)

## Phase-2-MVP-Komponenten

| Komponente | Beschreibung |
|---|---|
| Blockbibliothek | 7 Blocke: Cover, Facts, Description, Gallery, Energy, Floorplan, Contact |
| Dokumentvarianten | Kurzexpose (1-2 S.), Standardexpose (3-6 S.), Premiumexpose (6-12 S.) |
| Theme-Modell | JSON-Theme: Farben, Typografie, Dichte, Varianten je Dokumenttyp |
| Ingest-Pipeline | PDF/DOCX-Upload -> LLM-Extraktion -> Vorbefullung |
| Copy-Engine | LLM generiert Beschreibungen, Lage, Ausstattung |
| Compliance-Engine | 41 Regeln aus EnEV, GEG, UWG, PAngV, DSGVO, MaklerGewO |
| Async Renderer | Redis-Queue + Playwright-Worker-Pool |
| Tenant-Dashboard | Objektliste, PDF-Historie, Usage-Statistik |

## Architekturdiagramm (Text)

```
[Frontend SPA] -> [API Gateway] -> [Tenant Service]
                                     -> [Ingest Service] -> [LLM Gateway]
                                     -> [Copy Service] -> [LLM Gateway]
                                     -> [Compliance Service]
                                     -> [Render Service] -> [Redis Queue]
                                     -> [Usage Service]
```

## Datenbanken

- PostgreSQL: Tenants, Objekte, Usage-Ledger, Compliance-Logs
- Redis: Render-Jobs, Session-Cache, Rate-Limiting

## Invarianten

- Tenant-Scoping ab Tag 1: jeder Datenbankzugriff ist tenant-gescoped
- Unveranderliches Layout: ein Theme darf Geometrie nicht andern
- Source-XObject-Neutralisierung: Fremdmarken-Entfernung vor eigenem Rendering
- Bitgleicher PDF-Hash: gleicher Input -> gleicher SHA-256 des PDFs

## NICHT implementieren vor Phase-2-Pilot

- Wasserzeichen- oder Logoerkennung (nur textbasiertes De-Branding im MVP)
- Echtzeit-Kollaboration
- White-Label-Instanzen
- API fur Drittanbieter
- Mobile Apps

## Auslieferung

- Docker-Container (App + Worker + Redis) managed by docker-compose
- Keine Kubernetes-Anforderung im MVP
- Cloud-Provider: Hetzner VPS (1 Node, 4 vCPU, 8 GB RAM)
