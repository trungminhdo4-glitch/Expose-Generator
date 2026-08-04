"""Testsession-Isolation: getrennte Workspaces fuer Maklertests.

Struktur:
  workspace/
    sessions/
      test-001/
        draft.json        ← atomischer Arbeitsstand
        result.json       ← maschinenlesbarer Beobachtungsbogen
        scenario.json     ← Szenario-Doku
        start_time.txt    ← ISO-Startzeit
        finish_time.txt   ← ISO-Abschlusszeit
        latest.pdf        ← letzter erfolgreicher Export

Keine Datenbank. Keine personenbezogenen Daten im Ordnernamen.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import pathlib
import shutil
import time
from dataclasses import dataclass
from typing import Any

from expose_app.draft import ExposeDraft, default_draft, draft_from_dict, draft_to_dict
from expose_app.store import WORKSPACE_DIR

SESSIONS_DIR = WORKSPACE_DIR / "sessions"
LOCK_SUFFIX = ".lock"

SCHEMA_VERSION = "expose-session.v1"


class SessionError(RuntimeError):
    """Fehler beim Session-Management."""


class SessionLocked(SessionError):
    """Session ist bereits belegt."""


@dataclass
class TestSession:
    session_id: str
    dir: pathlib.Path
    scenario_id: str | None = None

    @property
    def draft_path(self) -> pathlib.Path:
        return self.dir / "draft.json"

    @property
    def result_path(self) -> pathlib.Path:
        return self.dir / "result.json"

    @property
    def pdf_path(self) -> pathlib.Path:
        return self.dir / "latest.pdf"

    @property
    def lock_path(self) -> pathlib.Path:
        return self.dir / (self.session_id + LOCK_SUFFIX)

    @property
    def start_time_path(self) -> pathlib.Path:
        return self.dir / "start_time.txt"

    @property
    def finish_time_path(self) -> pathlib.Path:
        return self.dir / "finish_time.txt"

    @property
    def scenario_path(self) -> pathlib.Path:
        return self.dir / "scenario.json"


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _atomic_write(path: pathlib.Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    os.replace(tmp, path)


def _atomic_write_json(path: pathlib.Path, data: dict) -> None:
    _atomic_write(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def session_exists(session_id: str) -> bool:
    return (SESSIONS_DIR / session_id).is_dir()


def list_sessions() -> list[str]:
    if not SESSIONS_DIR.is_dir():
        return []
    return sorted(d.name for d in SESSIONS_DIR.iterdir() if d.is_dir())


def acquire_lock(session: TestSession) -> bool:
    """Lock fuer eine Session anlegen (Datei-basiert, kein OS-Lock).

    Schreibt PID + Zeitstempel; existierende Lock-Datei -> SessionLocked.
    """
    if session.lock_path.exists():
        existing = session.lock_path.read_text(encoding="utf-8").strip()
        raise SessionLocked(
            f"Session {session.session_id} ist bereits belegt (Lock-Inhalt: {existing})"
        )
    _atomic_write(session.lock_path, f"pid={os.getpid()} time={_now_iso()}")
    return True


def release_lock(session: TestSession) -> bool:
    try:
        session.lock_path.unlink(missing_ok=True)
    except OSError:
        return False
    return True


def load_scenario(scenario_id: str) -> dict[str, Any]:
    from expose_app.scenarios import SCENARIOS

    if scenario_id not in SCENARIOS:
        raise SessionError(
            f"Unbekanntes Szenario {scenario_id!r}. Verfügbar: {list(SCENARIOS.keys())}"
        )
    return SCENARIOS[scenario_id]


def init_session(session_id: str, scenario_id: str | None = None) -> TestSession:
    """Neue Testsession anlegen.

    - Verzeichnis workspace/sessions/<session_id>/
    - Szenario-Daten ablegen (wenn scenario_id angegeben)
    - Startzeit dokumentieren
    - Initialen Draft als draft.json schreiben
    - Lock anlegen
    """
    if session_exists(session_id):
        raise SessionError(
            f"Session {session_id!r} existiert bereits. "
            f"Wähle eine neue ID oder lösche die alte Session manuell."
        )
    session = TestSession(
        session_id=session_id,
        dir=SESSIONS_DIR / session_id,
        scenario_id=scenario_id,
    )
    session.dir.mkdir(parents=True, exist_ok=True)

    _atomic_write(session.start_time_path, _now_iso())

    if scenario_id:
        scenario = load_scenario(scenario_id)
        _atomic_write_json(session.scenario_path, scenario)
        draft = scenario_to_draft(scenario)
    else:
        draft = default_draft()

    _save_draft(session, draft)
    acquire_lock(session)
    return session


def scenario_to_draft(scenario: dict[str, Any]) -> ExposeDraft:
    """Szenario-Daten in einen ExposeDraft ueberfuehren."""
    data = scenario.get("data", scenario)
    draft = default_draft()
    scalars = {
        "object_type",
        "marketing_type",
        "title",
        "street",
        "zip_code",
        "city",
        "district",
        "price_eur",
        "living_area_m2",
        "rooms",
        "year_built",
        "floor",
        "condition",
        "description",
        "location_description",
    }
    for key, value in data.items():
        if key in scalars and value is not None:
            setattr(draft, key, value)
    if "features" in data and isinstance(data["features"], list):
        draft.features = data["features"]
    if "energy" in data and isinstance(data["energy"], dict):
        for key, value in data["energy"].items():
            if hasattr(draft.energy, key) and value is not None:
                setattr(draft.energy, key, value)
    if "contact" in data and isinstance(data["contact"], dict):
        for key, value in data["contact"].items():
            if hasattr(draft.contact, key) and value is not None:
                setattr(draft.contact, key, value)
    if "media" in data and isinstance(data["media"], list):
        from expose_app.draft import MediaItem

        draft.media = [MediaItem(**item) for item in data["media"]]
    return draft


def _save_draft(session: TestSession, draft: ExposeDraft) -> None:
    """Atomisches Speichern des Session-Drafts."""
    from expose_app.draft import SCHEMA_VERSION as DRAFT_SCHEMA

    draft.updated_at = _now_iso()
    payload = {
        "schema_version": DRAFT_SCHEMA,
        "meta": {
            "updated_at": draft.updated_at,
            "session_id": session.session_id,
            "scenario_id": session.scenario_id,
        },
        "data": draft_to_dict(draft),
    }
    _atomic_write_json(session.draft_path, payload)


def load_session_draft(session: TestSession) -> ExposeDraft:
    if not session.draft_path.exists():
        return default_draft()
    payload = json.loads(session.draft_path.read_text(encoding="utf-8"))
    if "data" not in payload:
        raise SessionError("Session-Draft hat kein data-Objekt")
    return draft_from_dict(payload["data"])


def save_session_draft(session: TestSession, draft: ExposeDraft) -> None:
    _save_draft(session, draft)


def reset_session_draft(session: TestSession) -> ExposeDraft:
    if session.scenario_id and session.scenario_path.exists():
        scenario = json.loads(session.scenario_path.read_text(encoding="utf-8"))
        draft = scenario_to_draft(scenario)
    else:
        draft = default_draft()
    _save_draft(session, draft)
    return draft


def finish_session(session: TestSession, result: dict[str, Any]) -> pathlib.Path:
    """Session abschliessen: Ergebnis speichern, Lock freigeben."""
    result_payload = {
        "schema_version": SCHEMA_VERSION,
        "session_id": session.session_id,
        "scenario_id": session.scenario_id,
        "start_time": session.start_time_path.read_text(encoding="utf-8").strip()
        if session.start_time_path.exists()
        else None,
        "finish_time": _now_iso(),
        "data": result,
    }
    _atomic_write_json(session.result_path, result_payload)
    _atomic_write(session.finish_time_path, _now_iso())
    release_lock(session)
    return session.result_path


def finish_session_simple(session: TestSession) -> pathlib.Path:
    """Stumm abschliessen (ohne Ergebnisdaten)."""
    return finish_session(session, {"status": "completed"})


def export_session_result(session: TestSession) -> dict[str, Any] | None:
    if not session.result_path.exists():
        return None
    return json.loads(session.result_path.read_text(encoding="utf-8"))


def compute_pdf_hash(pdf_path: pathlib.Path) -> str:
    return hashlib.sha256(pdf_path.read_bytes()).hexdigest()
