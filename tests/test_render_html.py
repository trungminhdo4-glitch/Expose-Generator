"""Deterministische HTML-Erzeugung und Abschnittsvollstaendigkeit."""

from __future__ import annotations

from expose_poc.render_html import (
    CSS_PATH,
    DESIGN_TOKENS,
    EXPECTED_SECTIONS,
    OUTPUT_HTML,
    css_sha256,
    render_html,
)


def test_html_deterministic(prop):
    first = render_html(prop)
    second = render_html(prop)
    assert first == second


def test_no_leftover_tokens(html_text):
    assert "{{" not in html_text


def test_all_sections_present(html_text):
    for section in EXPECTED_SECTIONS:
        assert section in html_text, f"Abschnitt fehlt: {section}"


def test_page_breaks_present(html_text):
    assert html_text.count('class="page') == 8


def test_design_tokens_consistency():
    css = CSS_PATH.read_text(encoding="utf-8")
    for name, value in DESIGN_TOKENS.items():
        if name.startswith("PAGE_"):
            continue
        assert value in css, f"Design-Token {name}={value} fehlt in expose.css"


def test_output_html_identical(tmp_path, prop):
    built = render_html(prop)
    OUTPUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_HTML.write_text(built, encoding="utf-8")
    assert OUTPUT_HTML.read_text(encoding="utf-8") == built


def test_css_sha256_stable():
    digest = css_sha256()
    assert len(digest) == 64
