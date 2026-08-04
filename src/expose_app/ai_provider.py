"""KI-agnostischer Datenvertrag: Provider-Protokoll und Domain-Modelle.

Keine echten KI-Aufrufe. Dieser Modul definiert die Schnittstelle,
die spaeter von OpenAIProvider, MistralProvider etc. implementiert wird.

MockAIProvider ist der einzige funktionsfaehige Adapter in Phase 1E.
"""

from __future__ import annotations

import hashlib
import json
import uuid
from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

PROVENANCE_VERSION = "provenance.v1"
EXTRACTION_VERSION = "extraction-result.v1"
COPY_VERSION = "copy-result.v1"


# ── Provenance je Wert ────────────────────────────────────────────


@dataclass
class Provenance:
    source_id: str = ""
    source_page: str = ""
    source_excerpt: str = ""
    confidence: float = 0.0
    extraction_method: str = "manual"


# ── Extrahiertes Feld ─────────────────────────────────────────────

FIELD_STATUSES = ("empty", "extracted", "conflict", "confirmed", "locked", "invalid")


@dataclass
class ExtractedField:
    field_path: str
    value: str
    provenance: Provenance = field(default_factory=Provenance)
    user_confirmed: bool = False
    conflicts: list[ExtractedField] = field(default_factory=list)

    @property
    def status(self) -> str:
        if self.user_confirmed and self.conflicts:
            return "confirmed"
        if self.conflicts:
            return "conflict"
        if self.user_confirmed:
            return "confirmed"
        if self.provenance.source_id and self.provenance.confidence > 0:
            return "extracted"
        return "empty"


# ── Extraction-Ergebnis ───────────────────────────────────────────


@dataclass
class ExtractionResult:
    provider: str
    model: str
    prompt_version: str
    schema_version: str
    fields: list[ExtractedField] = field(default_factory=list)
    conflicts: list[dict] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    usage: dict = field(default_factory=dict)
    request_id: str = ""

    def __post_init__(self):
        if not self.request_id:
            self.request_id = str(uuid.uuid4())[:8]

    def to_dict(self) -> dict:
        return {
            "provider": self.provider,
            "model": self.model,
            "prompt_version": self.prompt_version,
            "schema_version": self.schema_version,
            "fields": [
                {
                    "field_path": f.field_path,
                    "value": f.value,
                    "source_id": f.provenance.source_id,
                    "source_page": f.provenance.source_page,
                    "source_excerpt": f.provenance.source_excerpt,
                    "confidence": f.provenance.confidence,
                    "user_confirmed": f.user_confirmed,
                    "extraction_method": f.provenance.extraction_method,
                    "status": f.status,
                    "conflicts": [
                        {
                            "source_page": c.provenance.source_page,
                            "value": c.value,
                            "source_excerpt": c.provenance.source_excerpt,
                        }
                        for c in f.conflicts
                    ]
                    if f.conflicts
                    else [],
                }
                for f in self.fields
            ],
            "warnings": self.warnings,
            "usage": self.usage,
            "request_id": self.request_id,
        }

    @staticmethod
    def _deserialize_field(data: dict) -> ExtractedField:
        conflicts_data = data.get("conflicts", [])
        conflicts = [
            ExtractedField(
                field_path=data.get("field_path", ""),
                value=c.get("value", ""),
                provenance=Provenance(
                    source_page=c.get("source_page", ""),
                    source_excerpt=c.get("source_excerpt", ""),
                ),
            )
            for c in conflicts_data
        ]
        return ExtractedField(
            field_path=data.get("field_path", ""),
            value=data.get("value", ""),
            provenance=Provenance(
                source_id=data.get("source_id", ""),
                source_page=data.get("source_page", ""),
                source_excerpt=data.get("source_excerpt", ""),
                confidence=data.get("confidence", 0.0),
                extraction_method=data.get("extraction_method", "manual"),
            ),
            user_confirmed=data.get("user_confirmed", False),
            conflicts=conflicts,
        )

    @staticmethod
    def from_dict(data: dict) -> ExtractionResult:
        return ExtractionResult(
            provider=data.get("provider", ""),
            model=data.get("model", ""),
            prompt_version=data.get("prompt_version", ""),
            schema_version=data.get("schema_version", EXTRACTION_VERSION),
            fields=[
                ExtractionResult._deserialize_field(f) for f in data.get("fields", [])
            ],
            conflicts=data.get("conflicts", []),
            warnings=data.get("warnings", []),
            usage=data.get("usage", {}),
            request_id=data.get("request_id", ""),
        )


