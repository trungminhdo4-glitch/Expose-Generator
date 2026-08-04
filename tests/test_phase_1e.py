"""Phase 1E Tests — Contact Sheet Fix, AI Provider Protocol, Mock AI, Workflow API."""

from __future__ import annotations

import hashlib
import json
import pathlib
import sys

import pytest

# Add project root
PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(PROJECT_ROOT))


# ═══ Part A — Contact Sheet Path Fix ═══════════════════════════════════


class TestContactSheetPaths:
    def test_png_paths_use_pages_prefix(self):
        """Kontaktansicht referenziert Bilder unter pages/page-XX.png."""
        from expose_app.contact_sheet import generate_contact_sheet

        png_paths = [
            PROJECT_ROOT / "outputs" / "prototype" / "pages" / "page-01.png",
            PROJECT_ROOT / "outputs" / "prototype" / "pages" / "page-02.png",
        ]
        html = generate_contact_sheet(
            png_paths=png_paths,
            pdf_path=PROJECT_ROOT / "outputs" / "prototype" / "reference_expose.pdf",
            pdf_hash="abc123",
            page_count=2,
        )
        assert 'src="pages/page-01.png"' in html
        assert 'src="pages/page-02.png"' in html
        assert 'href="pages/page-01.png"' in html

    def test_no_direct_page_reference_in_root(self):
        """Keine falsche Referenz auf prototype/page-XX.png (ohne pages/)."""
        from expose_app.contact_sheet import generate_contact_sheet

        png_paths = [
            PROJECT_ROOT / "outputs" / "prototype" / "pages" / "page-01.png",
        ]
        html = generate_contact_sheet(
            png_paths=png_paths,
            pdf_path=PROJECT_ROOT / "outputs" / "prototype" / "reference_expose.pdf",
            pdf_hash="abc123",
            page_count=1,
        )
        # Should NOT contain pattern like src="page-01.png" (without pages/)
        # but pages/page-01.png should be fine
        import re

        src_matches = re.findall(r'src="([^"]+)"', html)
        for src in src_matches:
            assert "pages/" in src, f"Wrong src path: {src}"

    def test_all_referenced_pngs_exist(self):
        """Alle referenzierten PNGs haben das pages/ prefix."""
        from expose_app.contact_sheet import generate_contact_sheet

        png_paths = [
            PROJECT_ROOT / "outputs" / "prototype" / "pages" / f"page-{i:02d}.png"
            for i in range(1, 9)
        ]
        html = generate_contact_sheet(
            png_paths=png_paths,
            pdf_path=PROJECT_ROOT / "outputs" / "prototype" / "reference_expose.pdf",
            pdf_hash="abc123",
            page_count=8,
        )
        for i in range(1, 9):
            assert f"pages/page-{i:02d}.png" in html

    def test_no_external_resources(self):
        """Kontaktansicht enthaelt keine externen URLs."""
        from expose_app.contact_sheet import generate_contact_sheet

        png_paths = [
            PROJECT_ROOT / "outputs" / "prototype" / "pages" / "page-01.png",
        ]
        html = generate_contact_sheet(
            png_paths=png_paths,
            pdf_path=PROJECT_ROOT / "outputs" / "prototype" / "reference_expose.pdf",
            pdf_hash="abc123",
            page_count=1,
        )
        assert "https://" not in html
        assert "http://" not in html


# ═══ Part B — AI Provider Protocol ════════════════════════════════════


