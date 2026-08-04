"""Gemeinsames, deterministisches HTML-Dokument aus dem Property-Modell.

- Ein einziges Template (templates/expose_v1.html) + eine CSS-Datei.
- Token-Ersetzung per strengem Replace; jede Ersetzung wird gezaehlt,
  unersetzte Token lassen den Build fehlschlagen (Determinismus-Garantie).
- Design-Tokens sind LITERALE Werte im CSS; Quelle der Wahrheit ist die
  Konstante DESIGN_TOKENS, die Konsistenz sichert ein Test.
- RenderExtras traegt Prototyp-Felder (Titel, Vermarktungsart, freie Texte,
  Medienreihenfolge, Branding-Farben). Ohne Extras wird das bisherige
  Verhalten bitgleich reproduziert; Vorschau und PDF nutzen dieselbe
  gerenderte HTML-Quelle.
"""

from __future__ import annotations

import hashlib
import html as html_mod
import pathlib
import re
import sys
from dataclasses import dataclass

from expose_poc.models import Property

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
TEMPLATE_PATH = PROJECT_ROOT / "templates" / "expose_v1.html"
CSS_PATH = PROJECT_ROOT / "static" / "css" / "expose.css"
OUTPUT_HTML = PROJECT_ROOT / "outputs" / "expose_v1.html"

TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")

ENERGY_CLASSES = ("A+", "A", "B", "C", "D", "E", "F", "G", "H")
_FILENAME_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
_HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")

GALLERY_CAPTIONS = {
    "hero.png": "Außenansicht (Platzhalter)",
    "gallery_wohnbereich.png": "Wohnbereich (Platzhalter)",
    "gallery_kueche.png": "Küche (Platzhalter)",
    "gallery_bad.png": "Bad (Platzhalter)",
    "floorplan.png": "Grundriss (Platzhalter)",
}


@dataclass(frozen=True)
class RenderExtras:
    """Prototyp-Erweiterungen fuer die gemeinsame HTML-Renderingfunktion.

    Jedes Feld ist optional; None bedeutet: bisheriger deterministischer
    Standardwert (aus dem Property-Modell abgeleitet bzw. der bisherige
    feste Text). Damit bleibt render_html(prop) unveraendert reproduzierbar.
    """

    title: str | None = None
    marketing_type: str | None = None
    description: str | None = None
    location_description: str | None = None
    plot_area_m2: float | None = None
    cover_image: str | None = None
    gallery_images: tuple[str, ...] | None = None
    floorplan_image: str | None = None
    primary_color: str | None = None
    secondary_color: str | None = None


DESIGN_TOKENS = {
    "PRIMARY_COLOR": "#1F4E5F",
    "SECONDARY_COLOR": "#C8A165",
    "TEXT_COLOR": "#2B2B2B",
    "MUTED_COLOR": "#6B6B6B",
    "BG_COLOR": "#FFFFFF",
    "ACCENT_BG": "#F4F1EA",
    "FONT_DISPLAY": "Georgia",
    "FONT_BODY": "Segoe UI",
    "SPACE_S": "2mm",
    "SPACE_M": "6mm",
    "SPACE_L": "10mm",
    "FONT_H1": "34pt",
    "FONT_H2": "17pt",
    "FONT_BODY_SIZE": "10.5pt",
    "PAGE_MARGIN_TOP": "16mm",
    "PAGE_MARGIN_SIDE": "14mm",
}

# Erwartete Abschnitte im Dokument (Praesenz-Test; exakte Strings des Templates)
EXPECTED_SECTIONS = (
    "Eigentumswohnung",  # Titelseite (Objektart im Cover)
    "Objektübersicht",
    "Beschreibung",
    "Ausstattung",
    "Bildergalerie",
    "Energieinformationen",
    "Grundriss",
    "Kontakt",
    "Rechtlicher Hinweis",
)


def format_price(price_eur: int) -> str:
    return f"{price_eur:,.0f}".replace(",", ".") + " €"


def format_area(area_m2: float) -> str:
    return f"{area_m2:g}".replace(".", ",") + " m²"