# ── Copy-Generierung ──────────────────────────────────────────────


@dataclass
class CopySlot:
    slot_id: str
    label: str
    source_facts_hash: str = ""
    provider: str = ""
    model: str = ""
    prompt_version: str = ""
    generated_text: str = ""
    user_edited_text: str = ""
    status: str = "empty"
    confirmed_by_user: bool = False

    def to_dict(self) -> dict:
        return {
            "slot_id": self.slot_id,
            "label": self.label,
            "source_facts_hash": self.source_facts_hash,
            "provider": self.provider,
            "model": self.model,
            "prompt_version": self.prompt_version,
            "generated_text": self.generated_text,
            "user_edited_text": self.user_edited_text,
            "status": self.status,
            "confirmed_by_user": self.confirmed_by_user,
        }

    @staticmethod
    def from_dict(data: dict) -> CopySlot:
        return CopySlot(
            slot_id=data.get("slot_id", ""),
            label=data.get("label", ""),
            source_facts_hash=data.get("source_facts_hash", ""),
            provider=data.get("provider", ""),
            model=data.get("model", ""),
            prompt_version=data.get("prompt_version", ""),
            generated_text=data.get("generated_text", ""),
            user_edited_text=data.get("user_edited_text", ""),
            status=data.get("status", "empty"),
            confirmed_by_user=data.get("confirmed_by_user", False),
        )


@dataclass
class CopyGenerationResult:
    slot_id: str
    generated_text: str
    facts_hash: str = ""
    provider: str = ""
    model: str = ""
    prompt_version: str = ""
    warnings: list[str] = field(default_factory=list)
    usage: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "slot_id": self.slot_id,
            "generated_text": self.generated_text,
            "facts_hash": self.facts_hash,
            "provider": self.provider,
            "model": self.model,
            "prompt_version": self.prompt_version,
            "warnings": self.warnings,
            "usage": self.usage,
        }


# ── Quell-Dokumente ───────────────────────────────────────────────


@dataclass
class SourceDocument:
    source_id: str
    source_type: str  # "manual", "text", "json", "simulated_pdf"
    label: str
    content: str = ""
    page_count: int = 1

    def to_dict(self) -> dict:
        return {
            "source_id": self.source_id,
            "source_type": self.source_type,
            "label": self.label,
            "content": self.content,
            "page_count": self.page_count,
        }


# ── ExtractionContext ─────────────────────────────────────────────


@dataclass
class ExtractionContext:
    schema_version: str = EXTRACTION_VERSION
    target_fields: list[str] = field(default_factory=list)
    language: str = "de"


@dataclass
class CopyGenerationRequest:
    slot_id: str
    confirmed_facts: dict = field(default_factory=dict)
    style_hint: str = ""
    max_length: int = 1500


# ── AIProvider-Protokoll ──────────────────────────────────────────


@runtime_checkable
class AIProvider(Protocol):
    def extract(
        self,
        source: SourceDocument,
        schema_version: str,
        extraction_context: ExtractionContext,
    ) -> ExtractionResult:
        """Extrahiert strukturierte Felder aus einem Quell-Dokument."""
        ...

    def generate_copy(
        self,
        draft: dict,
        request: CopyGenerationRequest,
    ) -> CopyGenerationResult:
        """Generiert einen Textvorschlag fuer einen definierten Slot."""
        ...


# ── Mock AI Provider — deterministisch, kein Netzwerk ─────────────

MOCK_PROVIDER = "mock"
MOCK_MODEL = "mock-ai-v1"
MOCK_PROMPT_VERSION = "2026-08-04"

