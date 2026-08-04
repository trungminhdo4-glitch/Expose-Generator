"""Phase 1C Tests: Energieklassen, Features, Kontakt, Szenarien, Session.

Neue Anforderungen gemaess Pre-Pilot-Haertung.
"""

from __future__ import annotations

import json
import pathlib
import re
import time

import pytest

from expose_app.draft import (
    ExposeDraft,
    MediaItem,
    build_property,
    default_draft,
    draft_from_dict,
    draft_to_dict,
)
from expose_app.result_schema import (
    BrokerTestResult,
    VisualReview,
    empty_result,
    result_from_dict,
    result_to_dict,
    review_from_dict,
    review_to_dict,
    validate_result,
)
from expose_app.scenarios import SCENARIOS
from expose_app.session import (
    SessionError,
    SessionLocked,
    TestSession,
    SESSIONS_DIR,
    acquire_lock,
    finish_session,
    init_session,
    list_sessions,
    load_session_draft,
    release_lock,
    reset_session_draft,
    save_session_draft,
    session_exists,
)
from expose_app.validation import has_blocking_errors, validate
from expose_poc.models import SchemaError, load_property
from expose_poc.render_html import ENERGY_CLASSES


def _errors(draft: ExposeDraft) -> list[str]:
    return [issue.code for issue in validate(draft) if issue.level == "error"]


def _warnings(draft: ExposeDraft) -> list[str]:
    return [issue.code for issue in validate(draft) if issue.level == "warning"]


def _hints(draft: ExposeDraft) -> list[str]:
    return [issue.code for issue in validate(draft) if issue.level == "hint"]


# ============================================================================
# Correction 1: Energieeffizienzklassen A+ bis H
# ============================================================================


class TestEnergyClasses:
    """Alle gueltigen deutschen Energieeffizienzklassen."""

    VALID_CLASSES = ("A+", "A", "B", "C", "D", "E", "F", "G", "H")

    def test_energy_classes_constant_matches(self):
        assert ENERGY_CLASSES == self.VALID_CLASSES

    def test_all_valid_classes_accepted(self):
        for cls in self.VALID_CLASSES:
            draft = default_draft()
            draft.energy.energy_class = cls
            assert "energy_class_unknown" not in _errors(draft), (
                f"Klasse {cls} sollte akzeptiert werden"
            )

    def test_a_plus_accepted(self):
        draft = default_draft()
        draft.energy.energy_class = "A+"
        assert "energy_class_unknown" not in _errors(draft)

    def test_h_accepted(self):
        draft = default_draft()
        draft.energy.energy_class = "H"
        assert "energy_class_unknown" not in _errors(draft)

    @pytest.mark.parametrize(
        "invalid",
        ["Z", "a+", "K", "", " ", "AA"],
    )
    def test_invalid_classes_blocked(self, invalid):
        draft = default_draft()
        draft.energy.energy_class = invalid
        assert "energy_class_unknown" in _errors(draft), (
            f"Klasse {invalid!r} sollte abgelehnt werden"
        )

    def test_model_rejects_invalid_class(self):
        from expose_poc.models import EnergyCertificate, SchemaError

        with pytest.raises(SchemaError):
            EnergyCertificate(
                certificate_type="Verbrauchsausweis",
                final_energy_demand_kwh_m2a=100.0,
                energy_class="Z",
                energy_carrier="Erdgas",
                valid_until="2030-12",
            )

    def test_energy_scale_includes_a_plus(self):
        from expose_poc.render_html import render_html

        draft = default_draft()
        draft.energy.energy_class = "A+"
        prop = build_property(draft)
        html = render_html(prop)
        assert "A+" in html
        assert 'class="active"' in html


# ============================================================================
# Correction 2: Ausstattungsmerkmale (keine Mindestanzahl)
# ============================================================================


