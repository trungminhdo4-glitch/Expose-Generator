"""Gemeinsame Test-Fixtures (eine einzige Playwright-Render-Session)."""

from __future__ import annotations

import pathlib

import pytest

from expose_poc.fixture import build_property
from expose_poc.render_html import render_html

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def prop():
    return build_property()


@pytest.fixture(scope="session")
def html_text(prop) -> str:
    return render_html(prop)


@pytest.fixture(scope="session")
def playwright_pdf(tmp_path_factory):
    from expose_poc.render_playwright import render_pdf

    # HTML liegt direkt in outputs/ (wie die echte Pipeline), damit die
    # relativen Assets (../static/...) korrekt aufloesen.
    render_dir = PROJECT_ROOT / "outputs"
    render_dir.mkdir(parents=True, exist_ok=True)
    html_path = render_dir / "_test_expose.html"
    pdf_path = render_dir / "_test_expose.pdf"
    html_path.write_text(render_html(build_property()), encoding="utf-8")
    render_pdf(str(html_path), str(pdf_path))
    return pdf_path