MOCK_SLOT_LABELS = {
    "title": "Titel",
    "short_description": "Kurzbeschreibung",
    "description": "Objektbeschreibung",
    "location": "Lage",
    "features_text": "Ausstattung",
    "closing": "Abschlussformulierung",
}


class MockAIProvider(AIProvider):
    def extract(
        self,
        source: SourceDocument,
        schema_version: str = EXTRACTION_VERSION,
        extraction_context: ExtractionContext | None = None,
    ) -> ExtractionResult:
        ctx = extraction_context or ExtractionContext()
        fields = _mock_extract_fields(source)
        return ExtractionResult(
            provider=MOCK_PROVIDER,
            model=MOCK_MODEL,
            prompt_version=MOCK_PROMPT_VERSION,
            schema_version=schema_version,
            fields=fields,
            warnings=_mock_warnings(source),
            usage={
                "tokens_in": len(source.content) // 4,
                "tokens_out": len(fields) * 10,
            },
        )

    def generate_copy(
        self,
        draft: dict | None = None,
        request: CopyGenerationRequest | None = None,
    ) -> CopyGenerationResult:
        if request is None:
            request = CopyGenerationRequest(slot_id="description")
        facts = request.confirmed_facts or {}
        if draft:
            facts = {**draft, **facts}
        text = _mock_generate_text(request.slot_id, facts)
        facts_hash = _hash_facts(facts)
        return CopyGenerationResult(
            slot_id=request.slot_id,
            generated_text=text,
            facts_hash=facts_hash,
            provider=MOCK_PROVIDER,
            model=MOCK_MODEL,
            prompt_version=MOCK_PROMPT_VERSION,
        )


# ── Mock-Extraktionslogik (deterministisch) ───────────────────────


def _mock_extract_fields(source: SourceDocument) -> list[ExtractedField]:
    """Deterministische Mock-Extraktion aus dem synthetischen Rebranding-Szenario."""
    if source.source_type == "simulated_pdf":
        return _mock_rebranding_extract()
    if source.source_type == "json":
        return _mock_json_extract(source)
    return _mock_text_extract(source.content)