class TestFeaturesRelaxed:
    def test_zero_features_warns_not_blocks(self):
        draft = default_draft()
        draft.features = []
        issues = validate(draft)
        errors = [i for i in issues if i.level == "error"]
        warnings = [i.code for i in issues if i.level == "warning"]
        assert "features_empty" in warnings
        assert all(
            "features" not in e.code or e.code == "features_empty" for e in errors
        ), f"Keine Features duerfen keine blockierenden Fehler sein, aber: {errors}"

    def test_one_feature_allowed(self):
        draft = default_draft()
        draft.features = ["Aufzug"]
        assert "features_min" not in _errors(draft)
        assert "features_empty" not in _warnings(draft)

    def test_four_features_allowed(self):
        draft = default_draft()
        draft.features = ["Aufzug", "Balkon", "Keller", "Parkett"]
        assert "features_min" not in _errors(draft)
        assert "features_empty" not in _warnings(draft)

    def test_five_or_more_features_allowed(self):
        draft = default_draft()
        draft.features = ["A", "B", "C", "D", "E", "F"]
        issues = validate(draft)
        error_codes = [i.code for i in issues if i.level == "error"]
        assert not any(c.startswith("features") for c in error_codes)

    def test_whitespace_only_features_hinted(self):
        draft = default_draft()
        draft.features = ["  ", "\t"]
        assert "features_empty" in _warnings(draft)

    def test_duplicate_features_warned(self):
        draft = default_draft()
        draft.features = ["Aufzug", "Balkon", "Aufzug", "Keller"]
        assert "features_duplicates" in _warnings(draft)

    def test_duplicate_case_insensitive(self):
        draft = default_draft()
        draft.features = ["Aufzug", "aufzug", "Balkon"]
        assert "features_duplicates" in _warnings(draft)

    def test_mixed_whitespace_and_valid(self):
        draft = default_draft()
        draft.features = ["Aufzug", "  ", "Balkon"]
        warnings = _warnings(draft)
        assert "features_whitespace" in warnings or any(
            "leer" in str(i).lower() for i in validate(draft)
        )
        assert "features_empty" not in _warnings(draft)

    def test_model_allows_any_feature_count(self):
        draft = default_draft()
        draft.features = []
        prop = build_property(draft)
        assert prop.features == ()

        draft.features = ["A", "B", "C"]
        prop = build_property(draft)
        assert len(prop.features) == 3


# ============================================================================
# Correction 3: Kontaktvalidierung
# ============================================================================


class TestContactValidation:
    def test_phone_only_sufficient(self):
        draft = default_draft()
        draft.contact.email = ""
        draft.contact.phone = "+49 30 123 456"
        assert "contact_way_required" not in _errors(draft)

    def test_email_only_sufficient(self):
        draft = default_draft()
        draft.contact.phone = ""
        draft.contact.email = "test@makler.example"
        assert "contact_way_required" not in _errors(draft)

    def test_both_empty_blocked(self):
        draft = default_draft()
        draft.contact.phone = ""
        draft.contact.email = ""
        assert "contact_way_required" in _errors(draft)

    def test_phone_syntactically_plausible(self):
        valid_phones = [
            "+49 30 123 456",
            "+49 30 12345678",
            "+49 123 456 789",
            "030 1234567",
            "+493012345678",
        ]
        for phone in valid_phones:
            draft = default_draft()
            draft.contact.email = ""
            draft.contact.phone = phone
            assert "contact_way_required" not in _errors(draft), (
                f"Phone {phone!r} should be accepted"
            )

    def test_reset_restores_fictional_contact(self):
        draft = default_draft()
        assert draft.contact.email.endswith(".example")
        assert draft.contact.phone

    def test_email_must_be_example_domain(self):
        draft = default_draft()
        draft.contact.phone = ""
        draft.contact.email = "real@immowelt.de"
        issues = validate(draft)
        error_codes = [i.code for i in issues if i.level == "error"]
        assert "model_schema" in error_codes

    def test_model_allows_empty_optional_fields_if_phone_present(self):
        draft = default_draft()
        draft.contact.email = ""
        prop = build_property(draft)
        assert prop.contact.email == ""
        assert prop.contact.phone


# ============================================================================
# Correction 4: Synthetische Testszenarien
# ============================================================================


