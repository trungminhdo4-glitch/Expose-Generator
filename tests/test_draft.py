"""Formular-zu-Datenmodell-Mapping und Medienlogik des Prototyps."""

from __future__ import annotations

import json

import pytest

from expose_app.draft import (
    ExposeDraft,
    MediaItem,
    build_property,
    default_draft,
    draft_address,
    draft_from_dict,
    draft_to_dict,
    gallery_images,
)
from expose_poc.fixture import build_property as build_fixture_property
from expose_poc.models import Property, SchemaError


def test_default_draft_maps_to_fixture_property():
    """Datenfelder identisch zum Fixture; Medien sind seit Phase 1F die
    Owner-freigegebenen Beispielfotos (Grundriss bleibt Platzhalter)."""
    prop = build_property(default_draft())
    fixture = build_fixture_property()
    assert prop.images == (
        "beispiel_kueche.jpg",
        "beispiel_wohnbereich.jpg",
        "beispiel_wohnkueche.jpg",
        "beispiel_bad.jpg",
        "floorplan.png",
    )
    assert prop.floorplan == "floorplan.png"
    import dataclasses

    for field in dataclasses.fields(Property):
        if field.name in ("images", "floorplan"):
            continue
        assert getattr(prop, field.name) == getattr(fixture, field.name), field.name


def test_form_mapping_reflects_changes():
    draft = default_draft()
    draft.price_eur = 420_000
    draft.living_area_m2 = 72.5
    draft.rooms = 2
    draft.street = "Sonnenallee 9"
    draft.zip_code = "12047"
    draft.city = "Berlin"
    prop = build_property(draft)
    assert prop.price_eur == 420_000
    assert prop.living_area_m2 == 72.5
    assert prop.rooms == 2
    assert prop.address == "Sonnenallee 9, 12047 Berlin"


def test_address_composition_without_street():
    draft = default_draft()
    draft.street = ""
    assert draft_address(draft) == "10405 Berlin"


def test_gallery_order_follows_media_order():
    draft = default_draft()
    draft.media = [
        MediaItem("gallery_kueche.png", is_cover=True),
        MediaItem("gallery_bad.png"),
        MediaItem("hero.png"),
        MediaItem("floorplan.png", is_floorplan=True),
        MediaItem("gallery_wohnbereich.png"),
    ]
    assert gallery_images(draft) == (
        "gallery_bad.png",
        "hero.png",
        "gallery_wohnbereich.png",
    )


def test_build_property_puts_cover_and_floorplan_in_place():
    draft = default_draft()
    draft.media = [
        MediaItem("gallery_kueche.png", is_cover=True),
        MediaItem("gallery_bad.png"),
        MediaItem("gallery_wohnbereich.png"),
        MediaItem("floorplan.png", is_floorplan=True),
    ]
    prop = build_property(draft)
    assert prop.images[0] == "gallery_kueche.png"
    assert prop.images[-1] == "floorplan.png"
    assert prop.floorplan == "floorplan.png"


def test_hidden_images_excluded_from_gallery():
    draft = default_draft()
    draft.media[2].visible = False  # Wohnkueche ausblenden
    assert "beispiel_wohnkueche.jpg" not in gallery_images(draft)


def test_build_property_caps_at_five_images():
    draft = default_draft()
    draft.media.append(MediaItem("hero.png"))
    prop = build_property(draft)
    assert len(prop.images) <= 5


def test_exactly_one_cover_by_default():
    draft = default_draft()
    covers = [item for item in draft.media if item.is_cover]
    assert len(covers) == 1
    assert covers[0].filename == "beispiel_kueche.jpg"


def test_round_trip_to_dict_from_dict():
    draft = default_draft()
    draft.title = "Rundgang-Test"
    restored = draft_from_dict(json.loads(json.dumps(draft_to_dict(draft))))
    assert restored.title == "Rundgang-Test"
    assert restored.energy.energy_class == draft.energy.energy_class
    assert restored.branding.scheme == draft.branding.scheme
    assert [m.filename for m in restored.media] == [m.filename for m in draft.media]


def test_from_dict_tolerates_missing_optional_fields():
    raw = {"schema_version": "expose-draft.v1", "object_type": "Eigentumswohnung"}
    draft = draft_from_dict(raw)
    assert draft.price_eur == default_draft().price_eur
    assert draft.energy.energy_carrier  # Defaults erhalten


def test_from_dict_rejects_unknown_schema():
    with pytest.raises(ValueError):
        draft_from_dict({"schema_version": "property.v9"})


def test_model_schema_error_surfaces():
    draft = default_draft()
    draft.price_eur = 0
    with pytest.raises(SchemaError):
        build_property(draft)


def test_mapping_produces_valid_property_for_all_orders():
    import itertools

    draft = default_draft()
    for order in itertools.permutations(draft.media):
        draft.media = list(order)
        prop = build_property(draft)
        assert isinstance(prop, Property)