def _mock_rebranding_extract() -> list[ExtractedField]:
    from expose_app.scenarios import SCENARIOS

    scenario = SCENARIOS.get("rebranding", {})
    data = scenario.get("data", {})
    p = Provenance(
        source_id="foreign-brochure",
        source_page="1",
        confidence=0.92,
        extraction_method="mock_ai",
    )

    fields = [
        ExtractedField("object_type", data.get("object_type", "Eigentumswohnung"), p),
        ExtractedField("marketing_type", data.get("marketing_type", "Kauf"), p),
        ExtractedField(
            "street",
            data.get("street", "Parkallee 42"),
            Provenance(
                source_id="foreign-brochure",
                source_page="1",
                source_excerpt="Parkallee 42, 20144 Hamburg",
                confidence=0.95,
                extraction_method="mock_ai",
            ),
        ),
        ExtractedField(
            "zip_code",
            data.get("zip_code", "20144"),
            Provenance(
                source_id="foreign-brochure",
                source_page="1",
                source_excerpt="20144 Hamburg",
                confidence=0.95,
                extraction_method="mock_ai",
            ),
        ),
        ExtractedField(
            "city",
            data.get("city", "Hamburg"),
            Provenance(
                source_id="foreign-brochure",
                source_page="1",
                source_excerpt="Hamburg",
                confidence=0.95,
                extraction_method="mock_ai",
            ),
        ),
    ]

    # Konflikt: District — Extraktion vs. freies Feld
    district_p1 = Provenance(
        source_id="foreign-brochure",
        source_page="1",
        source_excerpt="Bezirk: Hamburg-Eimsbüttel",
        confidence=0.88,
        extraction_method="mock_ai",
    )
    district_conflict = ExtractedField(
        "district",
        "Hamburg-Eimsbüttel",
        Provenance(
            source_id="foreign-brochure",
            source_page="2",
            source_excerpt="(Fremdmarke: Bauträger Projektentwicklung GmbH)",
            confidence=0.70,
            extraction_method="mock_ai",
        ),
    )
    fields.append(
        ExtractedField(
            "district", "Hamburg-Eimsbüttel", district_p1, conflicts=[district_conflict]
        )
    )

    # Konflikt: Wohnfläche — zwei Quellen
    p_living_1 = Provenance(
        source_id="foreign-brochure",
        source_page="2",
        source_excerpt="Wohnfläche: ca. 94,5 m²",
        confidence=0.90,
        extraction_method="mock_ai",
    )
    p_living_2 = ExtractedField(
        "living_area_m2",
        "97.0",
        Provenance(
            source_id="foreign-brochure",
            source_page="3",
            source_excerpt="Gesamtfläche lt. Aufmass: 97 m²",
            confidence=0.75,
            extraction_method="mock_ai",
        ),
    )
    fields.append(
        ExtractedField("living_area_m2", "94.5", p_living_1, conflicts=[p_living_2])
    )

    fields.append(
        ExtractedField(
            "price_eur",
            str(data.get("price_eur", 720000)),
            Provenance(
                source_id="foreign-brochure",
                source_page="1",
                source_excerpt="Kaufpreis: 720.000 EUR",
                confidence=0.96,
                extraction_method="mock_ai",
            ),
        )
    )
    fields.append(
        ExtractedField(
            "rooms",
            str(data.get("rooms", 3)),
            Provenance(
                source_id="foreign-brochure",
                source_page="2",
                source_excerpt="3,5 Zimmer",
                confidence=0.93,
                extraction_method="mock_ai",
            ),
        )
    )

    energy_p = Provenance(
        source_id="foreign-brochure",
        source_page="4",
        source_excerpt="Energieausweis",
        confidence=0.85,
        extraction_method="mock_ai",
    )
    fields.append(ExtractedField("energy.class", "A", energy_p))
    fields.append(ExtractedField("energy.demand", "55", energy_p))
    fields.append(ExtractedField("energy.carrier", "Fernwärme", energy_p))

    feature_p = Provenance(
        source_id="foreign-brochure",
        source_page="3",
        source_excerpt="Ausstattung",
        confidence=0.87,
        extraction_method="mock_ai",
    )
    features = data.get("features", [])
    fields.append(ExtractedField("features", "\n".join(features), feature_p))

    return fields


def _mock_json_extract(source: SourceDocument) -> list[ExtractedField]:
    try:
        data = json.loads(source.content)
    except (json.JSONDecodeError, TypeError):
        return []
    p = Provenance(
        source_id=source.source_id,
        source_page="1",
        confidence=1.0,
        extraction_method="manual",
    )
    fields = []
    for key, value in data.items():
        if isinstance(value, (str, int, float, bool)):
            fields.append(ExtractedField(key, str(value), p, user_confirmed=True))
        elif isinstance(value, dict):
            for sub_key, sub_val in value.items():
                if isinstance(sub_val, (str, int, float, bool)):
                    fields.append(
                        ExtractedField(
                            f"{key}.{sub_key}", str(sub_val), p, user_confirmed=True
                        )
                    )
        elif isinstance(value, list):
            fields.append(
                ExtractedField(
                    key, "\n".join(str(v) for v in value), p, user_confirmed=True
                )
            )
    return fields


def _mock_text_extract(content: str) -> list[ExtractedField]:
    if not content.strip():
        return []
    p = Provenance(
        source_id="manual-text",
        source_page="1",
        confidence=0.5,
        extraction_method="mock_ai",
    )
    lines = [l for l in content.split("\n") if l.strip()]
    fields = []
    for i, line in enumerate(lines[:10]):
        fields.append(ExtractedField(f"line_{i + 1}", line.strip(), p))
    return fields


def _mock_warnings(source: SourceDocument) -> list[str]:
    warnings = []
    if source.source_type == "simulated_pdf":
        warnings.append(
            "Fremdmarke 'Bauträger Projektentwicklung GmbH' erkannt — bitte manuell prüfen."
        )
    if source.source_type == "text":
        warnings.append(
            "Freitext-Extraktion hat geringe Konfidenz — bitte alle Werte prüfen."
        )
    return warnings


