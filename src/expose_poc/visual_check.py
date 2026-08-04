"""Automatisierte visuelle Befunde auf Pixel-Basis (Hilfsmetriken).

Keine Erkennung von Layouttreue — nur messbare Signale: leere Seiten,
Inhalts-Bounding-Box, Header/Footer-Zonen, bildaehnliche Flaechenteile.
Die PNGs dienen zusaetzlich der menschlichen Sichtpruefung.
"""

from __future__ import annotations

import pathlib
import statistics

from PIL import Image


def analyze_page(png_path, margin_mm: float = 16.0, dpi: int = 100) -> dict:
    """Analysiert eine gerasterte Seite auf offensichtliche Layoutfehler."""
    img = Image.open(png_path).convert("RGB")
    width, height = img.size
    pixels = img.load()

    sample = [pixels[x, y] for y in range(0, height, 4) for x in range(0, width, 4)]
    mean = tuple(round(statistics.mean(c[c_i] for c in sample)) for c_i in range(3))
    std = statistics.mean(statistics.pstdev(c[c_i] for c in sample) for c_i in range(3))

    margin_px = int(margin_mm / 25.4 * dpi)
    header_zone = [
        pixels[x, y] for x in range(0, width, 3) for y in range(0, margin_px, 2)
    ]
    footer_zone = [
        pixels[x, y]
        for x in range(0, width, 3)
        for y in range(height - margin_px, height, 2)
    ]
    header_dark = sum(1 for c in header_zone if sum(c) < 700) / max(1, len(header_zone))
    footer_dark = sum(1 for c in footer_zone if sum(c) < 700) / max(1, len(footer_zone))

    min_x, min_y, max_x, max_y = width, height, 0, 0
    for y in range(0, height, 3):
        for x in range(0, width, 3):
            r, g, b = pixels[x, y]
            if abs(r - mean[0]) + abs(g - mean[1]) + abs(b - mean[2]) > 60:
                min_x, min_y = min(min_x, x), min(min_y, y)
                max_x, max_y = max(max_x, x), max(max_y, y)
    content_box = None
    if max_x > min_x:
        content_box = [min_x, min_y, max_x, max_y]

    textured = 0
    for y in range(margin_px, height - margin_px, 8):
        for x in range(margin_px, width - margin_px, 8):
            window = [
                pixels[x + dx, y + dy]
                for dy in range(0, 24, 4)
                for dx in range(0, 24, 4)
            ]
            local_std = statistics.pstdev(sum(c) for c in window)
            if local_std > 35:
                textured += 1
    texture_ratio = textured / max(
        1, ((height - 2 * margin_px) // 8) * ((width - 2 * margin_px) // 8)
    )

    return {
        "page": png_path.stem,
        "size_px": [width, height],
        "mean_rgb": mean,
        "std_dev": round(std, 1),
        "header_zone_ink": round(header_dark, 3),
        "footer_zone_ink": round(footer_dark, 3),
        "content_box": content_box,
        "texture_ratio": round(texture_ratio, 3),
        "blank_page": std < 3,
    }


def analyze_all(pages_dir: pathlib.Path) -> list[dict]:
    findings = []
    for png in sorted(pages_dir.glob("page-*.png")):
        findings.append(analyze_page(png))
    return findings
