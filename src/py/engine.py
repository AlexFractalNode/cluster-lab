"""Cluster Lab engine.

Pure numpy / scikit-learn logic following notebook 07 (cells 90-153). The same
file runs in the browser (Pyodide) and under CPython for the tests. The only
entry point used by the UI is ``run(request_json) -> response_json``.
"""

from __future__ import annotations

import json
import time
from functools import lru_cache

import numpy as np
from sklearn.cluster import KMeans
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import Pipeline


class EngineError(Exception):
    """An error the user can act on. ``code`` is stable, ``message`` is shown in the UI."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# --------------------------------------------------------------------------- shared


def _int_param(request: dict, name: str, lo: int, hi: int) -> int:
    value = request.get(name)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value != int(value):
        raise EngineError("bad_param", f"{name} muss eine ganze Zahl sein (erhalten: {value!r}).")
    value = int(value)
    if not lo <= value <= hi:
        raise EngineError("bad_param", f"{name} muss zwischen {lo} und {hi} liegen (erhalten: {value}).")
    return value


def _log_reg(max_iter: int | None = 5000) -> OneVsRestClassifier:
    """The notebook's classifier; ``max_iter=None`` keeps scikit-learn's default (cell 118)."""
    kwargs = {"solver": "lbfgs", "random_state": 42}
    if max_iter is not None:
        kwargs["max_iter"] = max_iter
    return OneVsRestClassifier(LogisticRegression(**kwargs))


@lru_cache(maxsize=1)
def load_split():
    """Digits split exactly as in notebook cell 98."""
    X_digits, y_digits = load_digits(return_X_y=True)
    return train_test_split(X_digits, y_digits, random_state=42)


def _floats(values, digits: int = 4) -> list:
    return [round(float(v), digits) for v in values]


# --------------------------------------------------------------------------- block 1


PREPROCESS_CODE = """from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.cluster import KMeans
from sklearn.linear_model import LogisticRegression
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import Pipeline

X_digits, y_digits = load_digits(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X_digits, y_digits, random_state=42)

log_reg = OneVsRestClassifier(
    LogisticRegression(solver="lbfgs", max_iter=5000, random_state=42)
)
log_reg.fit(X_train, y_train)
baseline_accuracy = log_reg.score(X_test, y_test)

pipeline = Pipeline([
    ("kmeans", KMeans(n_clusters={k}, random_state=42, n_init="auto")),
    ("log_reg", OneVsRestClassifier(
        LogisticRegression(solver="lbfgs", max_iter=5000, random_state=42)
    )),
])
pipeline.fit(X_train, y_train)
pipeline_accuracy = pipeline.score(X_test, y_test)
1 - (1 - pipeline_accuracy) / (1 - baseline_accuracy)"""


@lru_cache(maxsize=1)
def _baseline_accuracy() -> float:
    X_train, X_test, y_train, y_test = load_split()
    return float(_log_reg().fit(X_train, y_train).score(X_test, y_test))


@lru_cache(maxsize=16)
def _pipeline(k: int) -> Pipeline:
    X_train, _, y_train, _ = load_split()
    pipeline = Pipeline([
        ("kmeans", KMeans(n_clusters=k, random_state=42, n_init="auto")),
        ("log_reg", _log_reg()),
    ])
    return pipeline.fit(X_train, y_train)


def op_preprocess(request: dict) -> dict:
    k = _int_param(request, "k", 2, 99)
    _, X_test, _, y_test = load_split()
    baseline = _baseline_accuracy()
    pipeline = _pipeline(k)
    accuracy = float(pipeline.score(X_test, y_test))
    image = X_test[0]
    distances = pipeline.named_steps["kmeans"].transform(image.reshape(1, -1))[0]
    return {
        "k": k,
        "baseline_accuracy": baseline,
        "pipeline_accuracy": accuracy,
        "error_reduction": 1 - (1 - accuracy) / (1 - baseline),
        "example": {"image": _floats(image, 1), "label": int(y_test[0]), "distances": _floats(distances, 3)},
        "code": PREPROCESS_CODE.format(k=k),
    }


OPS: dict = {"preprocess": op_preprocess}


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
        started = time.perf_counter()
        response = {"ok": True, "op": op, **handler(request)}
        response["elapsed_ms"] = round((time.perf_counter() - started) * 1000)
    except EngineError as exc:
        response = {"ok": False, "code": exc.code, "message": exc.message}
    except Exception as exc:  # noqa: BLE001 - the UI must always get an answer
        response = {"ok": False, "code": "internal", "message": f"{type(exc).__name__}: {exc}"}
    return json.dumps(response)