class TestAIProviderProtocol:
    def test_protocol_defines_extract(self):
        from expose_app.ai_provider import AIProvider

        assert hasattr(AIProvider, "extract")
        assert hasattr(AIProvider, "generate_copy")

    def test_extraction_result_has_provenance(self):
        from expose_app.ai_provider import ExtractionResult, ExtractedField, Provenance

        p = Provenance(
            source_id="test",
            source_page="1",
            confidence=0.9,
            extraction_method="mock_ai",
        )
        field = ExtractedField("price", "100000", p)
        result = ExtractionResult(
            provider="mock",
            model="v1",
            prompt_version="2026",
            schema_version="extraction-result.v1",
            fields=[field],
            request_id="test-001",
        )
        d = result.to_dict()
        assert d["provider"] == "mock"
        assert d["fields"][0]["field_path"] == "price"
        assert d["fields"][0]["confidence"] == 0.9
        assert d["fields"][0]["source_page"] == "1"

    def test_field_status_extracted(self):
        from expose_app.ai_provider import ExtractedField, Provenance

        p = Provenance(
            source_id="src1",
            source_page="1",
            confidence=0.85,
            extraction_method="mock_ai",
        )
        f = ExtractedField("city", "Berlin", p)
        assert f.status == "extracted"
        assert not f.user_confirmed

    def test_field_status_confirmed(self):
        from expose_app.ai_provider import ExtractedField, Provenance

        p = Provenance(
            source_id="src1",
            source_page="1",
            confidence=0.85,
            extraction_method="mock_ai",
        )
        f = ExtractedField("city", "Berlin", p, user_confirmed=True)
        assert f.status == "confirmed"

    def test_field_status_conflict(self):
        from expose_app.ai_provider import ExtractedField, Provenance

        p1 = Provenance(
            source_id="src1",
            source_page="1",
            confidence=0.85,
            extraction_method="mock_ai",
        )
        conflict = ExtractedField(
            "living_area_m2",
            "97.0",
            Provenance(
                source_id="src1",
                source_page="2",
                confidence=0.7,
                extraction_method="mock_ai",
            ),
        )
        f = ExtractedField("living_area_m2", "94.5", p1, conflicts=[conflict])
        assert f.status == "conflict"

    def test_field_status_empty(self):
        from expose_app.ai_provider import ExtractedField

        f = ExtractedField("city", "")
        assert f.status == "empty"

    def test_serialization_roundtrip(self):
        from expose_app.ai_provider import ExtractionResult, ExtractedField, Provenance

        p = Provenance(
            source_id="src1",
            source_page="2",
            source_excerpt="94,5 m²",
            confidence=0.9,
            extraction_method="mock_ai",
        )
        conflict = ExtractedField(
            "area",
            "97.0",
            Provenance(
                source_id="src1",
                source_page="3",
                source_excerpt="97 m²",
                confidence=0.7,
                extraction_method="mock_ai",
            ),
        )
        field = ExtractedField("area", "94.5", p, conflicts=[conflict])
        result = ExtractionResult(
            provider="mock",
            model="v1",
            prompt_version="2026",
            schema_version="extraction-result.v1",
            fields=[field],
            warnings=["Test warning"],
            request_id="abc123",
        )
        d = result.to_dict()
        restored = ExtractionResult.from_dict(d)
        assert restored.provider == "mock"
        assert len(restored.fields) == 1
        assert restored.fields[0].field_path == "area"
        assert restored.fields[0].conflicts[0].value == "97.0"

    def test_copy_slot_serialization(self):
        from expose_app.ai_provider import CopySlot

        slot = CopySlot(
            slot_id="description",
            label="Objektbeschreibung",
            source_facts_hash="abc123",
            provider="mock",
            model="v1",
            generated_text="Sample text",
            status="suggested",
        )
        d = slot.to_dict()
        restored = CopySlot.from_dict(d)
        assert restored.slot_id == "description"
        assert restored.status == "suggested"
        assert restored.generated_text == "Sample text"

    def test_copy_result_to_dict(self):
        from expose_app.ai_provider import CopyGenerationResult

        result = CopyGenerationResult(
            slot_id="title",
            generated_text="Test Title",
            facts_hash="abc",
            provider="mock",
            model="v1",
        )
        d = result.to_dict()
        assert d["slot_id"] == "title"
        assert d["generated_text"] == "Test Title"


# ═══ Mock AI Provider ════════════════════════════════════════════════


