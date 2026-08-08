"""Bearbeitbarer Prototypzustand (ExposeDraft) und Mapping auf das Property-Modell.

Das Property-Modell aus expose_poc bleibt Quelle der Wahrheit fuer den
PDF-Export; der Draft traegt zusaetzlich Prototyp-Felder (Titel, freie
Beschreibungstexte, Medienreihenfolge, Branding), die ueber
expose_poc.render_html.RenderExtras in dasselbe HTML einfliessen.
"""

from __future__ import annotations

import copy
from dataclasses import asdict, dataclass, field

from expose_poc.fixture import build_property as build_fixture_property
from expose_poc.models import (
    SCHEMA_VERSION as PROPERTY_SCHEMA_VERSION,
    Contact,
    EnergyCertificate,
    Property,
    VALID_CONDITIONS,
)
from expose_poc.render_html import ENERGY_CLASSES, GALLERY_CAPTIONS

SCHEMA_VERSION = "expose-draft.v1"

MARKETING_TYPES = ("Kauf", "Miete")
OBJECT_TYPES = (
    "Eigentumswohnung",
    "Wohnhaus",
    "Doppelhaushälfte",
    "Reihenhaus",
    "Grundstück",
)
ENERGY_TYPES = ("Verbrauchsausweis", "Bedarfsausweis")

IMAGE_FILES = (
    "hero.png",
    "gallery_wohnbereich.png",
    "gallery_kueche.png",
    "gallery_bad.png",
    "floorplan.png",
)
# Vom Owner freigegebene Beispielfotos (aus dem Referenz-Exposé, Rechte
# beim Owner); Standardbestueckung des Prototyps. Grundriss bleibt der
# synthetische Platzhalter (Fotografien der Original-Grundrisse haben
# Bildschirm-Moire und Fremdbeschriftung).
EXAMPLE_IMAGE_FILES = (
    "beispiel_kueche.jpg",
    "beispiel_wohnbereich.jpg",
    "beispiel_wohnkueche.jpg",
    "beispiel_bad.jpg",
    "beispiel_flur.jpg",
    "beispiel_treppenhaus.jpg",
)
LOGO_FILE = "logo.png"

DEFAULT_LOCATION = (
    "{address} — ruhige Wohnlage im {district} (fiktiver Bezirk), gut angebundene "
    "Nahversorgung, nahe gelegene Parks und Schulen (synthetische Beispielangaben)."
)


@dataclass
class EnergyForm:
    certificate_type: str = "Verbrauchsausweis"
    final_energy_demand_kwh_m2a: float = 62.0
    energy_class: str = "B"
    energy_carrier: str = "Erdgas, Photovoltaik"
    valid_until: str = "2031-03"


@dataclass
class ContactForm:
    agency_name: str = ""
    agent_name: str = ""
    street: str = ""
    zip_code: str = ""
    city: str = ""
    phone: str = ""
    email: str = ""
    licence_note: str = ""


@dataclass
class MediaItem:
    filename: str
    visible: bool = True
    is_cover: bool = False
    is_floorplan: bool = False


LAYOUTS = ("classic", "premium")
DEFAULT_LAYOUT = "premium"


@dataclass
class BrandingForm:
    scheme: str = "marin-gold"
    primary_color: str = "#1F4E5F"
    secondary_color: str = "#C8A165"
    layout: str = DEFAULT_LAYOUT


@dataclass
class ExposeDraft:
    schema_version: str = SCHEMA_VERSION
    updated_at: str = ""
    object_type: str = "Eigentumswohnung"
    marketing_type: str = "Kauf"
    title: str = ""
    street: str = ""
    zip_code: str = ""
    city: str = ""
    district: str = ""
    price_eur: int = 0
    living_area_m2: float = 0.0
    plot_area_m2: float | None = None
    rooms: int = 0
    year_built: int = 0
    floor: int = 0
    condition: str = "Sehr gut"
    commission: str = ""
    description: str = ""
    location_description: str = ""
    features: list[str] = field(default_factory=list)
    energy: EnergyForm = field(default_factory=EnergyForm)
    contact: ContactForm = field(default_factory=ContactForm)
    media: list[MediaItem] = field(default_factory=list)
    branding: BrandingForm = field(default_factory=BrandingForm)
    # Phase 1E — Workflow-State (optional, abwaertskompatibel)
    workflow_step: str = "source"
    sources: list[dict] = field(default_factory=list)
    extraction: dict | None = None
    copy_slots: list[dict] = field(default_factory=list)


