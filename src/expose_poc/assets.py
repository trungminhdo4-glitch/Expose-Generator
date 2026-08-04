"""Deterministische Platzhalterbilder (Pillow, fester Seed, keine echten Fotos).

Alle Bilder werden per Zeichenroutine erzeugt; kein Zufall, keine echten
Fotos. Ausgabe nach static/images/.
"""

from __future__ import annotations

import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

STATIC_IMAGES = (
    pathlib.Path(__file__).resolve().parent.parent.parent / "static" / "images"
)

PRIMARY = (31, 78, 95)  # #1F4E5F
SECONDARY = (200, 161, 101)  # #C8A165
CREAM = (244, 241, 234)  # #F4F1EA
TEXT = (43, 43, 43)  # #2B2B2B

_WINDOWS_FONTS = [
    pathlib.Path("C:/Windows/Fonts/arialbd.ttf"),
    pathlib.Path("C:/Windows/Fonts/arial.ttf"),
    pathlib.Path("C:/Windows/Fonts/georgia.ttf"),
]


def _font(
    size: int, bold: bool = False
) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in _WINDOWS_FONTS:
        if candidate.exists():
            try:
                return ImageFont.truetype(str(candidate), size)
            except OSError:
                continue
    return ImageFont.load_default()


def _vertical_gradient(size: tuple[int, int], top: tuple, bottom: tuple) -> Image:
    width, height = size
    img = Image.new("RGB", size, top)
    draw = ImageDraw.Draw(img)
    steps = 60
    for i in range(steps):
        t = i / (steps - 1)
        color = tuple(round(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        y0 = height * i // steps
        y1 = height * (i + 1) // steps
        draw.rectangle([0, y0, width, y1], fill=color)
    return img


def _hero() -> None:
    img = _vertical_gradient((1600, 1200), (46, 108, 128), (233, 224, 205))
    draw = ImageDraw.Draw(img)
    sun_pos = (1250, 260)
    draw.ellipse(
        [sun_pos[0] - 110, sun_pos[1] - 110, sun_pos[0] + 110, sun_pos[1] + 110],
        fill=(238, 205, 140),
    )
    building = [(150, 620), (150, 260), (420, 260), (420, 620)]
    draw.polygon(building, fill=(255, 250, 240), outline=(210, 202, 186), width=4)
    draw.rectangle(
        [420, 380, 690, 620], fill=(246, 238, 222), outline=(210, 202, 186), width=4
    )
    draw.rectangle(
        [690, 320, 940, 620], fill=(255, 250, 240), outline=(210, 202, 186), width=4
    )
    draw.rectangle(
        [940, 430, 1180, 620], fill=(246, 238, 222), outline=(210, 202, 186), width=4
    )
    for win_x in (210, 300, 480, 570, 760, 850, 1000, 1090):
        for win_y in (420, 520):
            draw.rectangle(
                [win_x, win_y, win_x + 55, win_y + 70],
                fill=(158, 195, 205),
                outline=(200, 192, 176),
                width=3,
            )
    draw.rectangle([0, 880, 1600, 1200], fill=(148, 132, 110))
    draw.rectangle([0, 880, 1600, 905], fill=(120, 158, 138))
    draw.text(
        (80, 960), "PLATZHALTER-BILD", font=_font(64, bold=True), fill=(255, 253, 248)
    )
    draw.text(
        (84, 1040),
        "Musterbild: Stadtansicht (synthetisch)",
        font=_font(34),
        fill=(255, 253, 248),
    )
    img.save(STATIC_IMAGES / "hero.png")


def _interior(path: str, wall: tuple, floor: tuple, extra) -> None:
    img = _vertical_gradient((1200, 800), wall, tuple(round(c * 0.86) for c in wall))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 560, 1200, 800], fill=floor)
    draw.rectangle([0, 555, 1200, 570], fill=(200, 192, 176))
    extra(draw)
    draw.text(
        (60, 60), "PLATZHALTER-BILD", font=_font(52, bold=True), fill=(255, 253, 248)
    )
    img.save(STATIC_IMAGES / path)