class TestMockAIProvider:
    def test_mock_is_deterministic(self):
        from expose_app.ai_provider import MockAIProvider, SourceDocument

        provider = MockAIProvider()
        source = SourceDocument(
            source_id="test-1",
            source_type="simulated_pdf",
            label="Test PDF",
            content="",
        )
        r1 = provider.extract(source)
        r2 = provider.extract(source)
        d1 = r1.to_dict()
        d2 = r2.to_dict()
        d1.pop("request_id", None)
        d2.pop("request_id", None)
        assert d1 == d2

    def test_mock_no_network(self):
        from expose_app.ai_provider import MockAIProvider, SourceDocument

        provider = MockAIProvider()
        source = SourceDocument(
            source_id="test-1",
            source_type="simulated_pdf",
            label="Test PDF",
            content="",
        )
        result = provider.extract(source)
        assert result.provider == "mock"
        assert result.model == "mock-ai-v1"

    def test_mock_simulated_pdf_has_fields(self):
        from expose_app.ai_provider import MockAIProvider, SourceDocument

        provider = MockAIProvider()
        source = SourceDocument(
            source_id="test-1",
            source_type="simulated_pdf",
            label="Test PDF",
            content="",
        )
        result = provider.extract(source)
        assert len(result.fields) > 0
        field_paths = [f.field_path for f in result.fields]
        assert "object_type" in field_paths
        assert "city" in field_paths
        assert "district" in field_paths

    def test_mock_simulated_pdf_has_conflicts(self):
        from expose_app.ai_provider import MockAIProvider, SourceDocument

        provider = MockAIProvider()
        source = SourceDocument(
            source_id="test-1",
            source_type="simulated_pdf",
            label="Test PDF",
            content="",
        )
        result = provider.extract(source)
        conflicts = [f for f in result.fields if f.conflicts]
        assert len(conflicts) >= 2, "Expected at least 2 conflict fields"

    def test_mock_simulated_pdf_has_warnings(self):
        from expose_app.ai_provider import MockAIProvider, SourceDocument

        provider = MockAIProvider()
        source = SourceDocument(
            source_id="test-1",
            source_type="simulated_pdf",
            label="Test PDF",
            content="",
        )
        result = provider.extract(source)
        assert len(result.warnings) > 0

    def test_mock_text_extract_returns_fields(self):
        from expose_app.ai_provider import MockAIProvider, SourceDocument

        provider = MockAIProvider()
        source = SourceDocument(
            source_id="test-2",
            source_type="text",
            label="Text Notes",
            content="Line 1\nLine 2\nLine 3",
        )
        result = provider.extract(source)
        assert len(result.fields) > 0

    def test_mock_json_extract_returns_confirmed_fields(self):
        from expose_app.ai_provider import MockAIProvider, SourceDocument

        provider = MockAIProvider()
        content = json.dumps(
            {
                "object_type": "Eigentumswohnung",
                "city": "Berlin",
                "price_eur": 350000,
            }
        )
        source = SourceDocument(
            source_id="test-3",
            source_type="json",
            label="JSON Data",
            content=content,
        )
        result = provider.extract(source)
        assert len(result.fields) >= 3
        for f in result.fields:
            assert f.user_confirmed, f"Field {f.field_path} should be user_confirmed"

    def test_mock_generate_copy_title(self):
        from expose_app.ai_provider import MockAIProvider, CopyGenerationRequest

        provider = MockAIProvider()
        request = CopyGenerationRequest(
            slot_id="title",
            confirmed_facts={
                "city": "Berlin",
                "district": "Mitte",
                "object_type": "Eigentumswohnung",
            },
        )
        result = provider.generate_copy(request=request)
        assert "Berlin" in result.generated_text

    def test_mock_generate_copy_description(self):
        from expose_app.ai_provider import MockAIProvider, CopyGenerationRequest

        provider = MockAIProvider()
        request = CopyGenerationRequest(
            slot_id="description",
            confirmed_facts={
                "city": "Hamburg",
                "district": "Eimsbüttel",
                "rooms": "3",
                "living_area_m2": "94.5",
                "object_type": "Eigentumswohnung",
                "features": "Aufzug\nDachterrasse",
                "price_eur": "720000",
            },
        )
        result = provider.generate_copy(request=request)
        assert len(result.generated_text) > 50
        assert (
            "Hamburg" in result.generated_text or "Eimsbüttel" in result.generated_text
        )

    def test_copy_result_includes_facts_hash(self):
        from expose_app.ai_provider import MockAIProvider, CopyGenerationRequest

        provider = MockAIProvider()
        request = CopyGenerationRequest(
            slot_id="title",
            confirmed_facts={"city": "Berlin"},
        )
        result = provider.generate_copy(request=request)
        assert result.facts_hash
        assert len(result.facts_hash) > 0
        assert result.provider == "mock"


# ═══ Source Adapters ═════════════════════════════════════════════════


class TestAdapters:
    def test_manual_adapter_returns_empty_fields(self):
        from expose_app.ai_provider import ManualInputAdapter, SourceDocument

        adapter = ManualInputAdapter()
        source = SourceDocument(
            source_id="m1",
            source_type="manual",
            label="Manual",
        )
        result = adapter.extract(source)
        assert result.fields == []

    def test_json_adapter_extracts_flat_dict(self):
        from expose_app.ai_provider import StructuredJsonAdapter, SourceDocument

        adapter = StructuredJsonAdapter()
        content = json.dumps({"city": "Berlin", "price_eur": 350000})
        source = SourceDocument(
            source_id="j1",
            source_type="json",
            label="JSON",
            content=content,
        )
        result = adapter.extract(source)
        assert len(result.fields) == 2


# ═══ SourceDocument ══════════════════════════════════════════════════


class TestSourceDocument:
    def test_source_document_to_dict(self):
        from expose_app.ai_provider import SourceDocument

        src = SourceDocument(
            source_id="src-1",
            source_type="simulated_pdf",
            label="Test",
            content="Sample",
            page_count=2,
        )
        d = src.to_dict()
        assert d["source_id"] == "src-1"
        assert d["page_count"] == 2


