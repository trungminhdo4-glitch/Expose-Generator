"""Renderer-Verfuegbarkeit: Playwright rendert, WeasyPrint meldet Status.

WeasyPrint wird bei fehlender Pango-Runtime als operativ blockiert
skippt (skip != 0 collected; der Blocker ist dokumentiertes Ergebnis).
"""

from __future__ import annotations

import pytest

from expose_poc.render_weasyprint import weasyprint_status


def test_playwright_renderer_produces_pdf(playwright_pdf):
    assert playwright_pdf.exists()
    assert playwright_pdf.stat().st_size > 0


def test_weasyprint_status_reported():
    status = weasyprint_status()
    assert status["status"] in ("ok", "blocked")
    if status["status"] == "blocked":
        assert status["blocker"]
        assert status["error_type"]


def test_weasyprint_pdf_generation():
    status = weasyprint_status()
    if status["status"] != "ok":
        pytest.skip(f"WeasyPrint operativ blockiert: {status['blocker']}")
    from expose_poc.render_weasyprint import render_pdf

    import pathlib

    html_path = pathlib.Path("outputs") / "expose_v1.html"
    pdf_path = pathlib.Path("outputs") / "weasyprint" / "test.pdf"
    if not html_path.exists():
        pytest.skip("HTML fehlt (noch nicht gebaut)")
    result = render_pdf(str(html_path), str(pdf_path))
    assert result.get("status") == "ok"
    assert pdf_path.exists()
