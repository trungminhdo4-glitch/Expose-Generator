"""Kompletter Benchmark: HTML -> Hashes -> Cold+3xWarm Render -> semantische
Pruefung -> Rasterung -> Vergleich. Schreibt outputs/benchmark_report.json
und druckt eine Konsolentabelle.
"""

from __future__ import annotations

import json
import pathlib
import statistics
import sys
import time

from expose_poc.fixture import build_property, prop_sha256
from expose_poc.metrics import (
    OUTPUTS,
    browser_version,
    build_comparison,
    check_pdf_semantics,
    rasterize_pdf,
    versions,
)
from expose_poc.render_html import build_html_file, css_sha256
from expose_poc.render_playwright import FOOTER_TEMPLATE, HEADER_TEMPLATE, PAGE_MARGIN
from expose_poc.render_weasyprint import weasyprint_status

PLAYWRIGHT_PDF = OUTPUTS / "playwright" / "expose_playwright.pdf"
WEASYPRINT_PDF = OUTPUTS / "weasyprint" / "expose_weasyprint.pdf"
REPORT_PATH = OUTPUTS / "benchmark_report.json"
WARM_RUNS = 3


def _run_playwright_benchmark(html_path: str) -> dict:
    from playwright.sync_api import sync_playwright

    timings = {"cold": None, "warm": []}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 1240, "height": 1754})
        blocked: list[str] = []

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

        cold_started = time.perf_counter()
        page.goto(html_path, wait_until="networkidle")
        page.evaluate("document.fonts.ready.then(() => true)")
        pdf_options = {
            "path": PLAYWRIGHT_PDF,
            "format": "A4",
            "print_background": True,
            "margin": PAGE_MARGIN,
            "display_header_footer": True,
            "header_template": HEADER_TEMPLATE,
            "footer_template": FOOTER_TEMPLATE,
        }
        page.pdf(**pdf_options)
        timings["cold"] = round(time.perf_counter() - cold_started, 3)

        for _ in range(WARM_RUNS):
            warm_started = time.perf_counter()
            page.pdf(**pdf_options)
            timings["warm"].append(round(time.perf_counter() - warm_started, 3))

        browser.close()
    if blocked:
        timings["blocked_requests"] = blocked
    return timings


def main() -> int:
    print("=== Experiment 3: PDF-Renderer-Shootout ===\n")
    prop = build_property()
    html_path, html_sha = build_html_file(prop)
    html_path = html_path.replace("\\", "/")

    report: dict = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "versions": versions(),
        "browser": browser_version(),
        "hashes": {
            "fixture_json": prop_sha256(),
            "final_html": html_sha,
            "css": css_sha256(),
        },
        "weasyprint": weasyprint_status(),
    }

    print("\n--- Playwright (Cold + 3 Warm) ---")
    pw_timing = _run_playwright_benchmark(html_path)
    report["playwright_timing"] = pw_timing
    warm_median = statistics.median(pw_timing["warm"])
    print(
        f"cold={pw_timing['cold']}s  warm={pw_timing['warm']}  median={warm_median:.3f}s  slowest={max(pw_timing['warm']):.3f}s"
    )

    print("\n--- Semantische Pruefung (Playwright-PDF) ---")
    semantics = check_pdf_semantics(PLAYWRIGHT_PDF)
    report["semantics"] = semantics
    print(json.dumps(semantics, indent=2))

    print("\n--- Rasterung (100 dpi) ---")
    pw_pages = rasterize_pdf(PLAYWRIGHT_PDF, OUTPUTS / "playwright" / "pages")
    print(f"playwright: {len(pw_pages)} Seiten -> outputs/playwright/pages/")
    if WEASYPRINT_PDF.exists() and WEASYPRINT_PDF.stat().st_size > 0:
        wp_pages = rasterize_pdf(WEASYPRINT_PDF, OUTPUTS / "weasyprint" / "pages")
        print(f"weasyprint: {len(wp_pages)} Seiten -> outputs/weasyprint/pages/")
    else:
        wp_pages = []
        print("weasyprint: kein PDF (Blocker)")

    print("\n--- Automatisierte visuelle Befunde (Pixel-Hilfsmetriken) ---")
    from expose_poc.visual_check import analyze_all

    visual = analyze_all(OUTPUTS / "playwright" / "pages")
    report["visual_findings"] = visual
    blanks = [f["page"] for f in visual if f["blank_page"]]
    print(f"leere Seiten: {blanks if blanks else 'keine'}")
    for finding in visual:
        print(
            f"  {finding['page']}: std={finding['std_dev']} "
            f"texture={finding['texture_ratio']} header_ink={finding['header_zone_ink']}"
        )

    print("\n--- Vergleichsansicht ---")
    comparison = build_comparison(pw_pages, wp_pages)
    report["comparison"] = comparison
    print(json.dumps(comparison, indent=2))

    REPORT_PATH.write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"\nReport: {REPORT_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
