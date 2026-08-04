"""Lokaler Start des Exposé-Prototyps.

Syntax:
  .\\.venv\\Scripts\\python.exe run_app.py [--port 8765]
  .\\.venv\\Scripts\\python.exe run_app.py --test-session test-001 --scenario apartment

Danach: http://127.0.0.1:8765
"""

from __future__ import annotations

import argparse
import os
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "src"))

import uvicorn  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Exposé-Prototyp lokal starten")
    parser.add_argument(
        "--port", type=int, default=8765, help="Lokaler Port (Default 8765)"
    )
    parser.add_argument(
        "--test-session",
        type=str,
        default=None,
        metavar="SESSION_ID",
        help="Testsession-ID (z. B. test-001) — aktiviert Session-Isolation",
    )
    parser.add_argument(
        "--scenario",
        type=str,
        default=None,
        choices=("apartment", "house", "rental", "rebranding"),
        help="Synthetisches Testszenario (nur mit --test-session)",
    )
    args = parser.parse_args()

    if args.scenario and not args.test_session:
        parser.error("--scenario erfordert --test-session")

    if args.test_session:
        from expose_app.session import SessionError, SessionLocked, init_session

        try:
            session = init_session(args.test_session, args.scenario)
            print(
                f"[session] {session.session_id} initialisiert "
                f"({session.scenario_id or 'kein Szenario'})"
            )
            print(f"[session] Verzeichnis: {session.dir}")
        except (SessionError, SessionLocked) as exc:
            print(f"FEHLER: {exc}", file=sys.stderr)
            return 1

        os.environ["EXPOSE_TEST_SESSION"] = args.test_session

    uvicorn.run(
        "expose_app.app:app", host="127.0.0.1", port=args.port, log_level="info"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