def _description_from_fixture() -> str:
    prop = build_fixture_property()
    from expose_poc.render_html import build_description

    p1, p2 = build_description(prop)
    return f"{p1}\n\n{p2}"


def default_draft() -> ExposeDraft:
    """Deterministischer Ausgangszustand, abgeleitet aus dem synthetischen Fixture."""
    prop = build_fixture_property()
    address = prop.address
    street = address.rsplit(",", 1)[0].strip() if "," in address else address
    zip_city = address.rsplit(",", 1)[1].strip() if "," in address else ""
    zip_code = zip_city.split(" ", 1)[0] if zip_city else "10405"
    city = zip_city.split(" ", 1)[1] if zip_city else "Berlin"
    return ExposeDraft(
        object_type=prop.object_type,
        marketing_type="Kauf",
        title=prop.district,
        street=street,
        zip_code=zip_code,
        city=city,
        district=prop.district,
        price_eur=prop.price_eur,
        living_area_m2=prop.living_area_m2,
        plot_area_m2=None,
        rooms=prop.rooms,
        year_built=prop.year_built,
        floor=prop.floor,
        condition=prop.condition,
        commission="Provisionsfrei (fiktives Beispiel)",
        description=_description_from_fixture(),
        location_description=DEFAULT_LOCATION.format(
            address=address, district=prop.district
        ),
        features=list(prop.features),
        energy=EnergyForm(
            certificate_type=prop.energy.certificate_type,
            final_energy_demand_kwh_m2a=prop.energy.final_energy_demand_kwh_m2a,
            energy_class=prop.energy.energy_class,
            energy_carrier=prop.energy.energy_carrier,
            valid_until=prop.energy.valid_until,
        ),
        contact=ContactForm(
            agency_name=prop.contact.agency_name,
            agent_name=prop.contact.agent_name,
            street=prop.contact.street,
            zip_code=prop.contact.zip_code,
            city=prop.contact.city,
            phone=prop.contact.phone,
            email=prop.contact.email,
            licence_note=prop.contact.licence_note,
        ),
        media=[
            MediaItem("beispiel_kueche.jpg", visible=True, is_cover=True),
            MediaItem("beispiel_wohnbereich.jpg", visible=True),
            MediaItem("beispiel_wohnkueche.jpg", visible=True),
            MediaItem("beispiel_bad.jpg", visible=True),
            MediaItem("floorplan.png", visible=True, is_floorplan=True),
        ],
        branding=BrandingForm(),
    )


def draft_address(draft: ExposeDraft) -> str:
    parts = [draft.street.strip()]
    zip_city = f"{draft.zip_code.strip()} {draft.city.strip()}".strip()
    if zip_city:
        parts.append(zip_city)
    return ", ".join(p for p in parts if p)


def gallery_images(draft: ExposeDraft) -> tuple[str, ...]:
    """Sichtbare Galeriebilder in Nutzerreihenfolge (ohne Titelbild/Grundriss)."""
    selected = []
    for item in draft.media:
        if not item.visible or item.is_cover or item.is_floorplan:
            continue
        selected.append(item.filename)
    return tuple(selected)


def cover_image(draft: ExposeDraft) -> str | None:
    for item in draft.media:
        if item.is_cover and item.visible:
            return item.filename
    return None


def floorplan_image(draft: ExposeDraft) -> str | None:
    for item in draft.media:
        if item.is_floorplan and item.visible:
            return item.filename
    return None


