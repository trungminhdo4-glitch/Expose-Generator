"""Premium-Layout (expose_v2): Rendering, Token, QA-Gates, Validierung.

Ein echter Playwright-Render (Session-Fixture) prueft Seitenzahl,
Ueberlauf-Gate und Autarkie; die uebrigen Tests arbeiten auf dem HTML.
"""

from __future__ import annotations

import pathlib
import re

import pytest

from expose_app.draft import (
    default_draft,
    build_property as draft_property,
    layout_for,
    render_extras_for,
)
from expose_app.validation import validate
from expose_poc.render_html import (
    DESIGN_TOKENS_V2,
    LAYOUTS,
    OBJEKT_FIGURE_MAX_DESCRIPTION,
    RenderExtras,
    render_html,
)
from expose_poc.fixture import build_property

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent
_EXTERNAL_URL_RE = re.compile(r"https?://[^\s\"']+")

EXPECTED_PREMIUM_SECTIONS = (
    "Objektüberblick",
    "Beschreibung",
    "Die Lage",
    "Im Detail",
    "Impressionen",
    "Aufteilung",
    "Energie",
    "Käuferprovision",
    "Hinweise &amp; Haftung",
    "Ihre Ansprechpartner",
)


@pytest.fixture(scope="module")
def premium_html() -> str:
    draft = default_draft()
    return render_html(
        draft_property(draft), render_extras_for(draft), layout="premium"
    )


@pytest.fixture(scope="module")
def premium_pdf(tmp_path_factory):
    from expose_poc.render_playwright import render_pdf

    draft = default_draft()
    html = render_html(
        draft_property(draft), render_extras_for(draft), layout="premium"
    )
    render_dir = PROJECT_ROOT / "outputs"
    render_dir.mkdir(parents=True, exist_ok=True)
    html_path = render_dir / "_test_premium.html"
    pdf_path = render_dir / "_test_premium.pdf"
    html_path.write_text(html, encoding="utf-8")
    render_pdf(str(html_path), str(pdf_path), full_bleed=True)
    return pdf_path


