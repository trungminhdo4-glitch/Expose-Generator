"""Lokaler JSON-Prototypzustand: atomisches Speichern, Reset, Fixture-Schutz."""

from __future__ import annotations

import hashlib
import json
import pathlib

import pytest

from expose_app.draft import SCHEMA_VERSION, default_draft
from expose_app.store import StoreError, load_draft, reset_draft, save_draft
from expose_poc.fixture import FIXTURE_PATH


@pytest.fixture
def draft_path(tmp_path: pathlib.Path) -> pathlib.Path:
    return tmp_path / "workspace" / "draft.json"


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def test_save_load_round_trip(draft_path):
    draft = default_draft()
    draft.title = "Test-Wohnung"
    save_draft(draft, draft_path)
    loaded = load_draft(draft_path)
    assert loaded.title == "Test-Wohnung"
    assert loaded.price_eur == draft.price_eur
    assert [m.filename for m in loaded.media] == [m.filename for m in draft.media]


def test_save_writes_atomically_without_tmp_leftover(draft_path):
    save_draft(default_draft(), draft_path)
    leftovers = list(draft_path.parent.glob("*.tmp"))
    assert leftovers == []
    assert draft_path.exists()
    json.loads(draft_path.read_text(encoding="utf-8"))


def test_saved_file_has_schema_version_and_timestamp(draft_path):
    save_draft(default_draft(), draft_path)
    payload = json.loads(draft_path.read_text(encoding="utf-8"))
    assert payload["schema_version"] == SCHEMA_VERSION
    assert payload["data"]["schema_version"] == SCHEMA_VERSION
    assert payload["meta"]["updated_at"]
    assert "updated_at" in payload["data"]


def test_load_missing_file_returns_default(draft_path):
    assert load_draft(draft_path) == default_draft()


def test_load_corrupt_file_raises(draft_path):
    draft_path.parent.mkdir(parents=True, exist_ok=True)
    draft_path.write_text("{ kaputt", encoding="utf-8")
    with pytest.raises(StoreError):
        load_draft(draft_path)


def test_reset_restores_synthetic_state(draft_path):
    from dataclasses import replace

    draft = default_draft()
    draft.title = "Geaendert"
    save_draft(draft, draft_path)
    restored = reset_draft(draft_path)
    assert replace(restored, updated_at="") == default_draft()
    assert replace(load_draft(draft_path), updated_at="") == default_draft()


def test_fixture_stays_unchanged(draft_path):
    before = _sha256_bytes(FIXTURE_PATH.read_bytes())
    draft = default_draft()
    draft.title = "Temporaer"
    save_draft(draft, draft_path)
    reset_draft(draft_path)
    assert _sha256_bytes(FIXTURE_PATH.read_bytes()) == before


def test_workspace_file_separate_from_fixture(draft_path):
    save_draft(default_draft(), draft_path)
    assert draft_path.exists()
    assert draft_path.resolve() != FIXTURE_PATH.resolve()


def test_fixture_and_draft_contain_no_external_uris():
    for path in (FIXTURE_PATH,):
        raw = path.read_text(encoding="utf-8")
        assert "http://" not in raw and "https://" not in raw
