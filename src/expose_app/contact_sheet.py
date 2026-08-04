"""Visuelle Kontaktansicht: PNG-Seiten + Metadaten + Review-Maske.

Erzeugt eine nummerierte HTML-Kontaktseite aller PDF-Seiten als
Vorschaubilder mit umfassenden Metadaten.

Erwartet, dass der Aufrufer vorher PNGs aus dem PDF gerastert hat
(z. B. ueber expose_poc.metrics.rasterize_pdf).
"""

from __future__ import annotations

import datetime
import hashlib
import html as html_mod
import json
import os
import pathlib
import shutil

from expose_app.result_schema import (
    ALLOWED_REVIEW_STATUSES,
    VISUAL_REVIEW_CRITERIA,
    VisualReview,
    review_from_dict,
    review_to_dict,
)

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "prototype"
REVIEW_PATH = OUTPUT_DIR / "visual_review.json"
CONTACT_SHEET_HTML = OUTPUT_DIR / "contact_sheet.html"
ARCHIVE_DIR = OUTPUT_DIR / "review_archive"


def _esc(value: str) -> str:
    return html_mod.escape(value, quote=False)


def generate_contact_sheet(
    png_paths: list[pathlib.Path],
    pdf_path: pathlib.Path,
    pdf_hash: str,
    html_hash: str = "",
    data_hash: str = "",
    scenario_id: str = "",
    renderer_version: str = "",
    browser_version: str = "",
    page_count: int = 0,
    pdf_size_bytes: int = 0,
) -> str:
    """HTML-Kontaktansicht mit allen PDF-Seiten und vollstaendigen Metadaten."""
    generated_at = datetime.datetime.now(datetime.timezone.utc).isoformat(
        timespec="seconds"
    )

    rows = []
    for i, png in enumerate(png_paths, 1):
        rel_png = (
            str(png.relative_to(OUTPUT_DIR)).replace("\\", "/")
            if png.is_relative_to(OUTPUT_DIR)
            else str(png).replace("\\", "/")
        )
        rows.append(
            f"""
    <div class="page">
      <div class="page-number">Seite {i}</div>
      <a href="{_esc(rel_png)}" target="_blank" class="page-link">
        <img src="{_esc(rel_png)}" alt="Seite {i}" loading="lazy">
      </a>
      <div class="page-filename">{_esc(png.name)}</div>
    </div>"""
        )
    gallery = "\n".join(rows)

    metas = [
        ("Szenario", scenario_id) if scenario_id else None,
        ("PDF-Datei", pdf_path.name),
        ("PDF SHA-256", pdf_hash),
        ("HTML SHA-256", html_hash) if html_hash else None,
        ("Daten SHA-256", data_hash) if data_hash else None,
        ("Seiten", str(page_count)),
        ("PDF-Größe", _format_bytes(pdf_size_bytes)),
        ("Renderer", renderer_version) if renderer_version else None,
        ("Browser", browser_version) if browser_version else None,
        ("Erstellt", generated_at),
    ]
    meta_rows = []
    for item in metas:
        if item is None:
            continue
        meta_rows.append(
            f'  <div class="meta-row"><span class="meta-label">{_esc(item[0])}:</span> <span class="meta-value">{_esc(item[1])}</span></div>'
        )

    html_content = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<title>Exposé-Kontaktansicht — {_esc(scenario_id or "Referenz")}</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #f0f0f0;
         color: #2B2B2B; max-width: 1200px; margin: 0 auto; padding: 20px; }}
  h1 {{ font-family: Georgia, serif; font-size: 22pt; margin-bottom: 10px; }}
  .meta-box {{ background: #fff; border: 1px solid #ddd; border-radius: 4px;
              padding: 16px; margin-bottom: 24px; }}
  .meta-row {{ display: flex; padding: 3px 0; font-size: 9pt; }}
  .meta-label {{ color: #6B6B6B; min-width: 140px; font-weight: 600; }}
  .meta-value {{ font-family: 'Consolas', 'Courier New', monospace; font-size: 8.5pt;
                 word-break: break-all; }}
  .gallery {{ column-count: 2; column-gap: 16px; }}
  .page {{ break-inside: avoid; margin-bottom: 16px; background: #fff;
           border: 1px solid #ddd; border-radius: 4px; overflow: hidden; }}
  .page-number {{ background: #1F4E5F; color: #fff; padding: 4px 12px;
                  font-size: 9pt; font-weight: 600; }}
  .page-link {{ display: block; }}
  .page img {{ width: 100%; display: block; }}
  .page-filename {{ padding: 4px 12px; font-size: 8pt; color: #6B6B6B; }}
  .review-section {{ margin-top: 32px; background: #fff; border: 1px solid #ddd;
                     border-radius: 4px; padding: 20px; }}
  .review-section h2 {{ font-size: 14pt; margin-bottom: 12px; }}
  .status-badge {{ display: inline-block; padding: 2px 10px; border-radius: 3px;
                   font-size: 10pt; font-weight: 600; margin-left: 8px; }}
  .status-pending {{ background: #f0e6c8; color: #8a6d14; }}
  .status-approved {{ background: #d4edda; color: #155724; }}
  .status-rejected {{ background: #f8d7da; color: #721c24; }}
  .criteria {{ list-style: none; }}
  .criteria li {{ padding: 6px 0; border-bottom: 1px solid #eee; font-size: 10pt; }}
  .criteria li::before {{ content: '☐ '; color: #C8A165; font-size: 12pt; }}
  .hash-section {{ margin-top: 16px; padding: 12px; background: #fafafa;
                   border-radius: 3px; font-size: 8.5pt; font-family: monospace; }}
  .hash-section span {{ display: block; word-break: break-all; }}
</style>
</head>
<body>
<h1>Exposé-Kontaktansicht</h1>
<div class="meta-box">
{chr(10).join(meta_rows)}
</div>
<div class="gallery">
{gallery}
</div>
<div class="review-section">
  <h2>Visuelle Prüfkriterien</h2>
  <ol class="criteria">
"""
    for criterion in VISUAL_REVIEW_CRITERIA:
        html_content += f"    <li>{_esc(criterion)}</li>\n"

    html_content += """  </ol>
</div>
</body>
</html>"""
    return html_content


def _format_bytes(size: int) -> str:
    if size == 0:
        return "0 B"
    units = ("B", "KB", "MB")
    unit_index = 0
    value = float(size)
    while value >= 1024 and unit_index < len(units) - 1:
        value /= 1024
        unit_index += 1
    return f"{value:.1f} {units[unit_index]}"


def write_contact_sheet(
    png_paths: list[pathlib.Path],
    pdf_path: pathlib.Path,
    pdf_hash: str,
    html_hash: str = "",
    data_hash: str = "",
    scenario_id: str = "",
    renderer_version: str = "",
    browser_version: str = "",
    page_count: int = 0,
    pdf_size_bytes: int = 0,
) -> pathlib.Path:
    html = generate_contact_sheet(
        png_paths=png_paths,
        pdf_path=pdf_path,
        pdf_hash=pdf_hash,
        html_hash=html_hash,
        data_hash=data_hash,
        scenario_id=scenario_id,
        renderer_version=renderer_version,
        browser_version=browser_version,
        page_count=page_count,
        pdf_size_bytes=pdf_size_bytes,
    )
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    CONTACT_SHEET_HTML.write_text(html, encoding="utf-8")
    return CONTACT_SHEET_HTML


def default_review(scenario_id: str = "") -> VisualReview:
    return VisualReview(scenario_id=scenario_id)


def load_review(review_path: pathlib.Path | None = None) -> VisualReview:
    target = review_path or REVIEW_PATH
    if not target.exists():
        return default_review()
    data = json.loads(target.read_text(encoding="utf-8"))
    return review_from_dict(data)


def save_review(
    review: VisualReview, review_path: pathlib.Path | None = None
) -> pathlib.Path:
    target = review_path or REVIEW_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(review_to_dict(review), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return target


def archive_existing_review(
    review_path: pathlib.Path | None = None,
) -> pathlib.Path | None:
    """Archiviere alte Review-Datei bevor sie ueberschrieben wird."""
    target = review_path or REVIEW_PATH
    if not target.exists():
        return None
    review = load_review(target)
    if review.status == "pending" and not review.pdf_sha256:
        return None
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d_%H%M%S")
    archive_name = f"visual_review_{timestamp}.json"
    archive_path = ARCHIVE_DIR / archive_name
    shutil.copy2(target, archive_path)
    return archive_path


def init_or_update_review(
    pdf_hash: str,
    html_hash: str = "",
    data_hash: str = "",
    scenario_id: str = "",
    review_path: pathlib.Path | None = None,
) -> VisualReview:
    """Initialisiert oder aktualisiert die Review-Datei.

    Regeln:
    - Existiert keine Review: neue pending-Review schreiben.
    - Existiert eine Review mit anderem PDF-Hash:
      alte Review archivieren, neue pending-Review schreiben.
    - Existiert eine Review mit gleichem PDF-Hash:
      bestehende Review NICHT ueberschreiben (menschlicher Review bleibt).
      Nur fehlende Hashes ergaenzen (pdf, html, data).
    """
    target = review_path or REVIEW_PATH

    if not target.exists():
        review = VisualReview(
            scenario_id=scenario_id,
            pdf_sha256=pdf_hash,
            html_sha256=html_hash,
            data_sha256=data_hash,
        )
        save_review(review, target)
        return review

    existing = load_review(target)

    if existing.pdf_sha256 != pdf_hash:
        archive_existing_review(target)
        review = VisualReview(
            scenario_id=scenario_id or existing.scenario_id,
            pdf_sha256=pdf_hash,
            html_sha256=html_hash,
            data_sha256=data_hash,
        )
        save_review(review, target)
        return review

    if not existing.pdf_sha256:
        existing.pdf_sha256 = pdf_hash
    if not existing.html_sha256:
        existing.html_sha256 = html_hash
    if not existing.data_sha256:
        existing.data_sha256 = data_hash
    if not existing.scenario_id:
        existing.scenario_id = scenario_id
    save_review(existing, target)
    return existing


def review_needs_human_check(review: VisualReview) -> bool:
    return review.status in ("pending",)


def _hash_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compute_hash(path: pathlib.Path) -> str:
    return _hash_file(path)
