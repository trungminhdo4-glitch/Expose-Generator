"""Visuelles Abnahmepaket: Referenz-PDF + Rasterung + Kontaktansicht + Review.

Syntax:
  .\\.venv\\Scripts\\python.exe -m expose_poc.visual_review_package
  .\\.venv\\Scripts\\python.exe -m expose_poc.visual_review_package --scenario apartment

Erzeugt:
  - outputs/prototype/reference_expose.html
  - outputs/prototype/reference_expose.pdf
  - outputs/prototype/pages/page-01.png .. page-0N.png
  - outputs/prototype/contact_sheet.html
  - outputs/prototype/visual_review.json
"""

from __future__ import annotations

import json
import pathlib
import shutil
import sys
import time
import hashlib

from expose_poc.metrics import browser_version, rasterize_pdf, versions
from expose_poc.render_html import css_sha256, render_html as poc_render_html

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "prototype"
PAGES_DIR = OUTPUT_DIR / "pages"

REF_HTML = OUTPUT_DIR / "reference_expose.html"
REF_PDF = OUTPUT_DIR / "reference_expose.pdf"
# HTML zum Rendern muss im outputs-Root liegen (relative ../static/-Pfade)
EXPORT_HTML = PROJECT_ROOT / "outputs" / "_review_expose.html"


def _sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _clean_old_pngs() -> int:
    """Entfernt alte PNGs vor neuem Rasterlauf."""
    removed = 0
    if PAGES_DIR.is_dir():
        for png in sorted(PAGES_DIR.glob("page-*.png")):
            png.unlink()
            removed += 1
        # Entferne auch das Verzeichnis wenn leer
        try:
            PAGES_DIR.rmdir()
        except OSError:
            pass
    return removed


def _fill_contact_defaults(draft):
    """Leere Kontaktfelder mit fiktiven Defaults fuellen (nur fuer Referenz-PDF)."""
    from expose_app.draft import default_draft

    default = default_draft()
    contact = draft.contact
    default_contact = default.contact
    if not contact.agency_name.strip():
        contact.agency_name = default_contact.agency_name
    if not contact.agent_name.strip():
        contact.agent_name = default_contact.agent_name
    if not contact.street.strip():
        contact.street = default_contact.street
    if not contact.zip_code.strip():
        contact.zip_code = default_contact.zip_code
    if not contact.city.strip():
        contact.city = default_contact.city
    if not contact.phone.strip():
        contact.phone = default_contact.phone
    if not contact.email.strip():
        contact.email = default_contact.email
    if not contact.licence_note.strip():
        contact.licence_note = default_contact.licence_note


