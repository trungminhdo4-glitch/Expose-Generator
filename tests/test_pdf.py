"""PDF-Erzeugung: Existenz, Seitenzahl, Textvollstaendigkeit, keine leeren Seiten."""

from __future__ import annotations

from expose_poc.metrics import check_pdf_semantics


def test_pdf_created_and_sized(playwright_pdf):
    assert playwright_pdf.exists()
    assert playwright_pdf.stat().st_size > 10_000


def test_page_count_within_tolerance(playwright_pdf):
    semantics = check_pdf_semantics(playwright_pdf)
    assert semantics["pages_in_tolerance"], (
        f"Seitenzahl {semantics['page_count']} ausserhalb 8±2"
    )


def test_key_texts_present(playwright_pdf):
    semantics = check_pdf_semantics(playwright_pdf)
    assert semantics["text_present"], (
        f"Fehlende Texte: {semantics['missing_key_texts']}"
    )


def test_no_empty_pages(playwright_pdf):
    semantics = check_pdf_semantics(playwright_pdf)
    assert semantics["no_empty_pages"], f"Leere Seiten: {semantics['empty_pages']}"


def test_images_embedded(playwright_pdf):
    semantics = check_pdf_semantics(playwright_pdf)
    assert semantics["total_images"] >= 5, semantics["images_per_page"]


def test_overall_semantics_ok(playwright_pdf):
    assert check_pdf_semantics(playwright_pdf)["ok"]
