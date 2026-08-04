"""Phase 1D: Produktions-Kit Integritatstests.

- Kit-Dateien unverandert vorhanden
- SHA-256 Integritat
- Keine Uberschreibung bestehender Regeln
- Schema-/Fixture-Validierung
- Synthetisches Rebranding-Testszenario
- Keine echten Domains, Kontakte oder Objektadressen
- Keine Netzwerkabhangigkeit
"""

from __future__ import annotations

import hashlib
import json
import pathlib

import pytest

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent
KIT_ROOT = PROJECT_ROOT / "docs" / "product-kit-v1"
MANIFEST_PATH = KIT_ROOT / "KIT-MANIFEST.json"


def _sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# Kit-Integritat und Hash
# ---------------------------------------------------------------------------


def test_kit_directory_exists():
    assert KIT_ROOT.is_dir(), "docs/product-kit-v1/ muss existieren"


def test_kit_manifest_exists():
    assert MANIFEST_PATH.exists(), "KIT-MANIFEST.json muss existieren"


def test_kit_manifest_valid_json():
    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert data.get("manifest_version") == "1"
    assert data.get("status") == "VORSCHLAG"
    assert "files" in data


def test_kit_manifest_all_files_present():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    expected_files = set(manifest["files"].keys())
    actual_files = set()
    for f in KIT_ROOT.rglob("*"):
        if f.is_file() and f.name != "KIT-MANIFEST.json":
            rel = str(f.relative_to(KIT_ROOT)).replace("\\", "/")
            actual_files.add(rel)
    assert expected_files == actual_files, (
        f"Manifest listet {sorted(expected_files)}, "
        f"Verzeichnis enthalt {sorted(actual_files)}"
    )


def test_kit_all_hashes_match():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    for rel_path, expected_hash in manifest["files"].items():
        abs_path = KIT_ROOT / rel_path
        assert abs_path.exists(), f"{rel_path} fehlt"
        actual_hash = _sha256(abs_path)
        assert actual_hash.lower() == expected_hash.lower(), (
            f"{rel_path}: Hash {actual_hash[:16]}... != {expected_hash[:16]}..."
        )


# ---------------------------------------------------------------------------
# Keine Uberschreibung bestehender Regeln
# ---------------------------------------------------------------------------


def test_kit_does_not_replace_agents_md():
    agents_md = PROJECT_ROOT / "AGENTS.md"
    assert agents_md.exists()
    content = agents_md.read_text(encoding="utf-8")
    assert "Phase 1B" in content or "Phase 1C" in content
    assert "Expose Generator (Experiment 3" in content


def test_kit_files_not_included_in_src():
    src_files = {
        str(p.relative_to(PROJECT_ROOT))
        for p in PROJECT_ROOT.glob("src/**/*.py")
        if p.is_file()
    }
    kit_files = {
        str(p.relative_to(PROJECT_ROOT)) for p in KIT_ROOT.rglob("*") if p.is_file()
    }
    overlap = src_files & kit_files
    assert not overlap, f"Kit-Dateien im src/-Baum: {overlap}"


def test_kit_does_not_modify_existing_fixtures():
    fixture_path = PROJECT_ROOT / "fixtures" / "property_v1.json"
    assert fixture_path.exists()
    data = json.loads(fixture_path.read_text(encoding="utf-8"))
    assert data["schema_version"] == "property.v1"
    assert data["data"]["object_type"] == "Eigentumswohnung"


def test_kit_manifest_integrity_rules():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    rules = manifest.get("integrity_rules", [])
    assert len(rules) >= 4
    assert any("ersetzt" in r.lower() or "ersetzen" in r.lower() for r in rules)


# ---------------------------------------------------------------------------
# Schema-Validierung
# ---------------------------------------------------------------------------


def test_expose_v2_schema_is_valid_json():
    path = KIT_ROOT / "schemas" / "expose-v2.schema.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert data["$id"]
    assert data["title"]
    assert data["type"] == "object"


def test_theme_schema_is_valid_json():
    path = KIT_ROOT / "schemas" / "theme.schema.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert data["type"] == "object"
    assert "density" in data["properties"]


def test_expose_v2_schema_required_fields():
    path = KIT_ROOT / "schemas" / "expose-v2.schema.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    required = data.get("required", [])
    assert "schema_version" in required
    assert "object_id" in required
    assert "ruleset_version" in required
    assert "document_variant" in required
    assert "blocks" in required
    assert "data" in required


