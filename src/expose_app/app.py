"""Lokale FastAPI-Schicht fuer den Exposé-Prototyp.

- Duerre HTTP-Schicht: Formular + Vorschau + Export.
- Vorschau (/preview/expose.html) und PDF-Export verwenden dieselbe
  gerenderte HTML-Quelle (expose_poc.render_html mit RenderExtras).
- Browser (Playwright) startet ausschliesslich beim Export.
- Keine Auth, keine DB, keine externen Ressourcen.
- Session-Isolation ueber Umgebungsvariable EXPOSE_TEST_SESSION.
"""

from __future__ import annotations

import logging
import os
import pathlib
import shutil
from datetime import datetime

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from expose_app import draft as draft_mod
from expose_app.draft import ExposeDraft, draft_from_dict, draft_to_dict
from expose_app.store import (
    DRAFT_PATH,
    StoreError,
    load_draft,
    reset_draft,
    save_draft,
)
from expose_app.validation import has_blocking_errors, validate

logger = logging.getLogger("expose_app")

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
TEMPLATES_DIR = PROJECT_ROOT / "templates"
STATIC_DIR = PROJECT_ROOT / "static"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "prototype"
EXPORT_HTML = PROJECT_ROOT / "outputs" / "expose_latest.html"

COLOR_SCHEMES = {
    "marin-gold": {
        "name": "Marine & Gold",
        "primary_color": "#1F4E5F",
        "secondary_color": "#C8A165",
    },
    "gruen-sand": {
        "name": "Waldgrün & Sand",
        "primary_color": "#3A5A40",
        "secondary_color": "#D9A05B",
    },
}

app = FastAPI(title="Exposé Generator — lokaler Prototyp")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.mount("/files", StaticFiles(directory=str(OUTPUT_DIR)), name="files")


def _active_session_id() -> str | None:
    return os.environ.get("EXPOSE_TEST_SESSION")


def _get_session():
    sid = _active_session_id()
    if sid:
        from expose_app.session import TestSession, SESSIONS_DIR

        return TestSession(session_id=sid, dir=SESSIONS_DIR / sid)
    return None


def _load_draft_session_aware():
    session = _get_session()
    if session:
        from expose_app.session import load_session_draft

        return load_session_draft(session)
    return load_draft()


def _save_draft_session_aware(draft: ExposeDraft):
    session = _get_session()
    if session:
        from expose_app.session import save_session_draft

        save_session_draft(session, draft)
        draft.updated_at = draft.updated_at
    else:
        save_draft(draft)
    return draft


def _reset_draft_session_aware():
    session = _get_session()
    if session:
        from expose_app.session import reset_session_draft

        return reset_session_draft(session)
    return reset_draft()


class StateBody(BaseModel):
    draft: dict


def _issues_payload(draft: ExposeDraft) -> list[dict]:
    return [vars(issue) for issue in validate(draft)]


def _state_payload(draft: ExposeDraft) -> dict:
    session = _get_session()
    extra: dict = {}
    if session:
        extra["session_id"] = session.session_id
        extra["scenario_id"] = session.scenario_id
    return {
        "draft": draft_to_dict(draft),
        "issues": _issues_payload(draft),
        "available_images": list(draft_mod.available_images()),
        "color_schemes": COLOR_SCHEMES,
        "constants": {
            "energy_classes": list(draft_mod.ENERGY_CLASSES),
            "marketing_types": list(draft_mod.MARKETING_TYPES),
            "object_types": list(draft_mod.OBJECT_TYPES),
            "energy_types": list(draft_mod.ENERGY_TYPES),
            "conditions": list(draft_mod.VALID_CONDITIONS),
        },
        **extra,
    }


def _current_html(draft: ExposeDraft) -> str:
    from expose_poc.render_html import render_html

    prop = draft_mod.build_property(draft)
    return render_html(
        prop, draft_mod.render_extras_for(draft), layout=draft_mod.layout_for(draft)
    )


def _run_export(draft: ExposeDraft) -> dict:
    from expose_poc.render_html import LAYOUTS as RENDER_LAYOUTS
    from expose_poc.render_playwright import render_pdf

    session = _get_session()
    if session:
        out_dir = session.dir
        out_dir.mkdir(parents=True, exist_ok=True)
        export_html = out_dir / "expose_latest.html"
        latest_pdf = out_dir / "latest.pdf"
    else:
        out_dir = OUTPUT_DIR
        export_html = EXPORT_HTML
        latest_pdf = out_dir / "expose_latest.pdf"

    out_dir.mkdir(parents=True, exist_ok=True)
    html = _current_html(draft)
    export_html.parent.mkdir(parents=True, exist_ok=True)
    export_html.write_text(html, encoding="utf-8")
    layout = draft_mod.layout_for(draft)
    timing = render_pdf(
        str(export_html),
        str(latest_pdf),
        full_bleed=RENDER_LAYOUTS[layout]["full_bleed"],
    )

    timestamp = None
    if not session:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        shutil.copy2(latest_pdf, out_dir / f"expose_{timestamp}.pdf")
        shutil.copy2(export_html, out_dir / f"expose_{timestamp}.html")

    from expose_app.session import compute_pdf_hash

    if session:
        pdf_url = None
    else:
        pdf_url = "/files/prototype/expose_latest.pdf"
    return {
        "ok": True,
        "pdf_url": pdf_url,
        "pdf_hash": compute_pdf_hash(latest_pdf),
        "pdf_name": f"expose_{timestamp}.pdf" if not session else None,
        "timing": timing,
    }


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(
        request, "app.html", {"app_version": draft_mod.SCHEMA_VERSION}
    )