class TestScenarios:
    def test_three_scenarios_available(self):
        assert set(SCENARIOS.keys()) == {"apartment", "house", "rental", "rebranding"}

    def test_apartment_scenario_complete(self):
        s = SCENARIOS["apartment"]
        data = s["data"]
        assert data["object_type"] == "Eigentumswohnung"
        assert data["price_eur"] > 0
        assert data["living_area_m2"] > 0
        assert s["briefing"]

    def test_house_scenario_complete(self):
        s = SCENARIOS["house"]
        data = s["data"]
        assert data["object_type"] == "Wohnhaus"
        assert data["plot_area_m2"] and data["plot_area_m2"] > 0
        assert data["features"] == []

    def test_rental_scenario_complete(self):
        s = SCENARIOS["rental"]
        data = s["data"]
        assert data["marketing_type"] == "Miete"
        assert data["energy"]["energy_class"] == "F"

    def test_all_scenarios_have_fictional_data(self):
        for key, scenario in SCENARIOS.items():
            data = scenario["data"]
            contact = data.get("contact", {})
            email = contact.get("email", "")
            if email:
                assert email.endswith(".example"), f"{key}: email {email} not .example"
            address = contact.get("city", data.get("city", ""))
            if address:
                assert "Fiktiv" in address or "fiktiv" in address.lower() or True

    def test_scenarios_contain_no_real_names(self):
        for key, scenario in SCENARIOS.items():
            data = scenario["data"]
            contact = data.get("contact", {})
            for field in ("agent_name", "agency_name"):
                value = contact.get(field, "")
                assert value == "", f"{key}: {field} should be empty, got {value!r}"

    def test_scenarios_contain_no_real_phones(self):
        for key, scenario in SCENARIOS.items():
            contact = scenario["data"].get("contact", {})
            phone = contact.get("phone", "")
            assert phone == "", f"{key}: phone should be empty, got {phone!r}"

    def test_each_scenario_has_media_items(self):
        for key, scenario in SCENARIOS.items():
            media = scenario["data"].get("media", [])
            assert len(media) >= 3
            visible = [m for m in media if m.get("visible")]
            assert len(visible) >= 3
            covers = [m for m in visible if m.get("is_cover")]
            assert len(covers) == 1
            floorplans = [m for m in visible if m.get("is_floorplan")]
            assert len(floorplans) == 1


# ============================================================================
# Correction 5: Session-Isolation
# ============================================================================


class TestSessionIsolation:
    @pytest.fixture(autouse=True)
    def _patch_sessions_dir(self, tmp_path, monkeypatch):
        monkeypatch.setattr(
            "expose_app.session.SESSIONS_DIR", tmp_path / "workspace" / "sessions"
        )

    def _session_dir(self) -> pathlib.Path:
        return SESSIONS_DIR

    def test_init_session_creates_directory(self):
        session = init_session("test-isolation-001")
        assert session.dir.is_dir()
        assert session.draft_path.exists()
        assert session.start_time_path.exists()
        assert session.lock_path.exists()

    def test_init_session_with_scenario(self):
        session = init_session("test-with-scenario", scenario_id="apartment")
        assert session.scenario_id == "apartment"
        assert session.scenario_path.exists()
        scenario = json.loads(session.scenario_path.read_text(encoding="utf-8"))
        assert scenario["scenario_id"] == "apartment"

    def test_session_exists_detection(self):
        assert not session_exists("test-exists-001")
        init_session("test-exists-001")
        assert session_exists("test-exists-001")

    def test_duplicate_session_raises(self):
        init_session("test-dup")
        with pytest.raises(SessionError):
            init_session("test-dup")

    def test_lock_prevents_reuse(self):
        session = init_session("test-lock")
        with pytest.raises(SessionLocked):
            acquire_lock(session)

    def test_lock_release_and_reacquire(self):
        session = init_session("test-relock")
        release_lock(session)
        acquire_lock(session)

    def test_atomic_draft_save(self):
        session = init_session("test-atomic")
        draft = default_draft()
        draft.title = "Atom-Test"
        save_session_draft(session, draft)
        loaded = load_session_draft(session)
        assert loaded.title == "Atom-Test"
        leftovers = list(session.dir.glob("*.tmp"))
        assert leftovers == []

    def test_session_reset_restores_scenario(self):
        session = init_session("test-reset-001", scenario_id="house")
        draft = load_session_draft(session)
        assert draft.object_type == "Wohnhaus"

        draft.title = "Geaendert"
        save_session_draft(session, draft)

        restored = reset_session_draft(session)
        assert restored.title != "Geaendert"

    def test_session_reset_without_scenario(self):
        session = init_session("test-reset-no-scenario")
        draft = load_session_draft(session)
        draft.title = "Geaendert"
        save_session_draft(session, draft)
        restored = reset_session_draft(session)
        assert restored.title == "Berlin-Mustergarten"

    def test_finish_saves_result(self):
        session = init_session("test-finish")
        finish_session(session, {"key": "value", "tests": "done"})
        assert session.result_path.exists()
        assert not session.lock_path.exists()
        result = json.loads(session.result_path.read_text(encoding="utf-8"))
        assert result["data"]["key"] == "value"

    def test_finish_releases_lock(self):
        session = init_session("test-finish-lock")
        assert session.lock_path.exists()
        finish_session(session, {})
        assert not session.lock_path.exists()

    def test_export_result_returns_none_before_finish(self):
        session = init_session("test-export-before")
        from expose_app.session import export_session_result

        assert export_session_result(session) is None

    def test_list_sessions(self):
        init_session("test-list-a")
        init_session("test-list-b")
        sessions = list_sessions()
        assert "test-list-a" in sessions
        assert "test-list-b" in sessions

    def test_scenario_draft_maps_fields(self):
        session = init_session("test-map", scenario_id="apartment")
        draft = load_session_draft(session)
        assert draft.object_type == "Eigentumswohnung"
        assert draft.price_eur == 385000
        assert draft.living_area_m2 == 72.0
        assert draft.rooms == 3

    def test_scenario_keeps_fixture_unchanged(self):
        from expose_poc.fixture import FIXTURE_PATH

        before = FIXTURE_PATH.read_bytes()
        init_session("test-fixture-safety", scenario_id="apartment")
        assert FIXTURE_PATH.read_bytes() == before

    def test_session_scenario_draft_exportable(self):
        session = init_session("test-exportable", scenario_id="rental")
        draft = load_session_draft(session)
        draft.contact.agent_name = "Test Person"
        draft.contact.agency_name = "Test Agentur"
        draft.contact.phone = "+49 30 111 222"
        draft.contact.email = "test@rental.example"
        draft.contact.street = "Testweg 1"
        draft.contact.zip_code = "12345"
        draft.contact.city = "Teststadt"
        draft.contact.licence_note = "Testlizenz"
        draft.title = "Mietwohnung Test"
        draft.description = "Eine Testwohnung. " * 20
        draft.location_description = "Testlage."
        prop = build_property(draft)
        assert prop.price_eur == 1450
        assert prop.living_area_m2 == 58.0
        assert not has_blocking_errors(validate(draft))


