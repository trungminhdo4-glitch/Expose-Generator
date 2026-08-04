"""Messung, semantische PDF-Pruefung, Rasterung und Vergleichsansicht."""

from __future__ import annotations

import hashlib
import json
import pathlib
import statistics
import sys

import pypdf

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
OUTPUTS = PROJECT_ROOT / "outputs"

EXPECTED_PAGES = 8
PAGE_TOLERANCE = 2
MIN_PDF_BYTES = 10_000

KEY_TEXTS = (
    "Kaufpreis",
    "Wohnfläche",
    "Zimmer",
    "Baujahr",
    "Etage",
    "Zustand",
    "Beschreibung",
    "Ausstattung",
    "Bildergalerie",
    "Energieinformationen",
    "Grundriss",
    "Kontakt",
    "595.000",
    "Berlin-Mustergarten",
    "Verbrauchsausweis",
    "62",
    "muster-partner.example",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path) -> str:
    return sha256_bytes(pathlib.Path(path).read_bytes())


def check_pdf_semantics(pdf_path, expected_pages: int = EXPECTED_PAGES) -> dict:
    """Semantische Pruefungen auf PDF-Ebene (pypdf)."""
    pdf_path = pathlib.Path(pdf_path)
    size = pdf_path.stat().st_size
    reader = pypdf.PdfReader(str(pdf_path))
    pages = reader.pages
    page_count = len(pages)

    page_texts = []
    for page in pages:
        page_texts.append((page.extract_text() or "").strip())

    image_counts = [len(page.images) for page in pages]
    total_images = sum(image_counts)

    all_text = "\n".join(page_texts)
    all_text_lower = all_text.lower()
    missing_keys = [key for key in KEY_TEXTS if key.lower() not in all_text_lower]
    empty_pages = [
        i + 1 for i, text in enumerate(page_texts) if not text and image_counts[i] == 0
    ]

    return {
        "path": str(pdf_path),
        "size_bytes": size,
        "page_count": page_count,
        "expected_pages": expected_pages,
        "pages_in_tolerance": abs(page_count - expected_pages) <= PAGE_TOLERANCE,
        "size_ok": size > MIN_PDF_BYTES,
        "total_images": total_images,
        "images_per_page": image_counts,
        "missing_key_texts": missing_keys,
        "empty_pages": empty_pages,
        "text_present": not missing_keys,
        "no_empty_pages": not empty_pages,
        "ok": (
            size > MIN_PDF_BYTES
            and abs(page_count - expected_pages) <= PAGE_TOLERANCE
            and not missing_keys
            and not empty_pages
        ),
    }


def rasterize_pdf(pdf_path, out_dir, dpi: int = 100) -> list[pathlib.Path]:
    """Alle Seiten als PNG rasterisieren (pypdfium2, keine Systemabhaengigkeiten)."""
    import pypdfium2 as pdfium

    pdf_path = pathlib.Path(pdf_path)
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = pdfium.PdfDocument(str(pdf_path))
    scale = dpi / 72.0
    paths = []
    for index in range(len(doc)):
        page = doc[index]
        bitmap = page.render(scale=scale)
        target = out_dir / f"page-{index + 1:02d}.png"
        bitmap.to_pil().save(target)
        paths.append(target)
    return paths


def build_comparison(
    playwright_pages: list[pathlib.Path], weasyprint_pages: list[pathlib.Path]
) -> dict:
    """Seite an Seite nebeneinander + differenz-Pixel-Metrik (Hilfsmetrik)."""
    from PIL import Image

    out_dir = OUTPUTS / "comparison"
    out_dir.mkdir(parents=True, exist_ok=True)
    if not weasyprint_pages:
        return {"status": "weasyprint_blocked", "comparisons": [], "diff_metrics": []}

    comparisons = []
    diff_metrics = []
    common = min(len(playwright_pages), len(weasyprint_pages))
    for index in range(common):
        left = Image.open(playwright_pages[index]).convert("RGB")
        right = Image.open(weasyprint_pages[index]).convert("RGB")
        width = max(left.width, right.width) * 2 + 24
        height = max(left.height, right.height)
        canvas = Image.new("RGB", (width, height), (255, 255, 255))
        canvas.paste(left, (0, 0))
        canvas.paste(right, (left.width + 24, 0))
        canvas.save(out_dir / f"side-by-side-{index + 1:02d}.png")
        comparisons.append(f"side-by-side-{index + 1:02d}.png")

        if left.size != right.size:
            right = right.resize(left.size)
        diff = Image.new("L", left.size)
        diff_pixels = 0
        pixels_left = left.load()
        pixels_right = right.load()
        for y in range(0, left.height, 3):
            for x in range(0, left.width, 3):
                p1 = pixels_left[x, y]
                p2 = pixels_right[x, y]
                if sum(abs(a - b) for a, b in zip(p1, p2)) > 90:
                    diff_pixels += 1
        diff_metrics.append(
            {
                "page": index + 1,
                "sampled_diff_pixels": diff_pixels,
                "note": "Hilfsmetrik, keine Layouttreue",
            }
        )
    return {"status": "ok", "comparisons": comparisons, "diff_metrics": diff_metrics}


def versions() -> dict:
    import platform

    return {
        "python": platform.python_version(),
        "playwright": _dist_version("playwright"),
        "weasyprint": _dist_version("weasyprint") or "blockiert (Pango fehlt)",
        "pypdf": _dist_version("pypdf"),
        "pillow": _dist_version("pillow"),
        "pypdfium2": _dist_version("pypdfium2"),
    }


def _dist_version(dist_name: str) -> str | None:
    from importlib.metadata import PackageNotFoundError, version

    try:
        return version(dist_name)
    except PackageNotFoundError:
        return None


def browser_version() -> dict:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        version = browser.version
        browser.close()
    return {"channel": "msedge", "browser_version": version}
