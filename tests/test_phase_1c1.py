"""Phase 1C.1 Tests: Visuelles Abnahmepaket.

Tests fuer:
- PNG-Anzahl == PDF-Seiten
- PNG-Nummerierung ohne Luecken
- Keine leeren PNGs
- Kontaktansicht referenziert alle aktuellen PNGs
- Kontaktansicht enthaelt korrekte Hashes
- Kontaktansicht hat keine externen URLs
- Review startet als pending
- Review-Kriterien sind nicht automatisch bestaetigt
- Geaenderter PDF-Hash setzt Review auf pending zurueck
- Bestehender Review wird bei Hash-Aenderung archiviert
- Unveraenderter PDF-Hash ueberschreibt keinen menschlichen Review
- Veraltete PNGs werden nicht in neue Kontaktansicht uebernommen
"""

from __future__ import annotations

import json
import pathlib
import re
import time

import pytest

from expose_app.contact_sheet import (
    CONTACT_SHEET_HTML,
    OUTPUT_DIR,
    REVIEW_PATH,
    archive_existing_review,
    generate_contact_sheet,
    init_or_update_review,
    load_review,
    save_review,
)
from expose_app.result_schema import (
    VISUAL_REVIEW_CRITERIA,
    VisualReview,
    review_from_dict,
    review_to_dict,
)
from expose_poc.metrics import rasterize_pdf
from expose_poc.render_playwright import render_pdf

_EXTERNAL_URL_RE = re.compile(r"https?://[^\s\"']+")


# ============================================================================
# PNG-Korrektheit
# ============================================================================


class TestPngCorrectness:
    def test_png_count_matches_page_count(self, tmp_path):
        pdf = _make_sample_pdf(tmp_path)
        import pypdf

        reader = pypdf.PdfReader(str(pdf))
        expected_pages = len(reader.pages)
        reader.close()
        pngs = rasterize_pdf(pdf, tmp_path / "pages", dpi=72)
        assert len(pngs) == expected_pages, (
            f"PNG count {len(pngs)} != PDF pages {expected_pages}"
        )

    def test_png_numbering_no_gaps(self, tmp_path):
        pdf = _make_sample_pdf(tmp_path)
        pngs = rasterize_pdf(pdf, tmp_path / "pages", dpi=72)
        names = sorted(p.name for p in pngs)
        expected = [f"page-{i:02d}.png" for i in range(1, len(pngs) + 1)]
        assert names == expected

    def test_no_empty_pngs(self, tmp_path):
        pdf = _make_sample_pdf(tmp_path)
        pngs = rasterize_pdf(pdf, tmp_path / "pages", dpi=72)
        for png in pngs:
            assert png.stat().st_size > 100, f"PNG {png.name} ist zu klein"


def _make_sample_pdf(tmp_path: pathlib.Path) -> pathlib.Path:
    """Erzeugt ein echtes Referenz-PDF zum Testen."""
    from expose_app.draft import build_property, default_draft, render_extras_for
    from expose_poc.render_html import render_html

    html = render_html(
        build_property(default_draft()), render_extras_for(default_draft())
    )
    html_path = tmp_path / "test.html"
    html_path.write_text(html, encoding="utf-8")
    pdf_path = tmp_path / "test.pdf"
    render_pdf(str(html_path), str(pdf_path))
    return pdf_path


# ============================================================================
# Kontaktansicht
# ============================================================================


