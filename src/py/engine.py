"""Cluster Lab engine.

Pure numpy / scikit-learn logic following notebook 07 (cells 90-153). The same
file runs in the browser (Pyodide) and under CPython for the tests. The only
entry point used by the UI is ``run(request_json) -> response_json``.
"""

from __future__ import annotations

import json


class EngineError(Exception):
    """An error the user can act on. ``code`` is stable, ``message`` is shown in the UI."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


OPS: dict = {}


def run(request_json: str) -> str:
    """Parses a request, dispatches on ``op`` and always returns a JSON object."""
    try:
        try:
            request = json.loads(request_json)
        except (TypeError, ValueError) as exc:
            raise EngineError("bad_json", f"Die Anfrage ist kein gültiges JSON: {exc}") from exc
        if not isinstance(request, dict):
            raise EngineError("bad_json", "Die Anfrage muss ein JSON-Objekt sein.")
        op = request.get("op")
        handler = OPS.get(op)
        if handler is None:
            raise EngineError("unknown_op", f"Unbekannte Operation: {op!r}")
        response = {"ok": True, "op": op, **handler(request)}
    except EngineError as exc:
        response = {"ok": False, "code": exc.code, "message": exc.message}
    except Exception as exc:  # noqa: BLE001 - the UI must always get an answer
        response = {"ok": False, "code": "internal", "message": f"{type(exc).__name__}: {exc}"}
    return json.dumps(response)
