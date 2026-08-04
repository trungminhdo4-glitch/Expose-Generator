"""Validierung des synthetischen Datensatzes und des JSON-Fixtures."""

from __future__ import annotations

import json
import pathlib

from expose_poc.fixture import FIXTURE_PATH, build_property
from expose_poc.models import Property, SCHEMA_VERSION, load_property


def test_build_property_valid():
    prop = build_property()
    assert isinstance(prop, Property)


def test_fixture_round_trip(prop):
    payload = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    assert payload["schema_version"] == SCHEMA_VERSION
    loaded = load_property(FIXTURE_PATH)
    assert loaded == prop


def test_fixture_deterministic():
    first = build_property().to_dict()
    second = build_property().to_dict()
    assert first == second


def test_all_contacts_fictional(prop):
    assert prop.contact.email.endswith(".example")
    assert prop.contact.phone == "+49 30 000 00 00"
    assert "fiktiv" in prop.contact.licence_note.lower()


def test_images_expected(prop):
    assert 3 <= len(prop.images) <= 5
    assert prop.floorplan in prop.images


def test_fixture_json_exists():
    assert FIXTURE_PATH.exists()
    assert FIXTURE_PATH.stat().st_size > 500


def test_fixture_meta_deterministic():
    payload = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    assert payload["meta"]["generated_at"] == "2026-01-01T00:00:00Z"
    assert payload["meta"]["seed"] == 42


def test_fixture_validation_rejects_bad_price():
    from dataclasses import replace

    from expose_poc.models import SchemaError

    try:
        replace(build_property(), price_eur=0)
        raise AssertionError("SchemaError erwartet")
    except SchemaError:
        pass