@app.get("/api/state")
def api_state():
    try:
        draft = _load_draft_session_aware()
    except StoreError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    return _state_payload(draft)


@app.put("/api/state")
def api_save(body: StateBody):
    try:
        draft = draft_from_dict(body.draft)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    _save_draft_session_aware(draft)
    return {"ok": True, "saved_at": draft.updated_at, "issues": _issues_payload(draft)}


@app.post("/api/reset")
def api_reset():
    draft = _reset_draft_session_aware()
    return {"ok": True, "state": _state_payload(draft)}


@app.get("/preview/expose.html", response_class=HTMLResponse)
def preview():
    draft = _load_draft_session_aware()
    return _current_html(draft)


@app.post("/api/export")
def api_export():
    draft = _load_draft_session_aware()
    issues = validate(draft)
    if has_blocking_errors(issues):
        return JSONResponse(
            status_code=422,
            content={"ok": False, "issues": [vars(i) for i in issues]},
        )
    try:
        return _run_export(draft)
    except Exception as exc:
        from expose_poc.render_playwright import PageOverflowError

        if isinstance(exc, PageOverflowError):
            return JSONResponse(
                status_code=422,
                content={
                    "ok": False,
                    "issues": [
                        {
                            "level": "error",
                            "field": "description",
                            "message": str(exc),
                            "code": "page_overflow",
                        }
                    ],
                },
            )
        logger.exception("Export fehlgeschlagen")
        raise HTTPException(
            status_code=500, detail=f"PDF-Erzeugung fehlgeschlagen: {exc}"
        ) from exc


@app.get("/api/latest-pdf")
def api_latest_pdf():
    session = _get_session()
    if session:
        latest = session.dir / "latest.pdf"
    else:
        latest = OUTPUT_DIR / "expose_latest.pdf"
    if not latest.exists():
        return {"ok": False, "pdf_url": None}
    return {
        "ok": True,
        "pdf_url": "/files/prototype/expose_latest.pdf",
        "modified": latest.stat().st_mtime,
    }


# ── Phase 1E Workflow-Routen ──────────────────────────────────────


class SourceSelectBody(BaseModel):
    source_type: str  # "manual", "text", "json", "simulated_pdf"
    label: str = ""
    content: str = ""


class FieldConfirmBody(BaseModel):
    field_path: str
    selected_value: str


class CopyGenerateBody(BaseModel):
    slot_id: str


class CopyConfirmBody(BaseModel):
    slot_id: str
    edited_text: str | None = None


@app.post("/api/source/select")
def api_source_select(body: SourceSelectBody):
    draft = _load_draft_session_aware()
    source_id = f"src-{body.source_type}-{len(draft.sources) + 1}"
    source = {
        "source_id": source_id,
        "source_type": body.source_type,
        "label": body.label or body.source_type,
        "content": body.content,
    }
    draft.sources.append(source)
    draft.workflow_step = "review"
    _save_draft_session_aware(draft)
    return {"ok": True, "source": source, "workflow_step": draft.workflow_step}


@app.post("/api/source/extract")
def api_source_extract(body: SourceSelectBody):
    from expose_app.ai_provider import (
        MockAIProvider,
        SourceDocument,
    )

    draft = _load_draft_session_aware()
    provider = MockAIProvider()
    source = SourceDocument(
        source_id=f"src-{body.source_type}-{len(draft.sources) + 1}",
        source_type=body.source_type,
        label=body.label or body.source_type,
        content=body.content,
    )
    result = provider.extract(source)
    draft.sources.append(source.to_dict())
    draft.extraction = result.to_dict()
    draft.workflow_step = "review"
    _save_draft_session_aware(draft)
    return {
        "ok": True,
        "extraction": draft.extraction,
        "workflow_step": draft.workflow_step,
    }


@app.post("/api/field/confirm")
def api_field_confirm(body: FieldConfirmBody):
    draft = _load_draft_session_aware()
    if not draft.extraction or "fields" not in draft.extraction:
        raise HTTPException(status_code=400, detail="Keine Extraktionsdaten vorhanden")
    for field_data in draft.extraction["fields"]:
        if field_data["field_path"] == body.field_path:
            if body.selected_value:
                field_data["value"] = body.selected_value
            field_data["user_confirmed"] = True
            field_data["conflicts"] = []
            break
    _save_draft_session_aware(draft)
    _apply_extraction_to_draft(draft)
    return {"ok": True, "extraction": draft.extraction, "draft": draft_to_dict(draft)}


