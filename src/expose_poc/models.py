"""Versioniertes Datenmodell fuer das synthetische Immobilienobjekt.

Standardbibliothek-Dataclasses mit Validierung. Kein Pydantic noetig:
das Modell ist klein und vollstaendig deterministisch.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass

SCHEMA_VERSION = "property.v1"

_MIN_YEAR = 1900
_MAX_YEAR = 2026
_PHONE_RE = re.compile(r"^\+?[0-9][0-9 /-]{6,}$")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.example$")

VALID_CONDITIONS = ("Sehr gut", "Gut", "Modernisiert", "Neuwertig")


class SchemaError(ValueError):
    """Validierungsfehler des Property-Schemas."""


@dataclass(frozen=True)
class EnergyCertificate:
    certificate_type: str
    final_energy_demand_kwh_m2a: float
    energy_class: str
    energy_carrier: str
    valid_until: str

    def __post_init__(self) -> None:
        _require_nonempty("Energieausweis: Typ", self.certificate_type)
        if not 0 < self.final_energy_demand_kwh_m2a <= 300:
            raise SchemaError(
                "final_energy_demand_kwh_m2a ausserhalb 0..300: "
                f"{self.final_energy_demand_kwh_m2a}"
            )
        _require_nonempty("Energieausweis: Klasse", self.energy_class)
        from expose_poc.render_html import ENERGY_CLASSES

        if self.energy_class not in ENERGY_CLASSES:
            raise SchemaError(
                f"energy_class muss in {ENERGY_CLASSES} sein, ist {self.energy_class!r}"
            )
        _require_nonempty("Energieausweis: Traeger", self.energy_carrier)
        _require_nonempty("Energieausweis: gueltig bis", self.valid_until)
        if not re.match(r"^\d{4}-\d{2}$", self.valid_until):
            raise SchemaError(f"valid_until muss YYYY-MM sein: {self.valid_until!r}")


@dataclass(frozen=True)
class Contact:
    agency_name: str
    agent_name: str
    street: str
    zip_code: str
    city: str
    phone: str
    email: str
    licence_note: str

    def __post_init__(self) -> None:
        _require_nonempty("Kontakt: Agentur", self.agency_name)
        _require_nonempty("Kontakt: Name", self.agent_name)
        _require_nonempty("Kontakt: Strasse", self.street)
        _require_nonempty("Kontakt: PLZ", self.zip_code)
        _require_nonempty("Kontakt: Stadt", self.city)
        if not self.phone.strip() and not self.email.strip():
            raise SchemaError(
                "Mindestens eine Kontaktmoeglichkeit (Telefon oder E-Mail) erforderlich"
            )
        if self.phone.strip() and not _PHONE_RE.match(self.phone):
            raise SchemaError(
                f"Telefon muss syntaktisch plausibel sein (Ziffern, Leerzeichen, /, -): {self.phone!r}"
            )
        if self.email.strip() and not _EMAIL_RE.match(self.email):
            raise SchemaError(
                f"E-Mail muss fiktive .example-Domain haben: {self.email!r}"
            )
        _require_nonempty("Kontakt: Hinweis", self.licence_note)


@dataclass(frozen=True)
class Property:
    schema_version: str
    object_type: str
    district: str
    address: str
    price_eur: int
    living_area_m2: float
    rooms: int
    year_built: int
    floor: int
    condition: str
    features: tuple[str, ...]
    energy: EnergyCertificate
    contact: Contact
    images: tuple[str, ...]
    floorplan: str

    def __post_init__(self) -> None:
        if self.schema_version != SCHEMA_VERSION:
            raise SchemaError(
                f"schema_version muss {SCHEMA_VERSION} sein, ist {self.schema_version!r}"
            )
        _require_nonempty("Objektart", self.object_type)
        _require_nonempty("Bezirk", self.district)
        _require_nonempty("Adresse", self.address)
        if self.price_eur <= 0:
            raise SchemaError(f"price_eur muss > 0 sein: {self.price_eur}")
        if not 0 < self.living_area_m2 <= 1000:
            raise SchemaError(
                f"living_area_m2 ausserhalb 0..1000: {self.living_area_m2}"
            )
        if self.rooms < 1:
            raise SchemaError(f"rooms muss >= 1 sein: {self.rooms}")
        if not _MIN_YEAR <= self.year_built <= _MAX_YEAR:
            raise SchemaError(
                f"year_built ausserhalb {_MIN_YEAR}..{_MAX_YEAR}: {self.year_built}"
            )
        if self.floor < 0:
            raise SchemaError(f"floor muss >= 0 sein: {self.floor}")
        if self.condition not in VALID_CONDITIONS:
            raise SchemaError(
                f"condition muss in {VALID_CONDITIONS} sein: {self.condition!r}"
            )
        if len(self.features) > 20:
            raise SchemaError("features hat unerwartet viele Eintraege")
        if not (3 <= len(self.images) <= 5):
            raise SchemaError("images muss 3..5 Eintraege haben")
        if not all(
            name.endswith((".png", ".jpg"))
            for name in self.images + (self.floorplan,)
        ):
            raise SchemaError("alle Bildnamen muessen .png oder .jpg sein")
        if self.floorplan not in self.images:
            raise SchemaError("floorplan muss in images enthalten sein")

    def price_per_m2(self) -> int:
        return round(self.price_eur / self.living_area_m2)

    def to_dict(self) -> dict:
        return asdict(self)


def _require_nonempty(label: str, value: str) -> None:
    if not value or not value.strip():
        raise SchemaError(f"{label} darf nicht leer sein")


def load_property(path) -> Property:
    """JSON-Datei in ein Property-Modell laden (Validierung inklusive).

    Das Fixture-JSON hat die Form {"schema_version", "meta", "data"}.
    """
    import json
    import pathlib

    payload = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if "data" in payload:
        return _from_dict(payload["data"])
    return _from_dict(payload)


def _from_dict(raw: dict) -> Property:
    if raw.get("schema_version") != SCHEMA_VERSION:
        raise SchemaError(
            f"JSON hat schema_version {raw.get('schema_version')!r}, "
            f"erwartet {SCHEMA_VERSION!r}"
        )
    return Property(
        schema_version=raw["schema_version"],
        object_type=raw["object_type"],
        district=raw["district"],
        address=raw["address"],
        price_eur=raw["price_eur"],
        living_area_m2=raw["living_area_m2"],
        rooms=raw["rooms"],
        year_built=raw["year_built"],
        floor=raw["floor"],
        condition=raw["condition"],
        features=tuple(raw["features"]),
        energy=EnergyCertificate(**raw["energy"]),
        contact=Contact(**raw["contact"]),
        images=tuple(raw["images"]),
        floorplan=raw["floorplan"],
    )
