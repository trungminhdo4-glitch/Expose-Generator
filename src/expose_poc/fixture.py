"""Deterministischer synthetischer Immobilien-Datensatz (keine echten Daten).

Alle Kontaktdaten sind erkennbar fiktiv (Domain `.example`, Telefon
mit Nullen), Bildnamen und `generated_at` sind fest verdrahtet, damit die
Erzeugung bit-identisch reproduzierbar ist.
"""

from __future__ import annotations

import json
import pathlib
import sys

from expose_poc.models import (
    Contact,
    EnergyCertificate,
    Property,
    SCHEMA_VERSION,
    _from_dict,
)

GENERATED_AT = "2026-01-01T00:00:00Z"
SEED = 42

FIXTURE_PATH = (
    pathlib.Path(__file__).resolve().parent.parent.parent
    / "fixtures"
    / "property_v1.json"
)


def build_property() -> Property:
    return Property(
        schema_version=SCHEMA_VERSION,
        object_type="Eigentumswohnung",
        district="Berlin-Mustergarten",
        address="Mustergarten 7, 10405 Berlin",
        price_eur=595_000,
        living_area_m2=86.0,
        rooms=3,
        year_built=2019,
        floor=3,
        condition="Sehr gut",
        features=(
            "Aufzug",
            "Einbaukueche",
            "Fussbodenheizung",
            "Balkon mit Suedausrichtung",
            "Kellerabteil",
            "Tiefgaragenstellplatz (optional, 25.000 EUR)",
            "Barrierefreier Zugang",
            "Video-Gegensprechanlage",
        ),
        energy=EnergyCertificate(
            certificate_type="Verbrauchsausweis",
            final_energy_demand_kwh_m2a=62.0,
            energy_class="B",
            energy_carrier="Erdgas, Photovoltaik",
            valid_until="2031-03",
        ),
        contact=Contact(
            agency_name="Muster & Partner Immobilien GmbH",
            agent_name="Max Mustermann",
            street="Musterstrasse 12",
            zip_code="10115",
            city="Berlin",
            phone="+49 30 000 00 00",
            email="kontakt@muster-partner.example",
            licence_note="Fiktive Maklererlaubnis nach § 34c GewO (nur Beispielangabe)",
        ),
        images=(
            "hero.png",
            "gallery_wohnbereich.png",
            "gallery_kueche.png",
            "gallery_bad.png",
            "floorplan.png",
        ),
        floorplan="floorplan.png",
    )


def main() -> int:
    prop = build_property()
    payload = {
        "schema_version": SCHEMA_VERSION,
        "meta": {"generated_at": GENERATED_AT, "seed": SEED},
        "data": prop.to_dict(),
    }
    FIXTURE_PATH.parent.mkdir(parents=True, exist_ok=True)
    FIXTURE_PATH.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    # Round-Trip-Verifikation gegen das Modell (fixture CLI ist Selbsttest)
    loaded = _from_dict(payload["data"])
    assert loaded == prop, "Round-Trip des Fixtures fehlgeschlagen"
    print(
        f"OK  fixture geschrieben: {FIXTURE_PATH} ({FIXTURE_PATH.stat().st_size} bytes)"
    )
    print(f"    sha256={prop_sha256()}")
    return 0


def prop_sha256() -> str:
    import hashlib

    raw = FIXTURE_PATH.read_bytes()
    return hashlib.sha256(raw).hexdigest()


if __name__ == "__main__":
    sys.exit(main())