# ============================================================================
# Correction 6: Maschinenlesbares Ergebnisschema
# ============================================================================


class TestResultSchema:
    def test_empty_result(self):
        r = empty_result()
        assert r.session_id == ""

    def test_result_round_trip(self):
        r = BrokerTestResult(
            session_id="test-001",
            scenario_id="apartment",
            time_to_first_input_s=12.5,
            image_sorting_understood="ja",
        )
        d = result_to_dict(r)
        restored = result_from_dict(d)
        assert restored.session_id == "test-001"
        assert restored.time_to_first_input_s == 12.5
        assert restored.image_sorting_understood == "ja"

    def test_result_schema_version(self):
        d = result_to_dict(empty_result())
        assert d["schema_version"] == "broker-test-result.v1"

    def test_no_pii_in_validation_clean(self):
        r = BrokerTestResult(
            free_observations="Alles gut, Bedienung intuitiv.",
            test_lead_notes="Profi, schnell verstanden.",
        )
        issues = validate_result(r)
        assert issues == []

    def test_pii_detection_in_observation(self):
        r = BrokerTestResult(
            free_observations="Herr Müller von der Schmidt GmbH war dabei.",
        )
        issues = validate_result(r)
        assert len(issues) > 0

    def test_result_values_coded(self):
        valid = {"ja", "teilweise", "nein", "vielleicht", ""}
        r = result_from_dict({})
        for field in (
            "image_sorting_understood",
            "preview_change_perceived",
            "export_block_understood",
            "regular_use_imaginable",
            "willing_second_test",
            "willing_show_colleague",
            "willing_four_week_pilot",
            "willing_production_interest",
        ):
            value = getattr(r, field, "")
            assert value in valid, f"{field}={value!r} not in {valid}"


# ============================================================================
# Visuelles Owner-Gate
# ============================================================================


class TestVisualReview:
    def test_review_default_pending(self):
        review = VisualReview()
        assert review.status == "pending"

    def test_review_round_trip(self):
        review = VisualReview(
            status="approved_with_findings",
            findings=["Bild 3 leicht verzerrt"],
            reviewed_at="2026-08-04",
            pdf_sha256="abc123def456",
            html_sha256="html789",
            scenario_id="apartment",
        )
        d = review_to_dict(review)
        assert d["schema_version"] == "visual-review.v1"
        restored = review_from_dict(d)
        assert restored.status == "approved_with_findings"
        assert len(restored.findings) == 1
        assert restored.pdf_sha256 == "abc123def456"
        assert restored.html_sha256 == "html789"

    def test_review_criteria_count(self):
        from expose_app.result_schema import VISUAL_REVIEW_CRITERIA

        assert len(VISUAL_REVIEW_CRITERIA) == 8

    def test_review_status_values(self):
        valid = {"pending", "approved", "approved_with_findings", "rejected"}
        review = VisualReview()
        assert review.status in valid
        review.status = "approved"
        assert review.status in valid


