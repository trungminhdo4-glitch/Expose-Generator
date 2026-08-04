"""WeasyPrint-Renderer.

Auf Windows OHNE systemweit installierte Pango/GTK-Runtime ist WeasyPrint 69
nicht importierbar (libgobject-2.0-0). Das ist ein dokumentierter,
operativer Blocker: KEINE Systeminstallation ohne Owner-Freigabe. Das Modul
prueft den Blocker beim Import sauber und liefert einen strukturierten
Blocker-Bericht.
"""

from __future__ import annotations

import pathlib
import sys
import time
import traceback

BLOCKER_MESSAGE = (
    "WeasyPrint 69.0 ist auf diesem Windows-System nicht importierbar: die "
    "nativen Pango/GLib-Bibliotheken (libgobject-2.0-0.dll usw.) fehlen. "
    "Eine Abhilfe erfordert eine systemweite GTK3-/Pango-Runtime-Installation, "
    "die laut Owner-Gates ohne ausdrueckliche Freigabe verboten ist."
)


def weasyprint_status() -> dict:
    """Strukturierter Status: ok / blocked mit technischer Ursache."""
    try:
        import weasyprint  # noqa: PLC0415

        version = getattr(weasyprint, "__version__", "unbekannt")
        return {"status": "ok", "version": version, "blocker": None}
    except Exception as exc:  # noqa: BLE001 - Blocker-Diagnose, wird dokumentiert
        return {
            "status": "blocked",
            "version": None,
            "blocker": BLOCKER_MESSAGE,
            "error_type": type(exc).__name__,
            "error_detail": str(exc),
        }


def render_pdf(html_path: str, pdf_path: str) -> dict:
    """Rendert HTML in PDF via WeasyPrint oder liefert den Blocker-Bericht."""
    status = weasyprint_status()
    if status["status"] != "ok":
        status["rendered"] = False
        return status
    import weasyprint  # noqa: PLC0415

    started = time.perf_counter()
    weasyprint.HTML(filename=html_path).write_pdf(pdf_path)
    elapsed = time.perf_counter() - started
    return {
        "status": "ok",
        "rendered": True,
        "render_seconds": round(elapsed, 3),
    }


def main() -> int:
    from expose_poc.render_html import OUTPUT_HTML

    pdf_path = (
        pathlib.Path(__file__).resolve().parent.parent.parent
        / "outputs"
        / "weasyprint"
        / "expose_weasyprint.pdf"
    )
    result = render_pdf(str(OUTPUT_HTML), str(pdf_path))
    if result.get("status") != "ok":
        print(f"BLOCKED  WeasyPrint ({result.get('error_type', 'n/a')})")
        print(f"    {result['blocker']}")
        print(f"    {result.get('error_detail', '')}")
        return 1
    print(f"OK  PDF: {pdf_path} ({pdf_path.stat().st_size} bytes)")
    print(f"    render_seconds={result['render_seconds']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