def build_property(draft: ExposeDraft) -> Property:
    """Draft in das Property-Modell ueberfuehren (Export-/Vorschau-Vertrag).

    Reihenfolge: Titelbild zuerst, dann Galeriebilder, Grundriss zuletzt;
    maximal 5 Eintraege (Modellgrenze), Grundriss hat Vorrang.
    """
    ordered: list[str] = []
    cover = cover_image(draft)
    if cover:
        ordered.append(cover)
    for name in gallery_images(draft):
        if name not in ordered:
            ordered.append(name)
    floorplan = floorplan_image(draft)
    if floorplan and floorplan not in ordered:
        ordered.append(floorplan)
    ordered = ordered[:5]

    contact = draft.contact
    energy = draft.energy
    return Property(
        schema_version=PROPERTY_SCHEMA_VERSION,
        object_type=draft.object_type.strip(),
        district=draft.district.strip(),
        address=draft_address(draft),
        price_eur=draft.price_eur,
        living_area_m2=draft.living_area_m2,
        rooms=draft.rooms,
        year_built=draft.year_built,
        floor=draft.floor,
        condition=draft.condition,
        features=tuple(f.strip() for f in draft.features if f.strip()),
        energy=EnergyCertificate(
            certificate_type=energy.certificate_type.strip(),
            final_energy_demand_kwh_m2a=energy.final_energy_demand_kwh_m2a,
            energy_class=energy.energy_class.strip(),
            energy_carrier=energy.energy_carrier.strip(),
            valid_until=energy.valid_until.strip(),
        ),
        contact=Contact(
            agency_name=contact.agency_name.strip(),
            agent_name=contact.agent_name.strip(),
            street=contact.street.strip(),
            zip_code=contact.zip_code.strip(),
            city=contact.city.strip(),
            phone=contact.phone.strip(),
            email=contact.email.strip(),
            licence_note=contact.licence_note.strip(),
        ),
        images=tuple(ordered),
        floorplan=floorplan if floorplan in ordered else ordered[-1],
    )


def available_images() -> tuple[str, ...]:
    import pathlib

    images_dir = (
        pathlib.Path(__file__).resolve().parent.parent.parent / "static" / "images"
    )
    names = sorted(
        p.name
        for pattern in ("*.png", "*.jpg")
        for p in images_dir.glob(pattern)
        if p.name != LOGO_FILE
    )
    return tuple(names)


def caption_for(filename: str) -> str:
    return GALLERY_CAPTIONS.get(filename, filename.rsplit(".", 1)[0].title())


def draft_to_dict(draft: ExposeDraft) -> dict:
    return asdict(draft)


def draft_from_dict(raw: dict) -> ExposeDraft:
    """Robustes Laden: fehlende Felder erhalten Defaults (Schema-Vorwaertskompatibilitaet)."""
    if raw.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(
            f"Unbekannte Draft-Schema-Version {raw.get('schema_version')!r}, "
            f"erwartet {SCHEMA_VERSION!r}"
        )
    base = default_draft()
    draft = copy.deepcopy(base)

    def _merge(obj, values: dict) -> None:
        nested = {"energy", "contact", "branding", "media"}
        for key, value in values.items():
            if key in nested or not hasattr(obj, key) or value is None:
                continue
            setattr(obj, key, value)
        # Phase 1E: optional workflow fields
        for key in ("workflow_step", "sources", "extraction", "copy_slots"):
            if key in values and values[key] is not None:
                setattr(obj, key, values[key])

    _merge(draft, raw)
    if isinstance(raw.get("energy"), dict):
        _merge(draft.energy, raw["energy"])
    if isinstance(raw.get("contact"), dict):
        _merge(draft.contact, raw["contact"])
    if isinstance(raw.get("branding"), dict):
        _merge(draft.branding, raw["branding"])
    if isinstance(raw.get("media"), list):
        media = []
        for entry in raw["media"]:
            if not isinstance(entry, dict) or "filename" not in entry:
                continue
            media.append(MediaItem(filename=entry["filename"]))
            _merge(media[-1], entry)
        if media:
            draft.media = media
    return draft


def render_extras_for(draft: ExposeDraft):
    """RenderExtras aus dem Draft ableiten (eine Quelle fuer Vorschau und PDF)."""
    from expose_poc.render_html import RenderExtras

    return RenderExtras(
        title=draft.title.strip(),
        marketing_type=draft.marketing_type.strip(),
        description=draft.description,
        location_description=draft.location_description,
        plot_area_m2=draft.plot_area_m2
        if draft.plot_area_m2 and draft.plot_area_m2 > 0
        else None,
        cover_image=cover_image(draft),
        gallery_images=gallery_images(draft),
        floorplan_image=floorplan_image(draft),
        primary_color=draft.branding.primary_color,
        secondary_color=draft.branding.secondary_color,
        commission=draft.commission.strip() or None,
    )


def layout_for(draft: ExposeDraft) -> str:
    """Aktives Layout des Drafts; unbekannte Werte fallen auf den Default."""
    layout = getattr(draft.branding, "layout", DEFAULT_LAYOUT)
    return layout if layout in LAYOUTS else DEFAULT_LAYOUT
