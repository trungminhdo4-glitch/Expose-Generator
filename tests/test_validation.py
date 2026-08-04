"""Validierungsregeln des Prototyps: blockierende Fehler, Warnungen, Hinweise."""

from __future__ import annotations

from expose_app.draft import ExposeDraft, MediaItem, default_draft
from expose_app.validation import has_blocking_errors, validate


def _errors(draft: ExposeDraft) -> list[str]:
    return [issue.code for issue in validate(draft) if issue.level == "error"]


def _warnings(draft: ExposeDraft) -> list[str]:
    return [issue.code for issue in validate(draft) if issue.level == "warning"]


def _hints(draft: ExposeDraft) -> list[str]:
    return [issue.code for issue in validate(draft) if issue.level == "hint"]


def test_default_draft_has_no_blocking_errors():
    assert _errors(default_draft()) == []


def test_price_must_be_positive():
    draft = default_draft()
    draft.price_eur = 0
    assert "price_positive" in _errors(draft)
    draft.price_eur = -5
    assert "price_positive" in _errors(draft)


def test_area_must_be_positive():
    draft = default_draft()
    draft.living_area_m2 = 0
    assert "area_positive" in _errors(draft)


def test_rooms_must_be_plausible():
    draft = default_draft()
    draft.rooms = 0
    assert "rooms_min" in _errors(draft)


def test_energy_class_must_be_known():
    draft = default_draft()
    draft.energy.energy_class = "Z"
    assert "energy_class_unknown" in _errors(draft)


def test_energy_valid_until_format():
    draft = default_draft()
    draft.energy.valid_until = "2031-13"
    assert "energy_valid_format" in _errors(draft)
    draft.energy.valid_until = "2031-03"
    assert "energy_valid_format" not in _errors(draft)


def test_energy_group_must_be_complete():
    draft = default_draft()
    draft.energy.energy_carrier = ""
    assert "energy_carrier_required" in _errors(draft)


def test_energy_demand_must_be_positive_and_bounded():
    draft = default_draft()
    draft.energy.final_energy_demand_kwh_m2a = 0
    assert "energy_demand_positive" in _errors(draft)
    draft.energy.final_energy_demand_kwh_m2a = 9999
    assert "energy_demand_range" in _errors(draft)


def test_at_least_one_active_image():
    draft = default_draft()
    for item in draft.media:
        item.visible = False
    assert "media_none_active" in _errors(draft)


def test_exactly_one_cover_image():
    draft = default_draft()
    draft.media[1].is_cover = True
    assert "cover_exactly_one" in _errors(draft)
    for item in draft.media:
        item.is_cover = False
    assert "cover_exactly_one" in _errors(draft)


def test_floorplan_required():
    draft = default_draft()
    for item in draft.media:
        item.is_floorplan = False
    assert "floorplan_required" in _errors(draft)


def test_gallery_image_required():
    draft = default_draft()
    draft.media = [
        MediaItem("hero.png", is_cover=True),
        MediaItem("floorplan.png", is_floorplan=True),
    ]
    assert "gallery_empty" in _errors(draft)


def test_contact_name_required():
    draft = default_draft()
    draft.contact.agent_name = ""
    assert "contact_name_required" in _errors(draft)


def test_contact_way_required():
    draft = default_draft()
    draft.contact.phone = ""
    draft.contact.email = ""
    assert "contact_way_required" in _errors(draft)


def test_required_texts_not_empty():
    draft = default_draft()
    draft.title = "  "
    draft.district = ""
    assert "title" in _errors(draft)
    assert "district" in _errors(draft)


def test_features_empty_warning():
    draft = default_draft()
    draft.features = [""]
    assert "features_empty" in _warnings(draft)


def test_model_schema_errors_are_blocking():
    draft = default_draft()
    draft.contact.email = "echt@immowelt.de"  # verbotene echte Domain -> Modellfehler
    assert "model_schema" in _errors(draft)


def test_warning_for_extreme_price_per_m2():
    draft = default_draft()
    draft.price_eur = 5_000_000
    assert "price_per_m2_high" in _warnings(draft)


def test_warning_for_many_rooms():
    draft = default_draft()
    draft.rooms = 25
    assert "rooms_unusual" in _warnings(draft)


def test_warning_for_more_than_five_visible_images():
    draft = default_draft()
    draft.media.append(MediaItem("hero.png"))
    assert "media_truncated" in _warnings(draft)


def test_hint_for_short_description():
    draft = default_draft()
    draft.description = "Kurz."
    assert "description_short" in _hints(draft)


def test_warning_energy_class_inconsistent():
    draft = default_draft()
    draft.energy.energy_class = "A"
    draft.energy.final_energy_demand_kwh_m2a = 250.0
    assert "energy_class_inconsistent" in _warnings(draft)


def test_has_blocking_errors_helper():
    draft = default_draft()
    draft.price_eur = -1
    assert has_blocking_errors(validate(draft))
    assert not has_blocking_errors(validate(default_draft()))
