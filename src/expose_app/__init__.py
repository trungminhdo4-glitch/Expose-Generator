"""Expose Generator — lokaler klickbarer Prototyp (Phase 1B).

Kleine lokale FastAPI-Anwendung auf Basis des abgeschlossenen
PDF-Renderer-PoC (expose_poc). Der Prototypzustand liegt als JSON in
workspace/draft.json; Vorschau und PDF entstehen aus derselben
gerenderten HTML-Quelle (expose_poc.render_html).
"""

__all__ = ["SCHEMA_VERSION"]