def _mock_generate_text(slot_id: str, facts: dict) -> str:
    label = MOCK_SLOT_LABELS.get(slot_id, slot_id)
    city = str(facts.get("city", facts.get("data.city", "")))
    district = str(facts.get("district", facts.get("data.district", "")))
    rooms = str(facts.get("rooms", facts.get("data.rooms", "")))
    area = str(facts.get("living_area_m2", facts.get("data.living_area_m2", "")))
    obj_type = str(facts.get("object_type", facts.get("data.object_type", "Immobilie")))
    price = str(facts.get("price_eur", facts.get("data.price_eur", "")))
    features_raw = str(facts.get("features", facts.get("data.features", "")))

    if slot_id == "title":
        return (
            f"{district} — {obj_type} in {city}"
            if district
            else f"{obj_type} in {city}"
        )

    if slot_id == "short_description":
        location = city or "guter Lage"
        return f"Helle {rooms}-Zimmer-{obj_type} in {location}. {area} m² Wohnfläche, {', '.join(features_raw.split(chr(10))[:3]) if features_raw else 'gepflegter Zustand'}. Erstbezug nach Sanierung — ideal für Eigennutzer und Kapitalanleger."

    if slot_id == "description":
        parts = []
        if city and district:
            parts.append(
                f"Diese attraktive {obj_type} befindet sich im begehrten {district} in {city}."
            )
        if rooms and area:
            parts.append(
                f"Die Wohnung bietet {rooms} Zimmer auf ca. {area} m² Wohnfläche und überzeugt durch einen durchdachten Grundriss mit viel Tageslicht."
            )
        if features_raw:
            feats = features_raw.split("\n") if "\n" in features_raw else [features_raw]
            parts.append(f"Zur gehobenen Ausstattung gehören: {', '.join(feats[:4])}.")
        parts.append(
            "Die Immobilie eignet sich hervorragend für Eigennutzer, die Wert auf eine ruhige, aber zentrale Lage legen."
        )
        if price:
            parts.append(f"Der Kaufpreis beträgt {price} EUR.")
        return "\n\n".join(parts)

    if slot_id == "location":
        return f"{city}, {district} — eine der gefragtesten Wohnlagen der Stadt. Hervorragende Infrastruktur mit Einkaufsmöglichkeiten, Schulen und öffentlichen Verkehrsmitteln in unmittelbarer Nähe. Ruhige Seitenstraße mit altem Baumbestand."

    if slot_id == "features_text":
        if features_raw:
            feats = features_raw.split("\n") if "\n" in features_raw else [features_raw]
            return "\n".join(f"- {f.strip()}" for f in feats if f.strip())
        return "- Hochwertiger Bodenbelag\n- Moderne Einbauküche\n- Tageslichtbad"

    if slot_id == "closing":
        return "Wir laden Sie herzlich zu einer persönlichen Besichtigung ein. Vereinbaren Sie noch heute einen Termin — wir freuen uns auf Ihre Kontaktaufnahme."

    return f"[Mock AI] Kein Template für Slot '{slot_id}' definiert."


def _hash_facts(facts: dict) -> str:
    serialized = json.dumps(facts, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()[:16]


# ── Adapter: Manuelle Eingabe ─────────────────────────────────────


class ManualInputAdapter:
    def extract(
        self,
        source: SourceDocument,
        schema_version: str = EXTRACTION_VERSION,
        extraction_context: ExtractionContext | None = None,
    ) -> ExtractionResult:
        return ExtractionResult(
            provider="manual",
            model="human",
            prompt_version="n/a",
            schema_version=schema_version,
            fields=[],
            usage={},
        )


# ── Adapter: Strukturiertes JSON ──────────────────────────────────


class StructuredJsonAdapter:
    def extract(
        self,
        source: SourceDocument,
        schema_version: str = EXTRACTION_VERSION,
        extraction_context: ExtractionContext | None = None,
    ) -> ExtractionResult:
        fields = _mock_json_extract(source)
        return ExtractionResult(
            provider="manual",
            model="json-import",
            prompt_version="n/a",
            schema_version=schema_version,
            fields=fields,
            usage={},
        )