def _gallery_images() -> None:
    def wohnbereich(draw: ImageDraw.ImageDraw) -> None:
        draw.rectangle(
            [120, 170, 620, 470], fill=(214, 234, 238), outline=(255, 250, 240), width=6
        )
        draw.line([370, 170, 370, 470], fill=(255, 250, 240), width=6)
        draw.line([120, 320, 620, 320], fill=(255, 250, 240), width=6)
        draw.rectangle(
            [160, 610, 620, 760], fill=(168, 122, 90), outline=(140, 100, 74), width=4
        )
        draw.rectangle([180, 640, 300, 700], fill=(205, 178, 140))
        draw.rectangle(
            [760, 300, 1080, 520], fill=(168, 122, 90), outline=(140, 100, 74), width=4
        )
        draw.ellipse([980, 430, 1080, 530], fill=(31, 78, 95))

    def kueche(draw: ImageDraw.ImageDraw) -> None:
        draw.rectangle([0, 500, 1200, 700], fill=(168, 122, 90))
        draw.rectangle([0, 470, 1200, 500], fill=(120, 86, 64))
        draw.rectangle(
            [120, 180, 620, 480], fill=(214, 234, 238), outline=(255, 250, 240), width=6
        )
        draw.line([370, 180, 370, 480], fill=(255, 250, 240), width=6)
        draw.rectangle([200, 520, 560, 660], fill=(96, 96, 96))
        draw.rectangle([220, 560, 300, 660], fill=(74, 74, 74))
        draw.rectangle([700, 520, 1100, 660], fill=(96, 96, 96))
        draw.rectangle([720, 560, 820, 660], fill=(74, 74, 74))
        draw.ellipse([1040, 560, 1080, 600], fill=(74, 74, 74))

    def bad(draw: ImageDraw.ImageDraw) -> None:
        for y in range(140, 560, 90):
            for x in range(0, 1200, 90):
                draw.rectangle(
                    [x, y, x + 88, y + 88],
                    fill=(224, 232, 234),
                    outline=(255, 250, 240),
                    width=4,
                )
        draw.rectangle(
            [180, 560, 760, 780], fill=(232, 240, 242), outline=(190, 198, 200), width=6
        )
        draw.ellipse(
            [840, 360, 1100, 600],
            fill=(232, 240, 242),
            outline=(190, 198, 200),
            width=6,
        )
        draw.rectangle(
            [880, 180, 1000, 340],
            fill=(158, 195, 205),
            outline=(200, 192, 176),
            width=4,
        )

    _interior("gallery_wohnbereich.png", (226, 216, 196), (172, 140, 108), wohnbereich)
    _interior("gallery_kueche.png", (220, 210, 190), (172, 140, 108), kueche)
    _interior("gallery_bad.png", (210, 220, 222), (210, 220, 222), bad)


def _floorplan() -> None:
    img = Image.new("RGB", (1400, 1000), (252, 249, 243))
    draw = ImageDraw.Draw(img)
    wall = (60, 60, 60)
    wall_w = 8
    rooms = [
        ("Wohnzimmer", (60, 60, 760, 520), "5.20 x 4.10 m"),
        ("Schlafzimmer", (800, 60, 1330, 460), "3.80 x 3.20 m"),
        ("Kueche", (60, 570, 560, 920), "3.60 x 2.80 m"),
        ("Bad", (610, 570, 950, 920), "2.60 x 2.40 m"),
        ("Flur", (1000, 520, 1330, 700), "2.40 x 1.60 m"),
        ("Balkon", (1000, 750, 1330, 920), "3.10 x 1.50 m"),
    ]
    for name, box, size in rooms:
        draw.rectangle(box, outline=wall, width=wall_w)
        cx = (box[0] + box[2]) / 2
        cy = (box[1] + box[3]) / 2
        draw.text(
            (cx - 110, cy - 44), name, font=_font(46, bold=True), fill=(60, 60, 60)
        )
        draw.text((cx - 130, cy + 16), size, font=_font(38), fill=(120, 120, 120))
    for door_x, door_y, length, horizontal in [
        (560, 300, 90, True),
        (760, 610, 90, True),
        (950, 620, 90, True),
        (1130, 520, 90, False),
        (1330, 750, 80, True),
    ]:
        draw.line(
            [
                door_x,
                door_y,
                door_x + (length if horizontal else 0),
                door_y + (length if not horizontal else 0),
            ],
            fill=(255, 160, 60),
            width=14,
        )
    draw.text(
        (60, 950),
        "GRUNDRISS-PLATZHALTER (synthetisch, nicht masstabsgetreu)",
        font=_font(34),
        fill=(120, 120, 120),
    )
    img.save(STATIC_IMAGES / "floorplan.png")


def _logo() -> None:
    img = Image.new("RGB", (500, 180), CREAM)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([20, 30, 480, 150], radius=18, fill=PRIMARY)
    draw.rectangle([20, 30, 28, 150], fill=SECONDARY)
    draw.text((60, 46), "MH", font=_font(60, bold=True), fill=(255, 250, 240))
    draw.text(
        (180, 70), "MUSTER & PARTNER", font=_font(38, bold=True), fill=(255, 250, 240)
    )
    draw.text((186, 112), "IMMOBILIEN (fiktiv)", font=_font(24), fill=(200, 161, 101))
    img.save(STATIC_IMAGES / "logo.png")


def main() -> int:
    STATIC_IMAGES.mkdir(parents=True, exist_ok=True)
    _hero()
    _gallery_images()
    _floorplan()
    _logo()
    for p in sorted(STATIC_IMAGES.glob("*.png")):
        print(f"OK  {p.relative_to(STATIC_IMAGES.parent)} ({p.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
