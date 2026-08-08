"""HTTP-Schicht des Prototyps: Zustand, Vorschau, Export, Reset.

Export-Tests nutzen einen Fake-Playwright (kein Browserstart); die echte
PDF-Erzeugung ist durch tests/test_pdf.py abgedeckt.
"""

from __future__ import annotations

import pathlib
import re

import pytest
from fastapi.testclient import TestClient

from expose_app import app as app_mod
from expose_app import store
from expose_app.draft import default_draft
from expose_poc.fixture import FIXTURE_PATH

_EXTERNAL_URL_RE = re.compile(r"https?://[^\s\"']+")


@pytest.fixture
def client(tmp_path, monkeypatch) -> TestClient:
    draft_path = tmp_path / "workspace" / "draft.json"
    out_dir = tmp_path / "outputs" / "prototype"
    export_html = tmp_path / "outputs" / "expose_latest.html"
    monkeypatch.setattr(store, "DRAFT_PATH", draft_path)
    monkeypatch.setattr(app_mod, "OUTPUT_DIR", out_dir)
    monkeypatch.setattr(app_mod, "EXPORT_HTML", export_html)
    return TestClient(app_mod.app)


def _state(client: TestClient) -> dict:
    response = client.get("/api/state")
    assert response.status_code == 200
    return response.json()