class TestPremiumHtml:
    def test_all_tokens_replaced(self, premium_html):
        assert "{{" not in premium_html

    def test_expected_sections_present(self, premium_html):
        for section in EXPECTED_PREMIUM_SECTIONS:
            assert section in premium_html, f"Abschnitt fehlt: {section}"

    def test_no_external_urls(self, premium_html):
        assert _EXTERNAL_URL_RE.findall(premium_html) == []

    def test_assets_stay_relative(self, premium_html):
        for match in re.finditer(r'(?:src|href)="([^"]+)"', premium_html):
            path = match.group(1)
            assert not path.startswith(("http://", "https://", "//", "/")), path

    def test_wordmark_strips_legal_form(self, premium_html):
        # "Muster & Partner Immobilien GmbH" -> Wortmarke ohne Rechtsform
        assert "MUSTER &amp; PARTNER IMMOBILIEN GMBH</div>" not in premium_html
        assert "MUSTER &amp; PARTNER IMMOBILIEN" in premium_html

    def test_commission_row_present(self, premium_html):
        assert "Käuferprovision" in premium_html
        assert "Provisionsfrei (fiktives Beispiel)" in premium_html

    def test_branding_overrides_ink_panel(self):
        draft = default_draft()
        extras = render_extras_for(draft)
        html = render_html(draft_property(draft), extras, layout="premium")
        assert "--ink-panel: #" in html

    def test_long_description_moves_figure_to_impressions(self):
        draft = default_draft()
        prop = draft_property(draft)
        base = render_extras_for(draft)
        long_extras = RenderExtras(
            title=base.title,
            marketing_type=base.marketing_type,
            description="Sehr lang. " * ((OBJEKT_FIGURE_MAX_DESCRIPTION // 10) + 20),
            location_description=base.location_description,
            cover_image=base.cover_image,
            gallery_images=base.gallery_images,
            floorplan_image=base.floorplan_image,
            primary_color=base.primary_color,
            secondary_color=base.secondary_color,
        )
        html = render_html(prop, long_extras, layout="premium")
        # Objektseite ohne Bild: figure-block der Seite 3 bleibt leer.
        objekt_section = html.split("Seite 3")[1].split("Seite 4")[0]
        assert '<figure class="pfig">' not in objekt_section.split("figure-block")[1].split("</div>")[0]

    def test_unknown_layout_rejected(self):
        with pytest.raises(ValueError):
            render_html(build_property(), layout="deluxe")

    def test_rental_uses_rent_labels(self):
        draft = default_draft()
        draft.marketing_type = "Miete"
        html = render_html(
            draft_property(draft), render_extras_for(draft), layout="premium"
        )
        assert "Monatsmiete" in html
        assert "zzgl. Erwerbsnebenkosten" not in html
        assert ">Provision</span>" in html

    def test_energy_label_matches_certificate_type(self):
        draft = default_draft()  # Verbrauchsausweis im Fixture
        html = render_html(
            draft_property(draft), render_extras_for(draft), layout="premium"
        )
        assert "Endenergieverbrauch" in html
        draft.energy.certificate_type = "Bedarfsausweis"
        html = render_html(
            draft_property(draft), render_extras_for(draft), layout="premium"
        )
        assert "Endenergiebedarf" in html

    def test_energy_block_contains_year(self, premium_html):
        # GEG § 87: Baujahr gehoert zu den Anzeigen-Pflichtangaben.
        energy_section = premium_html.split("Energiedaten")[1].split("Provision")[0]
        assert "Baujahr" in energy_section


class TestDesignTokensV2:
    def test_css_literals_match_tokens(self):
        css = LAYOUTS["premium"]["css"].read_text(encoding="utf-8")
        assert f"--primary: {DESIGN_TOKENS_V2['PRIMARY_COLOR']}" in css
        assert f"--secondary: {DESIGN_TOKENS_V2['SECONDARY_COLOR']}" in css
        assert f"--paper: {DESIGN_TOKENS_V2['PAPER_COLOR']}" in css
        assert f"--ink: {DESIGN_TOKENS_V2['INK_COLOR']}" in css
        assert f"--muted: {DESIGN_TOKENS_V2['MUTED_COLOR']}" in css
        assert f"--line: {DESIGN_TOKENS_V2['LINE_COLOR']}" in css
        assert DESIGN_TOKENS_V2["FONT_DISPLAY"] in css
        assert DESIGN_TOKENS_V2["FONT_BODY"] in css
        assert f"font-size: {DESIGN_TOKENS_V2['FONT_BODY_SIZE']}" in css
        assert (
            f"padding: {DESIGN_TOKENS_V2['PAGE_PADDING_TOP']} "
            f"{DESIGN_TOKENS_V2['PAGE_PADDING_SIDE']}" in css
        )


class TestDraftLayout:
    def test_default_layout_is_premium(self):
        assert layout_for(default_draft()) == "premium"

    def test_unknown_layout_falls_back(self):
        draft = default_draft()
        draft.branding.layout = "kaputt"
        assert layout_for(draft) == "premium"

    def test_classic_layout_selectable(self):
        draft = default_draft()
        draft.branding.layout = "classic"
        assert layout_for(draft) == "classic"
        html = render_html(
            draft_property(draft), render_extras_for(draft), layout="classic"
        )
        assert 'class="page cover"' in html  # v1-Markup


class TestPremiumValidation:
    def test_default_draft_clean(self):
        issues = validate(default_draft())
        assert [i for i in issues if i.level == "error"] == []

    def test_tonality_linter_flags_phrases(self):
        draft = default_draft()
        draft.description = "Ein Juwel — wohnen wie im Traum!"
        codes = {i.code for i in validate(draft)}
        assert "tonality_phrase" in codes

    def test_commission_vat_hint(self):
        draft = default_draft()
        draft.commission = "3,57 %"
        codes = {i.code for i in validate(draft)}
        assert "commission_vat_hint" in codes

    def test_commission_empty_warns(self):
        draft = default_draft()
        draft.commission = ""
        codes = {i.code for i in validate(draft)}
        assert "commission_missing" in codes

    def test_long_description_warns(self):
        draft = default_draft()
        draft.description = "Solide Ausstattung im Objekt. " * 100  # ~3000 Zeichen
        codes = {i.code for i in validate(draft)}
        assert "description_overflow_risk" in codes


class TestPremiumPdf:
    def test_page_count(self, premium_pdf):
        from pypdf import PdfReader

        assert len(PdfReader(str(premium_pdf)).pages) == 10

    def test_pages_have_content(self, premium_pdf):
        from pypdf import PdfReader

        reader = PdfReader(str(premium_pdf))
        for index, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            has_images = bool(page.images)
            assert text or has_images, f"Seite {index} ist leer"

    def test_overflow_gate_raises(self, tmp_path):
        from expose_poc.render_playwright import PageOverflowError, render_pdf

        draft = default_draft()
        prop = draft_property(draft)
        base = render_extras_for(draft)
        monster = RenderExtras(
            title=base.title,
            marketing_type=base.marketing_type,
            description="Absatz mit sehr viel Text, der die feste Seite sprengt. "
            * 200,
            location_description=base.location_description,
            cover_image=base.cover_image,
            gallery_images=base.gallery_images,
            floorplan_image=base.floorplan_image,
            primary_color=base.primary_color,
            secondary_color=base.secondary_color,
        )
        html = render_html(prop, monster, layout="premium")
        render_dir = PROJECT_ROOT / "outputs"
        html_path = render_dir / "_test_premium_overflow.html"
        html_path.write_text(html, encoding="utf-8")
        with pytest.raises(PageOverflowError):
            render_pdf(
                str(html_path),
                str(tmp_path / "overflow.pdf"),
                full_bleed=True,
            )