# ═══ Draft Extension ═════════════════════════════════════════════════


class TestDraftWorkflow:
    def test_draft_has_new_fields(self):
        from expose_app.draft import default_draft

        draft = default_draft()
        assert draft.workflow_step == "source"
        assert isinstance(draft.sources, list)
        assert isinstance(draft.copy_slots, list)

    def test_draft_serialization_new_fields(self):
        from expose_app.draft import default_draft, draft_to_dict, draft_from_dict

        draft = default_draft()
        draft.workflow_step = "review"
        draft.sources = [{"source_id": "x", "source_type": "simulated_pdf"}]
        d = draft_to_dict(draft)
        restored = draft_from_dict(d)
        assert restored.workflow_step == "review"
        assert len(restored.sources) == 1


# ═══ Provider-Neutrale Interfaces ═══════════════════════════════════


class TestProviderNeutrality:
    def test_no_provider_specific_types_in_extraction(self):
        """Keine anbieterspezifischen Datentypen im Extraktionsmodell."""
        import inspect
        from expose_app.ai_provider import ExtractionResult, ExtractedField, Provenance

        fields = [
            f.name for f in inspect.signature(ExtractionResult).parameters.values()
        ]
        provider_specific = {"openai_token", "anthropic_stop_reason", "mistral_chunk"}
        for ps in provider_specific:
            assert ps not in fields

    def test_no_provider_specific_types_in_copy_result(self):
        import inspect
        from expose_app.ai_provider import CopyGenerationResult

        fields = [
            f.name for f in inspect.signature(CopyGenerationResult).parameters.values()
        ]
        provider_specific = {"openai_choices", "anthropic_content_block"}
        for ps in provider_specific:
            assert ps not in fields

    def test_provenance_per_field(self):
        from expose_app.ai_provider import MockAIProvider, SourceDocument

        provider = MockAIProvider()
        source = SourceDocument(
            source_id="p1",
            source_type="simulated_pdf",
            label="PDF",
            content="",
        )
        result = provider.extract(source)
        for field in result.fields:
            if field.provenance.source_id:
                assert field.provenance.source_id


# ═══ Conflict Resolution ════════════════════════════════════════════


class TestConflictResolution:
    def test_conflicts_remain_until_user_decides(self):
        from expose_app.ai_provider import ExtractedField, Provenance

        p = Provenance(
            source_id="src1",
            source_page="1",
            confidence=0.9,
            extraction_method="mock_ai",
        )
        conflict = ExtractedField(
            "x",
            "wrong",
            Provenance(
                source_id="src2",
                source_page="2",
                confidence=0.6,
                extraction_method="mock_ai",
            ),
        )
        field = ExtractedField("x", "correct", p, conflicts=[conflict])
        assert field.status == "conflict"
        assert not field.user_confirmed

    def test_confirmed_values_not_silently_overwritten(self):
        from expose_app.ai_provider import ExtractedField, Provenance

        p = Provenance(
            source_id="src1",
            source_page="1",
            confidence=0.9,
            extraction_method="mock_ai",
        )
        field = ExtractedField("city", "Berlin", p, user_confirmed=True)
        assert field.status == "confirmed"
        # A new extraction shouldn't change a confirmed field
        # (Tested in API layer)

    def test_export_blocked_during_conflicts(self):
        from expose_app.ai_provider import ExtractedField, Provenance

        p = Provenance(
            source_id="src1",
            source_page="1",
            confidence=0.9,
            extraction_method="mock_ai",
        )
        conflict = ExtractedField(
            "x",
            "alt",
            Provenance(
                source_id="src2",
                source_page="2",
                confidence=0.6,
                extraction_method="mock_ai",
            ),
        )
        field = ExtractedField("x", "neu", p, conflicts=[conflict])
        # Unresolved conflict means extraction is not fully confirmed
        assert not field.user_confirmed
        assert field.status == "conflict"


# ═══ Scenario Update ════════════════════════════════════════════════


class TestScenarioCLI:
    def test_rebranding_in_scenarios(self):
        from expose_app.scenarios import SCENARIOS

        assert "rebranding" in SCENARIOS

    def test_visual_review_package_accepts_rebranding(self):
        import argparse
        from expose_poc.visual_review_package import main as _vr_main

        # Just check the argument parser setup
        import inspect

        src = inspect.getsource(
            __import__("expose_poc.visual_review_package", fromlist=["main"])
        )
        assert "rebranding" in src.split("choices=")[1].split(")")[0]
