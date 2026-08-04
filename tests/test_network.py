"""Keine Netzwerkzugriffe: statischer Scan von HTML/CSS + Laufzeit-Guard."""

from __future__ import annotations

import re

from expose_poc.render_playwright import render_pdf


def _scan_external_urls(text: str) -> list[str]:
    found = []
    for pattern in (
        r"https?://[^\s\"']+",
        r"@import\s+[^\s;]+",
        r"url\(['\"]?https?://",
    ):
        found.extend(re.findall(pattern, text))
    return found


def test_html_has_no_external_urls(html_text):
    assert _scan_external_urls(html_text) == []


def test_css_has_no_external_urls():
    from expose_poc.render_html import CSS_PATH

    css = CSS_PATH.read_text(encoding="utf-8")
    assert _scan_external_urls(css) == []


def test_template_has_no_external_urls():
    from expose_poc.render_html import TEMPLATE_PATH

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    assert _scan_external_urls(template) == []


def test_rendering_blocks_external_requests(tmp_path):
    from expose_poc.fixture import build_property
    from expose_poc.render_html import render_html

    from tests.conftest import PROJECT_ROOT

    render_dir = PROJECT_ROOT / "outputs"
    render_dir.mkdir(parents=True, exist_ok=True)
    html_path = render_dir / "_test_network.html"
    html_path.write_text(render_html(build_property()), encoding="utf-8")
    blocked: list[str] = []
    pdf_path = render_dir / "_test_network.pdf"
    render_pdf(str(html_path), str(pdf_path), blocked_urls=blocked)
    assert blocked == [], f"Externe Requests waehrend Rendering: {blocked}"
    assert pdf_path.exists()