def build_description(prop: Property) -> tuple[str, str]:
    """Deterministischer Einleitungstext, nur aus Strukturdaten abgeleitet."""
    top_features = ", ".join(prop.features[:3])
    p1 = (
        f"Die angebotene {prop.object_type} im {prop.district} vereint modernen "
        f"Komfort mit einer ruhigen Wohnlage. Auf {format_area(prop.living_area_m2)} "
        f"Wohnfläche verteilen sich {prop.rooms} Zimmer, die sich um einen "
        f"hellen Wohnbereich gruppieren. Das im Jahr {prop.year_built} errichtete "
        f"Objekt befindet sich in sehr gutem Zustand und liegt im {prop.floor}. "
        f"Obergeschoss eines gepflegten Mehrfamilienhauses mit Aufzug."
    )
    p2 = (
        f"Zur Ausstattung gehören unter anderem {top_features}. Mit einem "
        f"Kaufpreis von {format_price(prop.price_eur)} ergibt sich ein "
        f"flächenbezogener Preis von rund {prop.price_per_m2():,.0f}".replace(",", ".")
        + f" €/m². Die Energieeffizienzklasse {prop.energy.energy_class} "
        f"und ein Endenergiebedarf von {prop.energy.final_energy_demand_kwh_m2a:g} "
        "kWh/(m²·a) unterstreichen die wirtschaftliche Nutzung."
    )
    return p1, p2


def _esc(value: str) -> str:
    return html_mod.escape(value, quote=False)


def _asset_src(filename: str) -> str:
    if not _FILENAME_RE.match(filename):
        raise ValueError(f"Ungueltiger Bildname: {filename!r}")
    return f"../static/images/{filename}"


def _gallery_caption(filename: str) -> str:
    caption = GALLERY_CAPTIONS.get(filename)
    if caption:
        return caption
    stem = filename.rsplit(".", 1)[0].replace("_", " ").strip().title()
    return f"{stem} (Platzhalter)"


def gallery_markup(filenames: tuple[str, ...]) -> str:
    figures = []
    for name in filenames:
        alt = _gallery_caption(name).split(" (Platzhalter)")[0]
        figures.append(
            f'<figure><img src="{_asset_src(name)}" alt="{_esc(alt)}">'
            f"<figcaption>{_esc(_gallery_caption(name))}</figcaption></figure>"
        )
    return "\n".join(figures)


def description_markup(text: str) -> str:
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    if not paragraphs:
        paragraphs = [p.strip() for p in text.splitlines() if p.strip()]
    return "\n".join(f"<p>{_esc(p)}</p>" for p in paragraphs)


def plot_area_fact(plot_area_m2: float | None) -> str:
    if plot_area_m2 is None or plot_area_m2 <= 0:
        return ""
    return (
        '<div class="fact"><span class="fact-label">Grundstücksfläche</span>'
        f'<span class="fact-value">{format_area(plot_area_m2)}</span></div>'
    )


def energy_scale(energy_class: str) -> str:
    spans = []
    for letter in ENERGY_CLASSES:
        active = ' class="active"' if letter == energy_class else ""
        spans.append(f"<span{active}>{letter}</span>")
    return "".join(spans)


def branding_style(primary_color: str, secondary_color: str) -> str:
    for color in (primary_color, secondary_color):
        if not _HEX_COLOR_RE.match(color):
            raise ValueError(f"Ungueltige Farbe (erwartet #RRGGBB): {color!r}")
    return (
        "<style>\n"
        f":root {{ --primary: {primary_color}; --secondary: {secondary_color}; }}\n"
        ".cover-overlay { background: linear-gradient(180deg, "
        "color-mix(in srgb, var(--primary) 5%, transparent) 30%, "
        "color-mix(in srgb, var(--primary) 82%, transparent) 100%); }\n"
        "</style>"
    )


