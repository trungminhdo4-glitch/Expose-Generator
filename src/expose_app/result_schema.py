"""Maschinenlesbares Ergebnisschema fuer Maklertests.

Manuell ausfuellbar, maschinell auswertbar. Keine Namen, Unternehmen,
E-Mail-Adressen oder Telefonnummern im Ergebnisschema.
"""

from __future__ import annotations

from dataclasses import dataclass

SCHEMA_VERSION = "broker-test-result.v1"


@dataclass
class BrokerTestResult:
    session_id: str = ""
    scenario_id: str = ""
    prototype_version: str = ""

    # Quantitative Metriken
    time_to_first_input_s: float | None = None
    time_to_complete_data_s: float | None = None
    time_to_first_export_s: float | None = None
    questions_asked: int = 0
    questions_notes: str = ""
    missed_required_fields: int = 0
    missed_required_fields_notes: str = ""
    blocking_errors_hit: int = 0
    annoying_issues_count: int = 0
    annoying_issues_notes: str = ""

    # Qualitative Metriken (kodiert)
    image_sorting_understood: str = ""  # ja | teilweise | nein
    preview_change_perceived: str = ""  # ja | nein
    export_block_understood: str = ""  # ja | teilweise | nein
    most_missing_feature: str = ""
    estimated_time_savings: str = ""
    regular_use_imaginable: str = ""  # ja | vielleicht | nein

    # Verhaltenssignale (Zahlungsbereitschaft indirekt)
    willing_second_test: str = ""  # ja | vielleicht | nein
    willing_show_colleague: str = ""  # ja | vielleicht | nein
    willing_four_week_pilot: str = ""  # ja | vielleicht | nein
    willing_production_interest: str = ""  # ja | vielleicht | nein
    replaces_software_or_work: str = ""

    # Preisfrage (unverbindliche Selbstauskunft)
    price_estimate_eur_month: str = ""

    # Freitext
    free_observations: str = ""

    # Testleitungs-Vermerke
    test_lead_notes: str = ""


def result_to_dict(result: BrokerTestResult) -> dict:
    from dataclasses import asdict

    d = asdict(result)
    d["schema_version"] = SCHEMA_VERSION
    return d


def result_from_dict(data: dict) -> BrokerTestResult:
    result = BrokerTestResult()
    for key in (
        "session_id",
        "scenario_id",
        "prototype_version",
        "time_to_first_input_s",
        "time_to_complete_data_s",
        "time_to_first_export_s",
        "questions_asked",
        "questions_notes",
        "missed_required_fields",
        "missed_required_fields_notes",
        "blocking_errors_hit",
        "annoying_issues_count",
        "annoying_issues_notes",
        "image_sorting_understood",
        "preview_change_perceived",
        "export_block_understood",
        "most_missing_feature",
        "estimated_time_savings",
        "regular_use_imaginable",
        "willing_second_test",
        "willing_show_colleague",
        "willing_four_week_pilot",
        "willing_production_interest",
        "replaces_software_or_work",
        "price_estimate_eur_month",
        "free_observations",
        "test_lead_notes",
    ):
        if key in data:
            setattr(result, key, data[key])
    return result


def empty_result() -> BrokerTestResult:
    return BrokerTestResult()


def validate_result(result: BrokerTestResult) -> list[str]:
    """Sichert, dass keine PII im Ergebnis enthalten ist."""
    issues: list[str] = []
    if any(
        c.isdigit() and len(c) == 10
        for c in result.free_observations.split()
        if len(c) >= 8
    ):
        pass
    sensitive_terms = ("@", "Herr ", "Frau ", "GmbH", "AG", "Tel.:", "Mobil:")
    for field_name in (
        "free_observations",
        "test_lead_notes",
        "questions_notes",
        "annoying_issues_notes",
        "replaces_software_or_work",
    ):
        value = getattr(result, field_name, "") or ""
        for term in sensitive_terms:
            if term.lower() in value.lower():
                issues.append(
                    f"Feld '{field_name}' enthaelt moegliche PII "
                    f"(Match: '{term}') — bitte anonymisieren."
                )
    return issues


# Visuelles Owner-Gate — PDF-Review
@dataclass
class VisualReview:
    schema_version: str = "visual-review.v1"
    status: str = "pending"  # pending | approved | approved_with_findings | rejected
    scenario_id: str = ""
    pdf_sha256: str = ""
    html_sha256: str = ""
    data_sha256: str = ""
    reviewed_at: str = ""
    reviewed_by: str = "Owner"
    checks: dict[str, str | None] = None  # type: ignore[assignment]
    findings: list[str] = None  # type: ignore[assignment]
    notes: str = ""

    def __post_init__(self):
        if self.checks is None:
            self.checks = {}
            for criterion in VISUAL_REVIEW_CRITERIA:
                self.checks[criterion] = None  # not_reviewed
        if self.findings is None:
            self.findings = []


VISUAL_REVIEW_CRITERIA = [
    "Titelseite professionell",
    "Texte nicht abgeschnitten",
    "Bilder nicht verzerrt",
    "Abstaende konsistent",
    "Keine ungewollten Leerseiten",
    "Header und Footer korrekt",
    "Energieangaben lesbar",
    "Kontaktseite vollstaendig",
]

REVIEW_CHECK_VALUES = {None, "pass", "fail", "not_applicable"}


def review_to_dict(review: VisualReview) -> dict:
    from dataclasses import asdict

    d = asdict(review)
    return d


def review_from_dict(data: dict) -> VisualReview:
    checks = data.get("checks", {})
    validated_checks: dict[str, str | None] = {}
    for criterion in VISUAL_REVIEW_CRITERIA:
        value = checks.get(criterion) if isinstance(checks, dict) else None
        validated_checks[criterion] = value if value in REVIEW_CHECK_VALUES else None
    return VisualReview(
        schema_version=data.get("schema_version", "visual-review.v1"),
        status=data.get("status", "pending"),
        scenario_id=data.get("scenario_id", ""),
        pdf_sha256=data.get("pdf_sha256", ""),
        html_sha256=data.get("html_sha256", ""),
        data_sha256=data.get("data_sha256", ""),
        reviewed_at=data.get("reviewed_at", ""),
        reviewed_by=data.get("reviewed_by", "Owner"),
        checks=validated_checks,
        findings=data.get("findings", []),
        notes=data.get("notes", ""),
    )


ALLOWED_REVIEW_STATUSES = {"pending", "approved", "approved_with_findings", "rejected"}
