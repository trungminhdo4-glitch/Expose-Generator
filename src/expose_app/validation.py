"""Verstaendliche Validierung des Prototypzustands.

Drei Stufen:
- error: blockiert den PDF-Export,
- warning: auffaellige Werte, Export moeglich,
- hint: optionale Verbesserungshinweise.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from expose_poc.models import SchemaError, VALID_CONDITIONS
from expose_poc.render_html import ENERGY_CLASSES

from expose_app.draft import ExposeDraft, build_property, cover_image, floorplan_image

_YYYY_MM_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")

MAX_YEAR = 2026
MIN_YEAR = 1900
MAX_ENERGY_DEMAND = 300.0

# Tonalitaets-Linter (Master-Instructions §3): sachlich-edel statt
# Superlativprosa. Treffer sind Warnungen, keine Blocker — der Makler
# entscheidet. Abgleich case-insensitiv auf Titel, Beschreibung, Lage.
FORBIDDEN_PHRASES = (
    "einzigartiges wohngefühl",
    "wohnen wie im traum",
    "juwel",
    "highlight der extraklasse",
    "traumhaft",
    "exklusivst",
    "absolute rarität",
    "einmalige gelegenheit",
)

# Kapazitaet der festen Beschreibungsseite im Premium-Layout (Zeichen).
# Ab OBJEKT_FIGURE_MAX_DESCRIPTION (1500) entfaellt dort das Bild;
# reine Textseite fasst ca. 3200 Zeichen. Der Export prueft hart.
PREMIUM_DESCRIPTION_WARN = 2800
PREMIUM_DESCRIPTION_HINT = 1500


@dataclass(frozen=True)
class Issue:
    level: str  # "error" | "warning" | "hint"
    field: str
    message: str
    code: str


def _error(field: str, code: str, message: str) -> Issue:
    return Issue("error", field, message, code)


def _warning(field: str, code: str, message: str) -> Issue:
    return Issue("warning", field, message, code)


def _hint(field: str, code: str, message: str) -> Issue:
    return Issue("hint", field, message, code)


def _texts(draft: ExposeDraft) -> list[Issue]:
    issues: list[Issue] = []
    checks = (
        ("object_type", "object_type", "Objektart"),
        ("title", "title", "Titel"),
        ("district", "district", "Bezirk"),
        ("description", "description", "Beschreibung"),
        ("location_description", "location_description", "Lagebeschreibung"),
    )
    for field, code, label in checks:
        value = getattr(draft, field)
        if not value or not value.strip():
            issues.append(_error(field, code, f"{label} darf nicht leer sein."))
    if not (draft.street.strip() or draft.zip_code.strip() or draft.city.strip()):
        issues.append(
            _error("address", "address_empty", "Adresse (Straße, PLZ oder Ort) fehlt.")
        )
    elif not draft.street.strip():
        issues.append(
            _warning(
                "street",
                "street_missing",
                "Straße fehlt — nur PLZ und Ort werden im Exposé gezeigt.",
            )
        )
    if len(draft.title.strip()) > 60:
        issues.append(
            _warning(
                "title",
                "title_long",
                "Titel ist länger als 60 Zeichen — wirkt im Cover gedrängt.",
            )
        )
    if len(draft.description.strip()) < 200:
        issues.append(
            _hint(
                "description",
                "description_short",
                "Beschreibung kurz — ein, zwei weitere Sätze verbessern das Exposé.",
            )
        )
    return issues


def _numbers(draft: ExposeDraft) -> list[Issue]:
    issues: list[Issue] = []
    if draft.price_eur <= 0:
        issues.append(
            _error("price_eur", "price_positive", "Kaufpreis muss positiv sein.")
        )
    if draft.living_area_m2 <= 0:
        issues.append(
            _error("living_area_m2", "area_positive", "Wohnfläche muss positiv sein.")
        )
    if draft.rooms < 1:
        issues.append(
            _error("rooms", "rooms_min", "Zimmerzahl muss mindestens 1 betragen.")
        )
    elif draft.rooms > 10:
        issues.append(
            _warning(
                "rooms",
                "rooms_unusual",
                "Zimmerzahl über 10 ist ungewöhnlich — bitte prüfen.",
            )
        )
    if draft.year_built < MIN_YEAR or draft.year_built > MAX_YEAR:
        issues.append(
            _error(
                "year_built",
                "year_range",
                f"Baujahr muss zwischen {MIN_YEAR} und {MAX_YEAR} liegen.",
            )
        )
    elif draft.year_built < 1950:
        issues.append(
            _warning(
                "year_built",
                "year_old",
                "Baujahr vor 1950 — Zustandsangaben prüfen (z. B. Sanierungen).",
            )
        )
    if draft.floor < 0:
        issues.append(_error("floor", "floor_min", "Etage darf nicht negativ sein."))
    if draft.condition not in VALID_CONDITIONS:
        issues.append(
            _error(
                "condition",
                "condition_unknown",
                f"Zustand muss einem bekannten Wert entsprechen: {', '.join(VALID_CONDITIONS)}.",
            )
        )
    if draft.living_area_m2 > 0 and draft.price_eur > 0:
        per_m2 = draft.price_eur / draft.living_area_m2
        if per_m2 > 15_000:
            issues.append(
                _warning(
                    "price_eur",
                    "price_per_m2_high",
                    f"Preis je m² liegt bei {per_m2:,.0f} € — ungewöhnlich hoch, bitte prüfen.",
                )
            )
        if (
            draft.plot_area_m2
            and draft.plot_area_m2 > 0
            and draft.plot_area_m2 < draft.living_area_m2
        ):
            issues.append(
                _warning(
                    "plot_area_m2",
                    "plot_smaller_area",
                    "Grundstücksfläche ist kleiner als die Wohnfläche — bitte prüfen.",
                )
            )
    if draft.living_area_m2 > 500:
        issues.append(
            _warning(
                "living_area_m2",
                "area_large",
                "Wohnfläche über 500 m² ist ungewöhnlich.",
            )
        )
    return issues


def _features(draft: ExposeDraft) -> list[Issue]:
    issues: list[Issue] = []
    raw = list(draft.features)
    cleaned = [f.strip() for f in raw if f.strip()]
    if not cleaned:
        issues.append(
            _warning(
                "features",
                "features_empty",
                "Keine Ausstattungspunkte angegeben — das Exposé wirkt unvollständig.",
            )
        )
    whitespace_only = [f for f in raw if f and not f.strip()]
    if whitespace_only:
        issues.append(
            _hint(
                "features",
                "features_whitespace",
                f"{len(whitespace_only)} leere Ausstattungseinträge wurden ignoriert.",
            )
        )
    seen: set[str] = set()
    dupes: list[str] = []
    seen_lower: set[str] = set()
    for f in cleaned:
        key = f.lower()
        if key in seen_lower:
            dupes.append(f)
        else:
            seen_lower.add(key)
        seen.add(f)
    if dupes:
        issues.append(
            _warning(
                "features",
                "features_duplicates",
                f"Doppelte Ausstattungspunkte: {', '.join(dupes[:3])}"
                f"{' u.a.' if len(dupes) > 3 else ''}.",
            )
        )
    return issues


def _energy(draft: ExposeDraft) -> list[Issue]:
    issues: list[Issue] = []
    energy = draft.energy
    demand = energy.final_energy_demand_kwh_m2a
    if energy.certificate_type not in ("Verbrauchsausweis", "Bedarfsausweis"):
        issues.append(
            _error(
                "energy.certificate_type",
                "energy_type_unknown",
                "Energieausweistyp muss Verbrauchs- oder Bedarfsausweis sein.",
            )
        )
    if not energy.energy_carrier.strip():
        issues.append(
            _error(
                "energy.energy_carrier",
                "energy_carrier_required",
                "Energieträger fehlt.",
            )
        )
    if not energy.valid_until.strip():
        issues.append(
            _error(
                "energy.valid_until",
                "energy_valid_required",
                "Gültigkeitsdatum des Energieausweises fehlt.",
            )
        )
    elif not _YYYY_MM_RE.match(energy.valid_until.strip()):
        issues.append(
            _error(
                "energy.valid_until",
                "energy_valid_format",
                "Gültigkeitsdatum muss als JJJJ-MM angegeben sein (z. B. 2031-03).",
            )
        )
    if not demand or demand <= 0:
        issues.append(
            _error(
                "energy.final_energy_demand_kwh_m2a",
                "energy_demand_positive",
                "Energieverbrauch/-bedarf muss positiv sein.",
            )
        )
    elif demand > MAX_ENERGY_DEMAND:
        issues.append(
            _error(
                "energy.final_energy_demand_kwh_m2a",
                "energy_demand_range",
                f"Energieverbrauch/-bedarf über {MAX_ENERGY_DEMAND:g} kWh/(m²·a) wirkt fehlerhaft.",
            )
        )
    if energy.energy_class not in ENERGY_CLASSES:
        issues.append(
            _error(
                "energy.energy_class",
                "energy_class_unknown",
                f"Energieeffizienzklasse muss einem bekannten Wert entsprechen: {', '.join(ENERGY_CLASSES)}.",
            )
        )
    if (
        demand
        and 0 < demand <= MAX_ENERGY_DEMAND
        and energy.energy_class in ENERGY_CLASSES
    ):
        index = ENERGY_CLASSES.index(energy.energy_class)
        expected_index = min(len(ENERGY_CLASSES) - 1, max(0, int((demand - 30) / 50)))
        if abs(index - expected_index) >= 3:
            issues.append(
                _warning(
                    "energy.energy_class",
                    "energy_class_inconsistent",
                    f"Klasse {energy.energy_class} passt schlecht zum angegebenen Bedarf ({demand:g} kWh/(m²·a)) — bitte prüfen.",
                )
            )
    return issues


def _contact(draft: ExposeDraft) -> list[Issue]:
    issues: list[Issue] = []
    contact = draft.contact
    if not contact.agent_name.strip():
        issues.append(
            _error(
                "contact.agent_name",
                "contact_name_required",
                "Kontaktname (Ansprechpartner) fehlt.",
            )
        )
    if not contact.agency_name.strip():
        issues.append(
            _warning(
                "contact.agency_name",
                "contact_agency_missing",
                "Agenturname fehlt — das Exposé wird ohne Agenturkopf gerendert.",
            )
        )
    if not contact.phone.strip() and not contact.email.strip():
        issues.append(
            _error(
                "contact.phone",
                "contact_way_required",
                "Mindestens eine Kontaktmöglichkeit (Telefon oder E-Mail) erforderlich.",
            )
        )
    return issues


def _media(draft: ExposeDraft) -> list[Issue]:
    issues: list[Issue] = []
    visible = [item for item in draft.media if item.visible]
    covers = [item for item in visible if item.is_cover]
    floorplans = [item for item in visible if item.is_floorplan]
    if not visible:
        issues.append(
            _error("media", "media_none_active", "Mindestens ein Bild muss aktiv sein.")
        )
    if len(covers) == 0:
        issues.append(
            _error(
                "media", "cover_exactly_one", "Genau ein Titelbild muss gewählt sein."
            )
        )
    elif len(covers) > 1:
        issues.append(
            _error(
                "media", "cover_exactly_one", "Es darf nur ein Titelbild gewählt sein."
            )
        )
    if len(floorplans) == 0:
        issues.append(
            _error(
                "media",
                "floorplan_required",
                "Ein Bild muss als Grundriss gekennzeichnet sein.",
            )
        )
    gallery = [item for item in visible if not item.is_cover and not item.is_floorplan]
    if visible and not gallery:
        issues.append(
            _error(
                "media",
                "gallery_empty",
                "Mindestens ein aktives Galeriebild (ohne Titelbild/Grundriss) erforderlich.",
            )
        )
    if len(visible) > 5:
        issues.append(
            _warning(
                "media",
                "media_truncated",
                f"{len(visible)} aktive Bilder — beim Export werden maximal 5 verwendet (Titelbild und Grundriss zuerst).",
            )
        )
    if len(gallery) < 2:
        issues.append(
            _hint(
                "media",
                "gallery_sparse",
                "Mit 2 oder mehr Galeriebildern wirkt das Exposé vollwertiger.",
            )
        )
    return issues


def _tonality(draft: ExposeDraft) -> list[Issue]:
    """Floskel-Check nach Master-Instructions §3 (Warnung, kein Blocker)."""
    issues: list[Issue] = []
    fields = (
        ("title", draft.title),
        ("description", draft.description),
        ("location_description", draft.location_description),
    )
    for field, text in fields:
        lowered = text.lower()
        hits = [phrase for phrase in FORBIDDEN_PHRASES if phrase in lowered]
        if hits:
            issues.append(
                _warning(
                    field,
                    "tonality_phrase",
                    f"Werbefloskel im Text („{hits[0]}“) — sachlich-konkrete "
                    "Formulierung wirkt hochwertiger.",
                )
            )
    return issues


def _commission(draft: ExposeDraft) -> list[Issue]:
    issues: list[Issue] = []
    commission = draft.commission.strip()
    if not commission:
        issues.append(
            _warning(
                "commission",
                "commission_missing",
                "Provisionsangabe fehlt — im Exposé erscheint der Standardtext. "
                "Bei Käuferprovision MwSt.-Hinweis nicht vergessen.",
            )
        )
    elif "%" in commission and "mwst" not in commission.lower():
        issues.append(
            _warning(
                "commission",
                "commission_vat_hint",
                "Provision in Prozent ohne MwSt.-Hinweis — „inkl. MwSt.“ ergänzen.",
            )
        )
    return issues


def _premium_capacity(draft: ExposeDraft) -> list[Issue]:
    """Laengenbudget der festen Premium-Seiten (verhindert Export-Abbruch)."""
    from expose_app.draft import layout_for

    if layout_for(draft) != "premium":
        return []
    issues: list[Issue] = []
    length = len(draft.description.strip())
    if length > PREMIUM_DESCRIPTION_WARN:
        issues.append(
            _warning(
                "description",
                "description_overflow_risk",
                f"Beschreibung sehr lang ({length} Zeichen) — die Objektseite "
                "im Premium-Layout kann überlaufen; der Export prüft das hart.",
            )
        )
    elif length > PREMIUM_DESCRIPTION_HINT:
        issues.append(
            _hint(
                "description",
                "description_long",
                f"Beschreibung lang ({length} Zeichen) — ab ca. 1.500 Zeichen "
                "entfällt das Bild auf der Objektseite zugunsten des Textes.",
            )
        )
    return issues


def validate(draft: ExposeDraft) -> list[Issue]:
    """Alle Regeln auswerten; Fehler blockieren den Export."""
    issues: list[Issue] = []
    for check in (
        _texts,
        _numbers,
        _features,
        _energy,
        _contact,
        _media,
        _tonality,
        _commission,
        _premium_capacity,
    ):
        issues.extend(check(draft))

    if not any(issue.level == "error" for issue in issues):
        try:
            build_property(draft)
        except SchemaError as exc:
            issues.append(
                _error("model", "model_schema", f"Daten nicht exportfähig: {exc}")
            )
    return issues


def has_blocking_errors(issues: list[Issue]) -> bool:
    return any(issue.level == "error" for issue in issues)