def _apply_extraction_to_draft(draft: ExposeDraft):
    """Bestatigte Extraktionswerte in Draft-Felder uebernehmen."""
    if not draft.extraction or "fields" not in draft.extraction:
        return
    field_map = {}
    for f in draft.extraction["fields"]:
        if f.get("user_confirmed"):
            field_map[f["field_path"]] = f["value"]
    for path, value in field_map.items():
        if path == "object_type" and value:
            draft.object_type = value
        elif path == "marketing_type" and value:
            draft.marketing_type = value
        elif path == "street" and value:
            draft.street = value
        elif path == "zip_code" and value:
            draft.zip_code = value
        elif path == "city" and value:
            draft.city = value
        elif path == "district" and value:
            draft.district = value
        elif path == "price_eur" and value:
            try:
                draft.price_eur = int(float(value))
            except (ValueError, TypeError):
                pass
        elif path == "living_area_m2" and value:
            try:
                draft.living_area_m2 = float(value)
            except (ValueError, TypeError):
                pass
        elif path == "rooms" and value:
            try:
                draft.rooms = int(float(value))
            except (ValueError, TypeError):
                pass
        elif path == "features" and value:
            draft.features = [f.strip() for f in value.split("\n") if f.strip()]
        elif path == "energy.class" and value:
            draft.energy.energy_class = value
        elif path == "energy.demand" and value:
            try:
                draft.energy.final_energy_demand_kwh_m2a = float(value)
            except (ValueError, TypeError):
                pass
        elif path == "energy.carrier" and value:
            draft.energy.energy_carrier = value


@app.post("/api/copy/generate")
def api_copy_generate(body: CopyGenerateBody):
    from expose_app.ai_provider import (
        MockAIProvider,
        CopyGenerationRequest,
        MOCK_SLOT_LABELS,
    )

    draft = _load_draft_session_aware()
    provider = MockAIProvider()
    facts = _collect_confirmed_facts(draft)
    request = CopyGenerationRequest(slot_id=body.slot_id, confirmed_facts=facts)
    result = provider.generate_copy(draft=facts, request=request)

    slot_data = {
        "slot_id": result.slot_id,
        "label": MOCK_SLOT_LABELS.get(result.slot_id, result.slot_id),
        "source_facts_hash": result.facts_hash,
        "provider": result.provider,
        "model": result.model,
        "prompt_version": result.prompt_version,
        "generated_text": result.generated_text,
        "user_edited_text": "",
        "status": "suggested",
        "confirmed_by_user": False,
    }
    existing = [s for s in draft.copy_slots if s.get("slot_id") == body.slot_id]
    if existing:
        for key, val in slot_data.items():
            existing[0][key] = val
    else:
        draft.copy_slots.append(slot_data)
    _save_draft_session_aware(draft)
    return {"ok": True, "copy_slots": draft.copy_slots}


@app.post("/api/copy/confirm")
def api_copy_confirm(body: CopyConfirmBody):
    draft = _load_draft_session_aware()
    for slot in draft.copy_slots:
        if slot.get("slot_id") == body.slot_id:
            if body.edited_text is not None:
                slot["user_edited_text"] = body.edited_text
            slot["status"] = "confirmed"
            slot["confirmed_by_user"] = True
            text_to_apply = (
                body.edited_text if body.edited_text else slot.get("generated_text", "")
            )
            _apply_copy_to_draft(draft, body.slot_id, text_to_apply)
            break
    _save_draft_session_aware(draft)
    return {"ok": True, "copy_slots": draft.copy_slots, "draft": draft_to_dict(draft)}


@app.post("/api/copy/reject")
def api_copy_reject(body: CopyConfirmBody):
    draft = _load_draft_session_aware()
    for slot in draft.copy_slots:
        if slot.get("slot_id") == body.slot_id:
            slot["status"] = "rejected"
            slot["confirmed_by_user"] = False
            slot["generated_text"] = ""
            break
    _save_draft_session_aware(draft)
    return {"ok": True, "copy_slots": draft.copy_slots}


def _collect_confirmed_facts(draft: ExposeDraft) -> dict:
    facts: dict = {
        "data": {
            "object_type": draft.object_type,
            "marketing_type": draft.marketing_type,
            "title": draft.title,
            "street": draft.street,
            "zip_code": draft.zip_code,
            "city": draft.city,
            "district": draft.district,
            "price_eur": draft.price_eur,
            "living_area_m2": draft.living_area_m2,
            "rooms": draft.rooms,
            "year_built": draft.year_built,
            "floor": draft.floor,
            "condition": draft.condition,
            "features": "\n".join(draft.features),
        }
    }
    if draft.extraction:
        for f in draft.extraction.get("fields", []):
            if f.get("user_confirmed"):
                facts[f"confirmed_{f['field_path']}"] = f.get("value", "")
    return facts


def _apply_copy_to_draft(draft: ExposeDraft, slot_id: str, text: str):
    if slot_id == "title":
        draft.title = text
    elif slot_id == "short_description":
        pass
    elif slot_id == "description":
        draft.description = text
    elif slot_id == "location":
        draft.location_description = text
    elif slot_id == "features_text":
        draft.features = [f.strip("- ") for f in text.split("\n") if f.strip()]
    elif slot_id == "closing":
        pass