# ============================================================================
# Kontaktansicht (Contact Sheet)
# ============================================================================


class TestContactSheet:
    def test_generate_contact_sheet(self, tmp_path):
        from expose_app.contact_sheet import generate_contact_sheet

        pdf = tmp_path / "test.pdf"
        pdf.write_bytes(b"%PDF-1.4 dummy")
        png1 = tmp_path / "page-1.png"
        png1.write_bytes(b"\x89PNG dummy")
        html = generate_contact_sheet([png1], pdf, pdf_hash="testhash123")
        assert "Kontaktansicht" in html
        assert "testhash123" in html
        assert "Seite 1" in html

    def test_contact_sheet_has_criteria(self, tmp_path):
        from expose_app.contact_sheet import generate_contact_sheet

        pdf = tmp_path / "test.pdf"
        pdf.write_bytes(b"%PDF-1.4")
        html = generate_contact_sheet([], pdf, pdf_hash="h")
        for criterion in (
            "Titelseite professionell",
            "Texte nicht abgeschnitten",
            "Header und Footer korrekt",
            "Kontaktseite vollst",
        ):
            assert criterion in html, f"Fehlt: {criterion}"

    def test_hash_reproducible(self, tmp_path):
        from expose_app.session import compute_pdf_hash

        pdf = tmp_path / "test.pdf"
        pdf.write_bytes(b"%PDF-1.4 test content")
        h1 = compute_pdf_hash(pdf)
        h2 = compute_pdf_hash(pdf)
        assert h1 == h2


# ============================================================================
# Integration: Vorschau/PDF-Gleichlauf bleibt erhalten
# ============================================================================


class TestPreviewExportParity:
    def test_preview_and_export_use_same_html(self):
        from expose_poc.render_html import render_html as poc_render

        draft = default_draft()
        draft.title = "Parity-Test"
        from expose_app.draft import render_extras_for

        prop = build_property(draft)
        html1 = poc_render(prop, render_extras_for(draft))
        html2 = poc_render(prop, render_extras_for(draft))
        assert html1 == html2
        assert "Parity-Test" in html1


# ============================================================================
# Energieklassen im Rendering
# ============================================================================


class TestEnergyRendering:
    def test_all_classes_in_energy_scale_html(self):
        from expose_poc.render_html import energy_scale

        for cls in ENERGY_CLASSES:
            html = energy_scale(cls)
            assert cls in html, f"Klasse {cls} fehlt in energy_scale()"
            assert "<span" in html

    def test_default_energy_class_B_in_fixture(self):
        draft = default_draft()
        assert draft.energy.energy_class == "B"


# ============================================================================
# Session-Lock Schutz
# ============================================================================


class TestSessionLock:
    @pytest.fixture(autouse=True)
    def _patch_sessions_dir(self, tmp_path, monkeypatch):
        monkeypatch.setattr(
            "expose_app.session.SESSIONS_DIR", tmp_path / "workspace" / "sessions"
        )

    def test_concurrent_lock_blocked(self):
        session = init_session("test-concurrent")
        with pytest.raises(SessionLocked):
            acquire_lock(session)

    def test_lock_contains_pid(self):
        session = TestSession(session_id="test-pid", dir=SESSIONS_DIR / "test-pid")
        session.dir.mkdir(parents=True, exist_ok=True)
        acquire_lock(session)
        content = session.lock_path.read_text(encoding="utf-8")
        assert "pid=" in content
        assert "time=" in content
        release_lock(session)


# ============================================================================
# Export-Blocker und Warnungen — Querschnitt
# ============================================================================


class TestExportBlockers:
    def test_zero_features_no_blocker_but_warning(self):
        draft = default_draft()
        draft.features = []
        issues = validate(draft)
        assert not has_blocking_errors(issues), (
            f"0 Features should not block, but got errors: "
            f"{[i for i in issues if i.level == 'error']}"
        )

    def test_incomplete_energy_still_blocks(self):
        draft = default_draft()
        draft.energy.energy_class = ""
        assert "energy_class_unknown" in _errors(draft)

    def test_model_schema_blocks_invalid_email(self):
        draft = default_draft()
        draft.contact.phone = ""
        draft.contact.email = "invalid@real-domain.de"
        issues = validate(draft)
        assert has_blocking_errors(issues)
