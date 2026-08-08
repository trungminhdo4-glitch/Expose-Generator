"""Playwright-Renderer (Chromium-Engine via systemseitig installiertem MS Edge).

Feste Konfiguration:
- channel="msedge", headless, fester Viewport (A4 bei 96 dpi)
- Format A4, print_background=True, definierte Raender (16mm/14mm)
- Header/Footer ueber Playwright header_template/footer_template
  (dokumentierte renderer-spezifische Ausnahme, Werte identisch zu den
  CSS-@page-Margins, die der WeasyPrint-Pfad verwenden wuerde)
- Warten auf fonts.ready und networkidle; alle Netzwerk-Requests
  ausserhalb file:// werden abgebrochen und gezaehlt.
"""

from __future__ import annotations

import pathlib
import sys
import time

from playwright.sync_api import Page, sync_playwright

PAGE_MARGIN = {"top": "16mm", "bottom": "16mm", "left": "14mm", "right": "14mm"}

HEADER_TEMPLATE = """<div style="width:100%;font-family:'Segoe UI',Arial,sans-serif;font-size:7.5pt;color:#6B6B6B;">
<span style="float:left;">Muster &amp; Partner Immobilien GmbH &mdash; fiktives Expos&eacute;</span>
<span style="float:right;">Berlin-Mustergarten</span></div>"""

FOOTER_TEMPLATE = """<div style="width:100%;font-family:'Segoe UI',Arial,sans-serif;font-size:7.5pt;color:#6B6B6B;">
<span style="float:left;">Alle Angaben fiktiv &mdash; kein Angebot</span>
<span style="float:right;">Seite <span class="pageNumber"></span> von <span class="totalPages"></span></span></div>"""


class BlockedRequestError(RuntimeError):
    """Wird geworfen, wenn waehrend des Renderns externe Ressourcen abgerufen werden."""


class PageOverflowError(RuntimeError):
    """Inhalt einer festen A4-Seite laeuft ueber (Premium-Layout-QA).

    Lieber lauter Abbruch als ein PDF mit abgeschnittenen Elementen.
    """


# JS-Messung: feste .page-Container, deren Inhalt hoeher ist als die Seite.
# Toleranz 3px gegen Subpixel-Rundung.
_OVERFLOW_PROBE = """
() => Array.from(document.querySelectorAll('.page'))
  .map((el, i) => ({ page: i + 1, over: el.scrollHeight - el.clientHeight }))
  .filter((x) => x.over > 3)
"""


def install_request_guard(
    page: Page, blocked_urls: list[str] | None = None
) -> list[str]:
    """Alle Requests ausser file:// abbrechen und protokollieren.

    Wichtig: file://-Requests werden NICHT durch page.route geschleust
    (route.continue_() fuer file://-URLs kann auf Windows das Laden von
    CSS/Bildern brechen). Externe Schemata werden direkt abgebrochen.
    """
    blocked: list[str] = blocked_urls if blocked_urls is not None else []

    def on_request(request) -> None:
        if not request.url.startswith("file://"):
            blocked.append(request.url)

    def on_route(route) -> None:
        blocked.append(route.request.url)
        route.abort()

    page.on("request", on_request)
    page.route("http://**/*", on_route)
    page.route("https://**/*", on_route)
    page.route("ws://**/*", on_route)
    page.route("wss://**/*", on_route)
    return blocked


def render_pdf(
    html_path: str,
    pdf_path: str,
    blocked_urls: list[str] | None = None,
    close_browser: bool = False,
    full_bleed: bool = False,
) -> dict:
    """Rendert ein HTML-Dokument in eine A4-PDF-Datei.

    full_bleed=True (Premium-Layout): Randlos drucken (margin 0, keine
    Playwright-Header/Footer — Kopf- und Fusszeilen liegen im Dokument),
    zusaetzlich Ueberlaufpruefung der festen A4-Seitencontainer.
    Liefert ein Timing-Diktat mit Startzeit, Ladezeit und Renderzeit.
    """
    started = time.perf_counter()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1240, "height": 1754})
        blocked = install_request_guard(page, blocked_urls)
        page.goto(pathlib.Path(html_path).resolve().as_uri(), wait_until="networkidle")
        page.evaluate("document.fonts.ready.then(() => true)")
        load_elapsed = time.perf_counter() - started

        if full_bleed:
            overflowing = page.evaluate(_OVERFLOW_PROBE)
            if overflowing:
                browser.close()
                pages = ", ".join(
                    f"Seite {o['page']} (+{o['over']}px)" for o in overflowing
                )
                raise PageOverflowError(
                    f"Inhalt laeuft ueber feste A4-Seiten hinaus: {pages}. "
                    "Texte kuerzen oder Layoutkapazitaet pruefen."
                )

        render_started = time.perf_counter()
        if full_bleed:
            page.pdf(
                path=pdf_path,
                format="A4",
                print_background=True,
                margin={"top": "0", "bottom": "0", "left": "0", "right": "0"},
                display_header_footer=False,
                prefer_css_page_size=True,
            )
        else:
            page.pdf(
                path=pdf_path,
                format="A4",
                print_background=True,
                margin=PAGE_MARGIN,
                display_header_footer=True,
                header_template=HEADER_TEMPLATE,
                footer_template=FOOTER_TEMPLATE,
            )
        render_elapsed = time.perf_counter() - render_started
        if blocked:
            raise BlockedRequestError(f"Externe Requests waehrend Rendering: {blocked}")
        browser.close()
    return {
        "started_epoch": round(started, 3),
        "load_seconds": round(load_elapsed, 3),
        "render_seconds": round(render_elapsed, 3),
        "total_seconds": round(load_elapsed + render_elapsed, 3),
    }


def main() -> int:
    from expose_poc.render_html import OUTPUT_HTML, build_html_file
    from expose_poc.fixture import build_property

    build_html_file(build_property())
    pdf_path = (
        pathlib.Path(__file__).resolve().parent.parent.parent
        / "outputs"
        / "playwright"
        / "expose_playwright.pdf"
    )
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    timing = render_pdf(str(OUTPUT_HTML), str(pdf_path))
    print(f"OK  PDF: {pdf_path} ({pdf_path.stat().st_size} bytes)")
    for key, value in timing.items():
        print(f"    {key}={value}s" if "seconds" in key else f"    {key}={value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