def test_index_serves_ui(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Expos" in response.text
    assert "/static/app.js" in response.text


def test_api_state_returns_draft_and_issues(client):
    payload = _state(client)
    assert payload["draft"]["schema_version"] == "expose-draft.v1"
    assert payload["draft"]["price_eur"] == 595_000
    assert len(payload["draft"]["media"]) == 5
    assert payload["issues"] == []
    assert "marin-gold" in payload["color_schemes"]


def test_api_save_round_trip(client):
    state = _state(client)
    state["draft"]["title"] = "Rundgang Wohnung 7"
    response = client.put("/api/state", json={"draft": state["draft"]})
    assert response.status_code == 200
    assert response.json()["ok"] is True
    assert _state(client)["draft"]["title"] == "Rundgang Wohnung 7"


def test_api_save_rejects_unknown_schema(client):
    response = client.put(
        "/api/state", json={"draft": {"schema_version": "property.v9", "title": "x"}}
    )
    assert response.status_code == 422


def test_preview_serves_rendered_html(client):
    state = _state(client)
    state["draft"]["title"] = "Sonnenhof Premium"
    client.put("/api/state", json={"draft": state["draft"]})
    response = client.get("/preview/expose.html")
    assert response.status_code == 200
    assert "Sonnenhof Premium" in response.text
    assert 'class="page' in response.text


def test_preview_and_export_use_same_html_source(client, monkeypatch):
    captured = {}

    def fake_render_pdf(html_path, pdf_path, blocked_urls=None, close_browser=False, **kwargs):
        captured["html_path"] = pathlib.Path(html_path)
        pathlib.Path(pdf_path).write_bytes(b"%PDF-1.4 fake")
        return {
            "started_epoch": 1.0,
            "load_seconds": 0.1,
            "render_seconds": 0.1,
            "total_seconds": 0.2,
        }

    monkeypatch.setattr("expose_poc.render_playwright.render_pdf", fake_render_pdf)
    preview_html = client.get("/preview/expose.html").text
    response = client.post("/api/export")
    assert response.status_code == 200
    exported_html = captured["html_path"].read_text(encoding="utf-8")
    assert exported_html == preview_html


def test_export_blocked_on_invalid_draft(client, monkeypatch):
    rendered = []

    def fake_render_pdf(html_path, pdf_path, blocked_urls=None, close_browser=False, **kwargs):
        rendered.append(html_path)
        return {"total_seconds": 0.1}

    monkeypatch.setattr("expose_poc.render_playwright.render_pdf", fake_render_pdf)
    state = _state(client)
    state["draft"]["price_eur"] = 0
    state["draft"]["title"] = ""
    client.put("/api/state", json={"draft": state["draft"]})

    response = client.post("/api/export")
    assert response.status_code == 422
    assert response.json()["ok"] is False
    codes = {issue["code"] for issue in response.json()["issues"]}
    assert "price_positive" in codes
    assert rendered == []  # Renderer wurde nie gestartet


def test_export_succeeds_with_valid_draft(client, monkeypatch):
    def fake_render_pdf(html_path, pdf_path, blocked_urls=None, close_browser=False, **kwargs):
        pathlib.Path(pdf_path).write_bytes(b"%PDF-1.4 fake")
        return {"total_seconds": 0.2, "load_seconds": 0.1, "render_seconds": 0.1}

    monkeypatch.setattr("expose_poc.render_playwright.render_pdf", fake_render_pdf)
    response = client.post("/api/export")
    assert response.status_code == 200
    payload = response.json()
    assert payload["ok"] is True
    assert payload["pdf_url"] == "/files/prototype/expose_latest.pdf"
    latest = app_mod.OUTPUT_DIR / "expose_latest.pdf"
    assert latest.exists()
    assert latest.stat().st_size > 0


def test_export_creates_timestamped_copy(client, monkeypatch):
    def fake_render_pdf(html_path, pdf_path, blocked_urls=None, close_browser=False, **kwargs):
        pathlib.Path(pdf_path).write_bytes(b"%PDF-1.4 fake")
        return {"total_seconds": 0.2}

    monkeypatch.setattr("expose_poc.render_playwright.render_pdf", fake_render_pdf)
    client.post("/api/export")
    pdfs = list(app_mod.OUTPUT_DIR.glob("expose_*.pdf"))
    assert len(pdfs) >= 2
    assert app_mod.EXPORT_HTML.exists()


def test_reset_endpoint_restores_default(client):
    state = _state(client)
    state["draft"]["title"] = "Mein Titel"
    client.put("/api/state", json={"draft": state["draft"]})
    response = client.post("/api/reset")
    assert response.status_code == 200
    assert response.json()["state"]["draft"]["title"] == "Berlin-Mustergarten"
    assert _state(client)["draft"]["title"] == "Berlin-Mustergarten"


def test_latest_pdf_endpoint(client, monkeypatch):
    assert client.get("/api/latest-pdf").json()["ok"] is False

    def fake_render_pdf(html_path, pdf_path, blocked_urls=None, close_browser=False, **kwargs):
        pathlib.Path(pdf_path).write_bytes(b"%PDF-1.4 fake")

    monkeypatch.setattr("expose_poc.render_playwright.render_pdf", fake_render_pdf)
    client.post("/api/export")
    payload = client.get("/api/latest-pdf").json()
    assert payload["ok"] is True
    assert payload["pdf_url"] == "/files/prototype/expose_latest.pdf"


def test_preview_html_has_no_external_urls(client):
    html = client.get("/preview/expose.html").text
    assert _EXTERNAL_URL_RE.findall(html) == []
    assert "http://" not in html and "https://" not in html


def test_preview_html_assets_stay_relative(client):
    html = client.get("/preview/expose.html").text
    for match in re.finditer(r'(?:src|href)="([^"]+)"', html):
        path = match.group(1)
        assert not path.startswith(("http://", "https://", "//", "/")), path


def test_default_draft_uses_fictional_contacts(client):
    draft = _state(client)["draft"]
    assert draft["contact"]["email"].endswith(".example")
    assert draft["contact"]["phone"].startswith("+49 30")
    assert "fiktiv" in draft["contact"]["licence_note"].lower()


def test_fixture_contains_no_real_domains():
    raw = FIXTURE_PATH.read_text(encoding="utf-8")
    assert _EXTERNAL_URL_RE.findall(raw) == []
    assert "example" in raw  # nur .example-Domains


def test_branding_reaches_preview(client):
    state = _state(client)
    state["draft"]["branding"]["scheme"] = "gruen-sand"
    state["draft"]["branding"]["primary_color"] = "#3A5A40"
    state["draft"]["branding"]["secondary_color"] = "#D9A05B"
    client.put("/api/state", json={"draft": state["draft"]})
    html = client.get("/preview/expose.html").text
    assert "--primary: #3A5A40" in html
    assert "--secondary: #D9A05B" in html


def test_media_order_reaches_preview(client):
    state = _state(client)
    media = state["draft"]["media"]
    for item in media:
        item["is_cover"] = item["filename"] == "beispiel_wohnbereich.jpg"
    client.put("/api/state", json={"draft": state["draft"]})
    html = client.get("/preview/expose.html").text
    # Premium-Layout: Titelbild liegt als Cover-Hintergrund im HTML.
    assert "url('../static/images/beispiel_wohnbereich.jpg')" in html
    assert default_draft().title in html  # Zustand trotzdem valide