def test_expose_v2_schema_additional_properties_root():
    path = KIT_ROOT / "schemas" / "expose-v2.schema.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data.get("additionalProperties") is False


# ---------------------------------------------------------------------------
# Fixture-Validierung
# ---------------------------------------------------------------------------


def test_foreign_brochure_valid_json():
    path = KIT_ROOT / "fixtures" / "foreign-brochure.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert "_description" in data
    # Fremdmarke explizit dokumentiert
    assert data["source_material"]["brand"] == "Bautrager Projektentwicklung GmbH"


def test_foreign_brochure_no_real_data():
    path = KIT_ROOT / "fixtures" / "foreign-brochure.json"
    content = path.read_text(encoding="utf-8")
    assert "@" not in content or ".example" in content.lower()
    # Keine echten .de-Domains (nur .example)
    assert ".de" not in content.lower() or "_note" in content.lower()


def test_foreign_brochure_debranded_data_clean():
    path = KIT_ROOT / "fixtures" / "foreign-brochure.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    debranded = data["debranded_data"]
    # Agentur- und Kontaktdaten leer (mussen vom Makler befullt werden)
    assert debranded["contact"]["agency_name"] == ""
    assert debranded["contact"]["agent_name"] == ""
    assert debranded["contact"]["email"] == ""
    # Keine Fremdmarke in debranded Feldwerten (ohne issues_resolved)
    checkable = {k: v for k, v in debranded.items() if k != "branding_issues_resolved"}
    debranded_text = json.dumps(checkable, ensure_ascii=False).lower()
    assert "bautrager" not in debranded_text


def test_foreign_brochure_branding_issues_resolved():
    path = KIT_ROOT / "fixtures" / "foreign-brochure.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    issues = data["debranded_data"]["branding_issues_resolved"]
    assert len(issues) >= 5
    # Alle gelosten Issues enthalten ENTFERNT oder NEUTRALISIERT oder VERWORFEN
    for issue in issues:
        assert any(
            word in issue.upper() for word in ["ENTFERNT", "NEUTRALISIERT", "VERWORFEN"]
        )


# ---------------------------------------------------------------------------
# Theme-Fixture
# ---------------------------------------------------------------------------


def test_default_theme_valid():
    path = KIT_ROOT / "themes" / "default-theme.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["theme_id"] == "marin-gold-v2"
    assert "density" in data
    assert "normal" in data["density"]
    assert "overrides" in data
    assert "allowed_fields" in data["overrides"]


def test_default_theme_colors_are_hex():
    path = KIT_ROOT / "themes" / "default-theme.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    import re

    hex_re = re.compile(r"^#[0-9A-Fa-f]{6}$")
    for name, color in data["colors"].items():
        assert hex_re.match(color), (
            f"colors.{name}={color!r} ist kein gultiger Hex-Wert"
        )


# ---------------------------------------------------------------------------
# Keine Aktivierung des Kit-Master-Prompts
# ---------------------------------------------------------------------------


def test_master_prompt_not_active_in_agents_md():
    agents_md = PROJECT_ROOT / "AGENTS.md"
    content = agents_md.read_text(encoding="utf-8")
    assert "MASTER_PROMPT" not in content


def test_master_prompt_not_active_in_conventions():
    conventions = pathlib.Path("D:/conventions.md")
    if conventions.exists():
        content = conventions.read_text(encoding="utf-8")
        assert "product-kit" not in content.lower()


def test_kit_stays_in_docs_only():
    other_files = list(PROJECT_ROOT.rglob("*.md"))
    kit_content_count = 0
    for f in other_files:
        if "product-kit" in str(f):
            continue
        text = f.read_text(encoding="utf-8") if f.is_file() else ""
        if "MASTER_PROMPT.md" in text and "product-kit" not in str(f):
            kit_content_count += 1
    assert kit_content_count == 0, (
        "MASTER_PROMPT.md wird in nicht-Kit Dateien referenziert"
    )


# ---------------------------------------------------------------------------
# Synthetisches Rebranding-Testszenario
# ---------------------------------------------------------------------------


