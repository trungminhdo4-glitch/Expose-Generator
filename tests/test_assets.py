"""Sichere Aufloesung lokaler Asset-Pfade (kein Escape aus dem Projekt)."""

from __future__ import annotations

import pathlib
import re

from expose_poc.render_html import PROJECT_ROOT

_ASSET_RE = re.compile(r'(?:src|href)="([^"]+)"')


def test_no_absolute_or_external_asset_paths(html_text):
    for match in _ASSET_RE.finditer(html_text):
        path = match.group(1)
        assert not path.startswith(("http://", "https://", "//", "/")), path
        assert ".." not in path.split("/")[:-1] or path.startswith("../static/"), path


def test_assets_resolve_inside_project(html_text):
    html_dir = PROJECT_ROOT / "outputs"
    for match in _ASSET_RE.finditer(html_text):
        path = match.group(1)
        resolved = (html_dir / path).resolve()
        assert PROJECT_ROOT.resolve() in resolved.parents, (
            f"Pfad verlässt Projekt: {path}"
        )
        assert resolved.exists(), f"Asset fehlt: {path} -> {resolved}"


def test_css_references_only_local_urls():
    css_path = PROJECT_ROOT / "static" / "css" / "expose.css"
    css = css_path.read_text(encoding="utf-8")
    urls = re.findall(r"url\(([^)]+)\)", css)
    assert urls, "CSS sollte lokale url()-Referenzen enthalten"
    css_dir = css_path.parent
    for raw_url in urls:
        url = raw_url.strip("\"'")
        assert not url.startswith(("http://", "https://", "//")), url
        resolved = (css_dir / url).resolve()
        assert PROJECT_ROOT.resolve() in resolved.parents, (
            f"CSS-Pfad verlässt Projekt: {url}"
        )
        assert resolved.exists(), f"CSS-Asset fehlt: {url} -> {resolved}"