def _tokens(prop: Property, extras: RenderExtras | None = None) -> dict[str, str]:
    extras = extras or RenderExtras()
    description_p1, description_p2 = build_description(prop)
    if extras.description is not None:
        description_body = description_markup(extras.description)
    else:
        description_body = (
            f"<p>{_esc(description_p1)}</p>\n    <p>{_esc(description_p2)}</p>"
        )
    features_html = "".join(f"<li>{_esc(feature)}</li>" for feature in prop.features)
    contact = prop.contact
    energy = prop.energy

    title = extras.title if extras.title is not None else prop.district
    marketing_type = extras.marketing_type or "Kauf"
    location = extras.location_description
    if location is None:
        location = (
            f"{prop.address} — ruhige Wohnlage im {prop.district} (fiktiver Bezirk), "
            "gut angebundene Nahversorgung, nahe gelegene Parks und Schulen "
            "(synthetische Beispielangaben)."
        )
    gallery = extras.gallery_images or (
        "gallery_wohnbereich.png",
        "gallery_kueche.png",
        "gallery_bad.png",
    )
    cover_image = extras.cover_image or "hero.png"
    floorplan_image = extras.floorplan_image or "floorplan.png"
    if extras.primary_color and extras.secondary_color:
        style_block = branding_style(extras.primary_color, extras.secondary_color)
    else:
        style_block = ""

    return {
        "OBJECT_TYPE": prop.object_type,
        "OBJECT_TYPE_LOWER": prop.object_type.lower(),
        "DISTRICT": prop.district,
        "TITLE": _esc(title),
        "MARKETING_TYPE": _esc(marketing_type),
        "ADDRESS": _esc(prop.address),
        "PRICE": format_price(prop.price_eur),
        "AREA": format_area(prop.living_area_m2),
        "ROOMS": f"{prop.rooms} Zimmer",
        "YEAR": str(prop.year_built),
        "FLOOR": f"{prop.floor}. OG",
        "CONDITION": prop.condition,
        "CONDITION_LOWER": _esc(prop.condition.lower()),
        "PLOT_AREA_FACT": plot_area_fact(extras.plot_area_m2),
        "DESCRIPTION_BODY": description_body,
        "LOCATION_DESCRIPTION": _esc(location),
        "FEATURES_LIST": features_html,
        "COVER_IMAGE_SRC": _asset_src(cover_image),
        "GALLERY_ITEMS": gallery_markup(gallery),
        "FLOORPLAN_SRC": _asset_src(floorplan_image),
        "ENERGY_TYPE": energy.certificate_type,
        "ENERGY_DEMAND": f"{energy.final_energy_demand_kwh_m2a:g}",
        "ENERGY_CLASS": energy.energy_class,
        "ENERGY_SCALE": energy_scale(energy.energy_class),
        "ENERGY_CARRIER": energy.energy_carrier,
        "ENERGY_VALID": energy.valid_until,
        "CONTACT_AGENCY": _esc(contact.agency_name),
        "CONTACT_AGENT": _esc(contact.agent_name),
        "CONTACT_STREET": _esc(contact.street),
        "CONTACT_CITY": _esc(f"{contact.zip_code} {contact.city}"),
        "CONTACT_PHONE": _esc(contact.phone),
        "CONTACT_EMAIL": _esc(contact.email),
        "CONTACT_LICENCE": _esc(contact.licence_note),
        "BRANDING_STYLE": style_block,
    }


def render_html(prop: Property, extras: RenderExtras | None = None) -> str:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    tokens = _tokens(prop, extras)
    html = template
    replaced: set[str] = set()
    for name, value in tokens.items():
        token = "{{" + name + "}}"
        count = html.count(token)
        if count == 0:
            raise ValueError(f"Token {token} kommt im Template nicht vor")
        html = html.replace(token, value)
        replaced.add(token)
    leftovers = sorted(set(TOKEN_RE.findall(html)) - replaced)
    if leftovers:
        raise ValueError(f"Unersetzte Token im HTML: {leftovers}")
    return html


def build_html_file(prop: Property) -> tuple[str, str]:
    html = render_html(prop)
    OUTPUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_HTML.write_text(html, encoding="utf-8")
    digest = hashlib.sha256(html.encode("utf-8")).hexdigest()
    print(f"OK  HTML geschrieben: {OUTPUT_HTML} ({len(html)} bytes)")
    print(f"    sha256={digest}")
    return str(OUTPUT_HTML), digest


def css_sha256() -> str:
    return hashlib.sha256(CSS_PATH.read_bytes()).hexdigest()


def main() -> int:
    from expose_poc.fixture import build_property

    build_html_file(build_property())
    return 0


if __name__ == "__main__":
    sys.exit(main())