def _pipeline(scenario_id: str | None = None) -> dict:
    """Komplette visuelle Abnahmepipeline."""
    result: dict = {"ok": False, "steps": {}}

    # ---- 1. Property + Draft aus Szenario ----
    t0 = time.perf_counter()
    if scenario_id:
        from expose_app.scenarios import SCENARIOS

        if scenario_id not in SCENARIOS:
            result["error"] = f"Unbekanntes Szenario: {scenario_id!r}"
            return result
        scenario = SCENARIOS[scenario_id]
        from expose_app.session import scenario_to_draft

        draft = scenario_to_draft(scenario)
    else:
        scenario_id = "fixture-default"
        from expose_app.draft import default_draft

        draft = default_draft()
    from expose_app.draft import build_property, draft_to_dict, render_extras_for

    # Fuelle leere Kontaktfelder mit fiktiven Standardwerten (fuer Referenz-PDF)
    _fill_contact_defaults(draft)

    prop = build_property(draft)
    data_json = json.dumps(draft_to_dict(draft), sort_keys=True, ensure_ascii=False)
    data_hash = _sha256_text(data_json)
    result["steps"]["build_property"] = round(time.perf_counter() - t0, 3)

    # ---- 2. HTML rendern ----
    t1 = time.perf_counter()
    extras = render_extras_for(draft)
    html_content = poc_render_html(prop, extras)
    html_hash = _sha256_text(html_content)
    css_hash = css_sha256()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    # HTML im outputs-Root fuer korrekte relative ../static/-Pfade
    EXPORT_HTML.parent.mkdir(parents=True, exist_ok=True)
    EXPORT_HTML.write_text(html_content, encoding="utf-8")
    # Kopie in prototype/ als Referenz
    REF_HTML.write_text(html_content, encoding="utf-8")
    result["steps"]["render_html"] = round(time.perf_counter() - t1, 3)

    # ---- 3. PDF exportieren ----
    t2 = time.perf_counter()
    from expose_poc.render_playwright import render_pdf

    timing = render_pdf(str(EXPORT_HTML), str(REF_PDF))
    pdf_hash = _sha256_file(REF_PDF)
    pdf_size = REF_PDF.stat().st_size
    result["steps"]["render_pdf"] = round(time.perf_counter() - t2, 3)

    # ---- 4. Seitenzahl ermitteln ----
    import pypdf

    reader = pypdf.PdfReader(str(REF_PDF))
    page_count = len(reader.pages)
    reader.close()

    # ---- 5. PNGs rasterisieren ----
    t3 = time.perf_counter()
    _clean_old_pngs()
    png_paths = rasterize_pdf(REF_PDF, PAGES_DIR, dpi=100)
    result["steps"]["rasterize"] = round(time.perf_counter() - t3, 3)

    # ---- 6. Versionen ermitteln ----
    vers = versions()
    bver = browser_version()
    renderer_ver = f"playwright {vers.get('playwright', '?')}"
    browser_ver = f"msedge {bver.get('browser_version', '?')}"

    # ---- 7. Kontaktansicht erzeugen ----
    t4 = time.perf_counter()
    from expose_app.contact_sheet import write_contact_sheet

    contact_path = write_contact_sheet(
        png_paths=png_paths,
        pdf_path=REF_PDF,
        pdf_hash=pdf_hash,
        html_hash=html_hash,
        data_hash=data_hash,
        scenario_id=scenario_id,
        renderer_version=renderer_ver,
        browser_version=browser_ver,
        page_count=page_count,
        pdf_size_bytes=pdf_size,
    )
    result["steps"]["contact_sheet"] = round(time.perf_counter() - t4, 3)

    # ---- 8. Review initialisieren/aktualisieren ----
    t5 = time.perf_counter()
    from expose_app.contact_sheet import init_or_update_review, load_review

    review = init_or_update_review(
        pdf_hash=pdf_hash,
        html_hash=html_hash,
        data_hash=data_hash,
        scenario_id=scenario_id,
    )
    result["steps"]["review"] = round(time.perf_counter() - t5, 3)

    # ---- Ergebnis zusammenbauen ----
    result["ok"] = True
    result["scenario_id"] = scenario_id
    result["files"] = {
        "html": str(REF_HTML),
        "pdf": str(REF_PDF),
        "pages_dir": str(PAGES_DIR),
        "png_count": len(png_paths),
        "contact_sheet": str(contact_path),
        "review": str(PROJECT_ROOT / "outputs" / "prototype" / "visual_review.json"),
    }
    result["hashes"] = {
        "pdf_sha256": pdf_hash,
        "html_sha256": html_hash,
        "data_sha256": data_hash,
        "css_sha256": css_hash,
    }
    result["details"] = {
        "page_count": page_count,
        "pdf_size_bytes": pdf_size,
        "pdf_size_kb": round(pdf_size / 1024, 1),
        "renderer": renderer_ver,
        "browser": browser_ver,
        "versions": vers,
    }
    result["review_status"] = review.status
    result["total_seconds"] = round(time.perf_counter() - t0, 3)

    return result


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(
        description="Visuelles Abnahmepaket fuer Owner-Review",
    )
    parser.add_argument(
        "--scenario",
        type=str,
        default=None,
        choices=("apartment", "house", "rental", "rebranding"),
        help="Synthetisches Szenario (Default: kanonisches Fixture)",
    )
    args = parser.parse_args()

    print("=== Visuelles Abnahmepaket ===\n")
    scenario_id = args.scenario

    result = _pipeline(scenario_id)
    if not result["ok"]:
        print(f"FEHLER: {result.get('error', 'Unbekannter Fehler')}")
        return 1

    print(f"Szenario: {result['scenario_id']}")
    print(f"PDF-Seiten: {result['details']['page_count']}")
    print(f"PDF-Groesse: {result['details']['pdf_size_kb']} KB")
    print(f"PDF SHA-256: {result['hashes']['pdf_sha256']}")
    print(f"HTML SHA-256: {result['hashes']['html_sha256']}")
    print(f"CSS SHA-256: {result['hashes']['css_sha256']}")
    print(f"Renderer: {result['details']['renderer']}")
    print(f"Browser: {result['details']['browser']}")
    print(f"Review-Status: {result['review_status']}\n")

    print("Dateien:")
    for name, path in result["files"].items():
        print(f"  {name}: {path}")

    print(f"\nDauer: {result['total_seconds']} s")
    print(f"  build:   {result['steps'].get('build_property', '-')} s")
    print(f"  html:    {result['steps'].get('render_html', '-')} s")
    print(f"  pdf:     {result['steps'].get('render_pdf', '-')} s")
    print(f"  raster:  {result['steps'].get('rasterize', '-')} s")
    print(f"  sheet:   {result['steps'].get('contact_sheet', '-')} s")
    print(f"  review:  {result['steps'].get('review', '-')} s")

    print("\nOwner-Schritte:")
    print(f"  1. Kontaktansicht oeffnen: {result['files']['contact_sheet']}")
    print(f"  2. PDF oeffnen: {result['files']['pdf']}")
    print(f"  3. Review ausfuellen: {result['files']['review']}")
    print(f"  4. Anleitung: docs/visual-review-guide.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