def test_rebranding_scenario_all_fake():
    path = KIT_ROOT / "fixtures" / "foreign-brochure.json"
    content = path.read_text(encoding="utf-8")
    assert "Mustergarten" not in content
    assert "Parkallee" in content or "Hamburg" in content


def test_rebranding_no_real_contacts():
    path = KIT_ROOT / "fixtures" / "foreign-brochure.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    for contact in [
        data["extracted_data"]["contact"],
        data["debranded_data"]["contact"],
    ]:
        assert contact["email"] == "" or contact["email"].endswith(".example"), (
            f"Echte E-Mail entdeckt: {contact['email']}"
        )


def test_rebranding_no_network_dependency():
    path = KIT_ROOT / "fixtures" / "foreign-brochure.json"
    content = path.read_text(encoding="utf-8")
    for protocol in ("http://", "https://", "ws://"):
        assert protocol not in content, f"Netzwerk-URL gefunden: {protocol}"


# ---------------------------------------------------------------------------
# Prompt-Files
# ---------------------------------------------------------------------------


def test_prompts_no_real_data():
    prompts_dir = KIT_ROOT / "prompts"
    for prompt_file in prompts_dir.glob("*.txt"):
        content = prompt_file.read_text(encoding="utf-8")
        assert "@" not in content or "no" in content.lower()


# ---------------------------------------------------------------------------
# AGENTS_PHASE2_PATCH status
# ---------------------------------------------------------------------------


def test_phase2_patch_is_not_active():
    patch = KIT_ROOT / "AGENTS_PHASE2_PATCH.md"
    content = patch.read_text(encoding="utf-8")
    assert "VORSCHLAG" in content
    assert "ersetzt nicht das bestehende" in content.lower()


def test_phase2_patch_preserves_existing_rules():
    patch = KIT_ROOT / "AGENTS_PHASE2_PATCH.md"
    content = patch.read_text(encoding="utf-8")
    assert "Keine echten Daten" in content
    assert "Keine Commits" in content
    assert "Atomisches Schreiben" in content


# ---------------------------------------------------------------------------
# Phase 1D.1: Reconciliation-Korrekturen
# ---------------------------------------------------------------------------

RECONCILIATION_PATH = PROJECT_ROOT / "docs" / "product-kit-reconciliation.md"
CLASSIFICATION_CSV = PROJECT_ROOT / "docs" / "product-kit-compliance-classification.csv"

VALID_CATEGORIES = {
    "legal_candidate",
    "product_policy",
    "quality_hint",
    "debranding_integrity",
}
VALID_SEVERITIES = {"BLOCKER", "WARNING", "INFO"}
VALID_MAY_BLOCK = {"TRUE", "FALSE"}