class TestContactSheetCorrectness:
    def test_sheet_references_all_pngs(self, tmp_path):
        pngs = [_dummy_png(tmp_path, f"page-{i:02d}.png") for i in range(1, 9)]
        pdf = tmp_path / "test.pdf"
        pdf.write_bytes(b"%PDF-1.4")
        html = generate_contact_sheet(
            pngs, pdf, pdf_hash="hash123", page_count=len(pngs)
        )
        for png in pngs:
            assert png.name in html, f"PNG {png.name} fehlt in Kontaktansicht"

    def test_sheet_contains_correct_hashes(self, tmp_path):
        pngs = [_dummy_png(tmp_path, "page-01.png")]
        pdf = tmp_path / "test.pdf"
        pdf.write_bytes(b"%PDF-1.4")
        html = generate_contact_sheet(
            pngs,
            pdf,
            pdf_hash="abc123hash",
            html_hash="html456",
            data_hash="data789",
        )
        assert "abc123hash" in html
        assert "html456" in html
        assert "data789" in html

    def test_sheet_has_no_external_urls(self, tmp_path):
        pngs = [_dummy_png(tmp_path, "page-01.png")]
        pdf = tmp_path / "test.pdf"
        pdf.write_bytes(b"%PDF-1.4")
        html = generate_contact_sheet(pngs, pdf, pdf_hash="h", page_count=1)
        assert _EXTERNAL_URL_RE.findall(html) == []
        assert "https://" not in html
        assert "http://" not in html

    def test_sheet_includes_scenario_metadata(self, tmp_path):
        pngs = [_dummy_png(tmp_path, "page-01.png")]
        pdf = tmp_path / "test.pdf"
        pdf.write_bytes(b"%PDF-1.4")
        html = generate_contact_sheet(
            pngs,
            pdf,
            pdf_hash="h",
            scenario_id="apartment",
            renderer_version="playwright 1.62",
            browser_version="msedge 151",
            page_count=8,
            pdf_size_bytes=182000,
        )
        assert "apartment" in html
        assert "playwright 1.62" in html
        assert "msedge 151" in html
        assert "8" in html
        assert "KB" in html

    def test_sheet_clickable_thumbs(self, tmp_path):
        pngs = [_dummy_png(tmp_path, "page-01.png")]
        pdf = tmp_path / "test.pdf"
        pdf.write_bytes(b"%PDF-1.4")
        html = generate_contact_sheet(pngs, pdf, pdf_hash="h")
        assert "page-01.png" in html


def _dummy_png(tmp_path: pathlib.Path, name: str) -> pathlib.Path:
    png = tmp_path / name
    png.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 50)
    return png


# ============================================================================
# Review-Verhalten
# ============================================================================


class TestReviewBehavior:
    @pytest.fixture(autouse=True)
    def _isolate(self, tmp_path, monkeypatch):
        self._review_path = tmp_path / "visual_review.json"
        self._archive_dir = tmp_path / "review_archive"
        monkeypatch.setattr("expose_app.contact_sheet.REVIEW_PATH", self._review_path)
        monkeypatch.setattr("expose_app.contact_sheet.ARCHIVE_DIR", self._archive_dir)

    def test_review_starts_pending(self):
        review = init_or_update_review(pdf_hash="hash1", review_path=self._review_path)
        assert review.status == "pending"

    def test_review_criteria_not_auto_approved(self):
        review = init_or_update_review(pdf_hash="hash1", review_path=self._review_path)
        for criterion in VISUAL_REVIEW_CRITERIA:
            assert review.checks.get(criterion) is None, (
                f"Kriterium '{criterion}' wurde automatisch bestaetigt"
            )

    def test_changed_pdf_hash_resets_to_pending(self):
        init_or_update_review(pdf_hash="hash1", review_path=self._review_path)
        review = load_review(self._review_path)
        review.status = "approved"
        review.reviewed_at = "2026-08-04"
        review.checks = {c: "pass" for c in VISUAL_REVIEW_CRITERIA}
        save_review(review, self._review_path)

        changed = init_or_update_review(pdf_hash="hash2", review_path=self._review_path)
        assert changed.status == "pending"
        for criterion in VISUAL_REVIEW_CRITERIA:
            assert changed.checks.get(criterion) is None

    def test_changed_hash_archives_old_review(self):
        init_or_update_review(pdf_hash="hash1", review_path=self._review_path)
        review = load_review(self._review_path)
        review.status = "approved"
        save_review(review, self._review_path)

        init_or_update_review(pdf_hash="hash2", review_path=self._review_path)
        archives = list(self._archive_dir.glob("visual_review_*.json"))
        assert len(archives) >= 1
        archived = json.loads(archives[0].read_text(encoding="utf-8"))
        assert archived["status"] == "approved"

    def test_unchanged_hash_preserves_human_review(self):
        init_or_update_review(pdf_hash="hash1", review_path=self._review_path)
        review = load_review(self._review_path)
        review.status = "approved_with_findings"
        review.findings = ["Test-Befund"]
        review.checks = {c: "pass" for c in VISUAL_REVIEW_CRITERIA}
        review.checks["Texte nicht abgeschnitten"] = "fail"
        save_review(review, self._review_path)

        kept = init_or_update_review(pdf_hash="hash1", review_path=self._review_path)
        assert kept.status == "approved_with_findings"
        assert "Test-Befund" in kept.findings
        assert kept.checks["Texte nicht abgeschnitten"] == "fail"

    def test_unchanged_hash_fills_empty_hashes(self):
        review = VisualReview(scenario_id="apartment")
        save_review(review, self._review_path)

        updated = init_or_update_review(
            pdf_hash="newpdfhash",
            html_hash="newhtmlhash",
            review_path=self._review_path,
        )
        assert updated.pdf_sha256 == "newpdfhash"
        assert updated.html_sha256 == "newhtmlhash"
        assert updated.status == "pending"
        assert updated.scenario_id == "apartment"

    def test_review_status_values(self):
        from expose_app.result_schema import ALLOWED_REVIEW_STATUSES

        assert "pending" in ALLOWED_REVIEW_STATUSES
        assert "approved" in ALLOWED_REVIEW_STATUSES
        assert "approved_with_findings" in ALLOWED_REVIEW_STATUSES
        assert "rejected" in ALLOWED_REVIEW_STATUSES

    def test_review_checks_must_be_explicit(self):
        review = VisualReview()
        d = review_to_dict(review)
        restored = review_from_dict(d)
        for criterion in VISUAL_REVIEW_CRITERIA:
            assert restored.checks[criterion] is None, (
                f"{criterion} wurde implizit gesetzt"
            )


