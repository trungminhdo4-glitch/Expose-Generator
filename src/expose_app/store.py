"""Lokaler JSON-Prototypzustand mit atomischem Schreiben.

- workspace/draft.json ist die einzige Nutzer-Working-Datei.
- Das Fixture (fixtures/property_v1.json) bleibt unveraendert.
- Atomisch: erst temporaere Datei schreiben, dann os.replace.
- Reset stellt den synthetischen Ausgangszustand wieder her.
"""

from __future__ import annotations

import json
import os
import pathlib
from datetime import datetime, timezone

from expose_app.draft import (
    SCHEMA_VERSION,
    ExposeDraft,
    default_draft,
    draft_from_dict,
    draft_to_dict,
)

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
WORKSPACE_DIR = PROJECT_ROOT / "workspace"
DRAFT_PATH = WORKSPACE_DIR / "draft.json"


class StoreError(RuntimeError):
    """Nicht behebbarer Fehler beim Laden des Prototypzustands."""


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def save_draft(
    draft: ExposeDraft, draft_path: pathlib.Path | None = None
) -> pathlib.Path:
    """Atomisches Schreiben: tmp-Datei im selben Verzeichnis + os.replace."""
    target = draft_path or DRAFT_PATH
    draft.updated_at = _now_iso()
    payload = {
        "schema_version": SCHEMA_VERSION,
        "meta": {"updated_at": draft.updated_at, "source": "fixture: property_v1.json"},
        "data": draft_to_dict(draft),
    }
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(target.name + ".tmp")
    tmp.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    os.replace(tmp, target)
    return target


def load_draft(draft_path: pathlib.Path | None = None) -> ExposeDraft:
    """Draft laden; fehlende Datei liefert den deterministischen Ausgangszustand."""
    target = draft_path or DRAFT_PATH
    if not target.exists():
        return default_draft()
    try:
        payload = json.loads(target.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        raise StoreError(f"workspace/draft.json ist beschädigt: {exc}") from exc
    if "data" not in payload:
        raise StoreError("workspace/draft.json hat kein data-Objekt (falsches Schema?)")
    return draft_from_dict(payload["data"])


def reset_draft(draft_path: pathlib.Path | None = None) -> ExposeDraft:
    """Auf den synthetischen Ausgangszustand zuruecksetzen und speichern."""
    draft = default_draft()
    save_draft(draft, draft_path)
    return draft