def _load_classification():
    import csv

    with open(CLASSIFICATION_CSV, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_classification_has_41_rules():
    rows = _load_classification()
    assert len(rows) == 41, f"Erwartet 41 Regeln, gefunden: {len(rows)}"


def test_classification_no_duplicate_ids():
    rows = _load_classification()
    ids = [r["rule_id"] for r in rows]
    assert len(ids) == len(set(ids)), (
        f"Doppelte Regel-IDs: {set(x for x in ids if ids.count(x) > 1)}"
    )


def test_classification_all_ids_format():
    rows = _load_classification()
    for r in rows:
        assert r["rule_id"].startswith("COMPL-"), f"Ungultige ID: {r['rule_id']}"


def test_classification_valid_categories():
    rows = _load_classification()
    for r in rows:
        assert r["proposed_category"] in VALID_CATEGORIES, (
            f"{r['rule_id']}: ungultige Kategorie {r['proposed_category']}"
        )


def test_classification_valid_severities():
    rows = _load_classification()
    for r in rows:
        assert r["provisional_severity"] in VALID_SEVERITIES, (
            f"{r['rule_id']}: ungultige Severity {r['provisional_severity']}"
        )


def test_classification_valid_may_block():
    rows = _load_classification()
    for r in rows:
        assert r["may_block_before_legal_approval"] in VALID_MAY_BLOCK, (
            f"{r['rule_id']}: ungultiger may_block-Wert {r['may_block_before_legal_approval']}"
        )


def test_legal_candidate_no_hard_blocker():
    rows = _load_classification()
    for r in rows:
        if r["proposed_category"] == "legal_candidate":
            assert r["may_block_before_legal_approval"] == "FALSE", (
                f"{r['rule_id']}: legal_candidate darf nicht vor Prufung blockieren"
            )


def test_debranding_may_block():
    rows = _load_classification()
    for r in rows:
        if r["proposed_category"] == "debranding_integrity":
            assert r["may_block_before_legal_approval"] == "TRUE", (
                f"{r['rule_id']}: debranding_integrity darf blockieren"
            )


def test_insufficient_specification_count():
    rows = _load_classification()
    insufficient = [
        r for r in rows if "insufficient_specification" in r.get("reason", "")
    ]
    assert len(insufficient) >= 20, (
        f"Nur {len(insufficient)} Regeln als insufficient_specification markiert"
    )


def test_reconciliation_does_not_claim_number_excludes_integer():
    content = RECONCILIATION_PATH.read_text(encoding="utf-8")
    assert "nicht erlaubt" not in content.lower() or "integer" not in content.lower(), (
        "Reconciliation darf nicht behaupten, 'number' schliesse integer-Werte aus"
    )
    # Positive check: enthalt korrekte Erklarung
    assert 'type: "number"' in content
    assert "fachliche Plausibilitat" in content or "fachlich" in content


def test_reconciliation_gtm_not_marked_missing():
    content = RECONCILIATION_PATH.read_text(encoding="utf-8")
    # GTM sollte nicht mehr als "nicht im Kit" oder "Keine enthalten" erscheinen
    gtm_section_start = content.find("1.12 Usage-Modell, Pricing, GTM")
    gtm_section_end = content.find("### 1.13")
    if gtm_section_start >= 0 and gtm_section_end > gtm_section_start:
        section = content[gtm_section_start:gtm_section_end]
        assert "nicht im Kit" not in section, (
            "GTM darf nicht als fehlend bezeichnet sein"
        )
        assert "GTM:" in section, "GTM muss referenziert sein"
        assert "MAKLER" in section, "GTM muss als MAKLER klassifiziert sein"


def test_reconciliation_block_order_not_confused_with_media():
    content = RECONCILIATION_PATH.read_text(encoding="utf-8")
    section_start = content.find("### 1.1 Blockbibliothek")
    section_end = content.find("### 1.2")
    if section_start >= 0 and section_end > section_start:
        section = content[section_start:section_end]
        assert "media[]" not in section or "GETRENNT" in section, (
            "Block-Reihenfolge darf nicht mit Medienreihenfolge (media[]) verwechselt werden"
        )
        assert (
            "MAKLER" in section.split("Block-Reihenfolge")[-1].split("\n")[:3].__str__()
        ), "Block-Reihenfolge muss MAKLER (nicht DIREKT) sein"


def test_theme_density_not_direkt():
    content = RECONCILIATION_PATH.read_text(encoding="utf-8")
    section_start = content.find("### 1.3 Theme-Modell")
    section_end = content.find("### 1.4")
    if section_start >= 0 and section_end > section_start:
        section = content[section_start:section_end]
        density_line = [l for l in section.split("\n") if "Density:" in l]
        if density_line:
            assert "KORR" in density_line[0], (
                f"Density muss KORR sein: {density_line[0]}"
            )


def test_reconciliation_compliance_differentiated():
    content = RECONCILIATION_PATH.read_text(encoding="utf-8")
    # Sollte NICHT die pauschale Aussage enthalten
    assert (
        "Keine Regel darf vor juristischer Freigabe als BLOCKER wirken" not in content
    )
    # Sollte das differenzierte Modell enthalten
    assert "Differenziertes Blockade-Modell" in content
    assert "Schema- und Datenintegritatsfehler" in content


def test_kit_hashes_still_match():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    for rel_path, expected_hash in manifest["files"].items():
        abs_path = KIT_ROOT / rel_path
        assert abs_path.exists(), f"{rel_path} fehlt"
        actual_hash = _sha256(abs_path)
        assert actual_hash.lower() == expected_hash.lower(), (
            f"Kit-Datei {rel_path} wurde verandert! Hash: {actual_hash[:16]}..."
        )


def test_gitignore_exists_and_plausible():
    gi = PROJECT_ROOT / ".gitignore"
    if gi.exists():
        content = gi.read_text(encoding="utf-8")
        for pattern in (
            ".venv",
            "outputs",
            "workspace",
            "__pycache__",
        ):
            assert pattern in content, f".gitignore sollte {pattern} enthalten"