# ============================================================================
# Alte PNGs werden nicht in neue Kontaktansicht uebernommen
# ============================================================================


class TestStalePngsNotReferenced:
    """Sicherstellen, dass die Kontaktansicht nur aktuelle PNGs referenziert."""

    def test_contact_sheet_only_lists_given_pngs(self, tmp_path):
        stale = _dummy_png(tmp_path, "page-old.png")
        current = _dummy_png(tmp_path, "page-01.png")
        pdf = tmp_path / "test.pdf"
        pdf.write_bytes(b"%PDF-1.4")

        html = generate_contact_sheet([current], pdf, pdf_hash="h", page_count=1)
        assert "page-01.png" in html
        assert "page-old.png" not in html

    def test_clean_old_pngs_removes_them(self, tmp_path):
        from expose_poc.visual_review_package import _clean_old_pngs

        pages_dir = tmp_path / "pages"
        pages_dir.mkdir()
        for i in range(1, 4):
            (pages_dir / f"page-{i:02d}.png").write_bytes(b"\x89PNG")

        import os

        monkeypatch_module = pytest.MonkeyPatch()
        monkeypatch_module.setattr(
            "expose_poc.visual_review_package.PAGES_DIR", pages_dir
        )
        removed = _clean_old_pngs()
        assert removed == 3
        assert not list(pages_dir.glob("page-*.png"))


# ============================================================================
# Pipeline erzeugt funktionierendes Paket
# ============================================================================


class TestPipelineProducesValidPackage:
    def test_pipeline_ok_with_apartment_scenario(self, tmp_path, monkeypatch):
        from expose_poc.visual_review_package import _pipeline

        monkeypatch.setattr(
            "expose_poc.visual_review_package.OUTPUT_DIR", tmp_path / "outputs"
        )
        monkeypatch.setattr(
            "expose_poc.visual_review_package.PAGES_DIR",
            tmp_path / "outputs" / "pages",
        )
        monkeypatch.setattr(
            "expose_poc.visual_review_package.EXPORT_HTML",
            tmp_path / "outputs" / "_review_expose.html",
        )
        monkeypatch.setattr("expose_app.contact_sheet.OUTPUT_DIR", tmp_path / "outputs")
        monkeypatch.setattr(
            "expose_app.contact_sheet.CONTACT_SHEET_HTML",
            tmp_path / "outputs" / "contact_sheet.html",
        )
        monkeypatch.setattr(
            "expose_app.contact_sheet.REVIEW_PATH",
            tmp_path / "outputs" / "visual_review.json",
        )

        result = _pipeline("apartment")
        assert result["ok"], result.get("error", "pipeline failed")
        assert result["files"]["png_count"] > 0
        assert result["review_status"] == "pending"
        assert len(result["hashes"]["pdf_sha256"]) == 64
