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


# --------------------------------------------------------------------------- block 2

STAGES = ("random", "representatives", "full", "partial")
N_LABELED = 50

SEMI_CODE_SETUP = """from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.cluster import KMeans
from sklearn.linear_model import LogisticRegression
from sklearn.multiclass import OneVsRestClassifier
import numpy as np

X_digits, y_digits = load_digits(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X_digits, y_digits, random_state=42)
"""

SEMI_CODE_CLUSTER = """
k = 50
kmeans = KMeans(n_clusters=k, random_state=42, n_init="auto")
X_digits_dist = kmeans.fit_transform(X_train)
representative_digit_idx = np.argmin(X_digits_dist, axis=0)
X_representative_digits = X_train[representative_digit_idx]
# A human labels these 50 images; the lab takes the true labels.
y_representative_digits = y_train[representative_digit_idx]
"""

SEMI_CODE = {
    "random": SEMI_CODE_SETUP + """
n_labeled = 50
log_reg = OneVsRestClassifier(
    LogisticRegression(solver="lbfgs", random_state=42))
log_reg.fit(X_train[:n_labeled], y_train[:n_labeled])
log_reg.score(X_test, y_test)""",
    "representatives": SEMI_CODE_SETUP + SEMI_CODE_CLUSTER + """
log_reg = OneVsRestClassifier(
    LogisticRegression(solver="lbfgs", max_iter=5000, random_state=42))
log_reg.fit(X_representative_digits, y_representative_digits)
log_reg.score(X_test, y_test)""",
    "full": SEMI_CODE_SETUP + SEMI_CODE_CLUSTER + """
y_train_propagated = np.empty(len(X_train), dtype=np.int32)
for i in range(k):
    y_train_propagated[kmeans.labels_ == i] = y_representative_digits[i]

log_reg = OneVsRestClassifier(
    LogisticRegression(solver="lbfgs", max_iter=5000, random_state=42))
log_reg.fit(X_train, y_train_propagated)
log_reg.score(X_test, y_test)""",
    "partial": SEMI_CODE_SETUP + SEMI_CODE_CLUSTER + """
y_train_propagated = np.empty(len(X_train), dtype=np.int32)
for i in range(k):
    y_train_propagated[kmeans.labels_ == i] = y_representative_digits[i]

percentile_closest = {pct}
X_cluster_dist = X_digits_dist[np.arange(len(X_train)), kmeans.labels_]
for i in range(k):
    in_cluster = (kmeans.labels_ == i)
    cluster_dist = X_cluster_dist[in_cluster]
    cutoff_distance = np.percentile(cluster_dist, percentile_closest)
    above_cutoff = (X_cluster_dist > cutoff_distance)
    X_cluster_dist[in_cluster & above_cutoff] = -1

partially_propagated = (X_cluster_dist != -1)
X_train_partially_propagated = X_train[partially_propagated]
y_train_partially_propagated = y_train_propagated[partially_propagated]

log_reg = OneVsRestClassifier(
    LogisticRegression(solver="lbfgs", max_iter=5000, random_state=42))
log_reg.fit(X_train_partially_propagated, y_train_partially_propagated)
log_reg.score(X_test, y_test)
np.mean(y_train_partially_propagated == y_train[partially_propagated])""",
}


@lru_cache(maxsize=1)
def _semi_kmeans():
    """KMeans(50) on the training set and its distance matrix (notebook cell 121)."""
    X_train, _, _, _ = load_split()
    kmeans = KMeans(n_clusters=N_LABELED, random_state=42, n_init="auto")
    X_digits_dist = kmeans.fit_transform(X_train)
    return kmeans, X_digits_dist


def representative_idx() -> np.ndarray:
    """Index of the training image closest to each of the 50 centres."""
    _, X_digits_dist = _semi_kmeans()
    return np.argmin(X_digits_dist, axis=0)


@lru_cache(maxsize=32)
def _semi_stage(stage: str, pct: int) -> tuple:
    """(accuracy, n_labeled, propagated_label_accuracy) for one stage; cached per engine life."""
    X_train, X_test, y_train, y_test = load_split()
    if stage == "random":
        # Cell 118 runs without max_iter=5000; kept verbatim so the number matches.
        model = _log_reg(max_iter=None).fit(X_train[:N_LABELED], y_train[:N_LABELED])
        return float(model.score(X_test, y_test)), N_LABELED, None

    kmeans, X_digits_dist = _semi_kmeans()
    idx = representative_idx()
    y_rep = y_train[idx]
    if stage == "representatives":
        model = _log_reg().fit(X_train[idx], y_rep)
        return float(model.score(X_test, y_test)), N_LABELED, None

    y_propagated = np.empty(len(X_train), dtype=np.int32)
    for i in range(N_LABELED):
        y_propagated[kmeans.labels_ == i] = y_rep[i]
    if stage == "full":
        model = _log_reg().fit(X_train, y_propagated)
        accuracy = float(np.mean(y_propagated == y_train))
        return float(model.score(X_test, y_test)), len(X_train), accuracy

    X_cluster_dist = X_digits_dist[np.arange(len(X_train)), kmeans.labels_].copy()
    for i in range(N_LABELED):
        in_cluster = kmeans.labels_ == i
        cutoff_distance = np.percentile(X_cluster_dist[in_cluster], pct)
        X_cluster_dist[in_cluster & (X_cluster_dist > cutoff_distance)] = -1
    keep = X_cluster_dist != -1
    model = _log_reg().fit(X_train[keep], y_propagated[keep])
    accuracy = float(np.mean(y_propagated[keep] == y_train[keep]))
    return float(model.score(X_test, y_test)), int(keep.sum()), accuracy


def op_semi(request: dict) -> dict:
    stage = request.get("stage")
    if stage not in STAGES:
        raise EngineError("bad_param", f"stage muss eine von {', '.join(STAGES)} sein (erhalten: {stage!r}).")
    pct = _int_param(request, "pct", 5, 100) if stage == "partial" else 20
    accuracy, n_labeled, propagated = _semi_stage(stage, pct)
    X_train, _, y_train, _ = load_split()
    idx = representative_idx()
    return {
        "stage": stage,
        "pct": pct,
        "accuracy": accuracy,
        "n_labeled": n_labeled,
        "n_human_labels": N_LABELED,
        "propagated_label_accuracy": propagated,
        "representatives": [_floats(img, 1) for img in X_train[idx]],
        "representative_labels": [int(v) for v in y_train[idx]],
        "code": SEMI_CODE[stage].replace("{pct}", str(pct)),
    }


# --------------------------------------------------------------------------- block 3

UNSUPERVISED_CODE = """from sklearn.datasets import load_digits
from sklearn.cluster import KMeans
from sklearn.metrics import accuracy_score, confusion_matrix
from scipy.stats import mode
import numpy as np

digits = load_digits()
kmeans = KMeans(n_clusters={k}, random_state=0, n_init="auto")
clusters = kmeans.fit_predict(digits.data)
centers = kmeans.cluster_centers_.reshape({k}, 8, 8)

labels = np.zeros_like(clusters)
for i in range({k}):
    mask = (clusters == i)
    labels[mask] = mode(digits.target[mask])[0]

accuracy_score(digits.target, labels)
confusion_matrix(digits.target, labels)"""


@lru_cache(maxsize=1)
def _digits():
    return load_digits(return_X_y=True)


@lru_cache(maxsize=24)
def _unsupervised(k: int) -> dict:
    from scipy.stats import mode
    from sklearn.metrics import accuracy_score, confusion_matrix

    data, target = _digits()
    kmeans = KMeans(n_clusters=k, random_state=0, n_init="auto")
    clusters = kmeans.fit_predict(data)
    labels = np.zeros_like(clusters)
    cluster_digit = []
    for i in range(k):
        mask = clusters == i
        digit = int(mode(target[mask])[0])
        labels[mask] = digit
        cluster_digit.append(digit)
    return {
        "centers": [_floats(c, 2) for c in kmeans.cluster_centers_],
        "cluster_digit": cluster_digit,
        "accuracy": float(accuracy_score(target, labels)),
        "confusion": confusion_matrix(target, labels, labels=list(range(10))).tolist(),
    }


def op_unsupervised(request: dict) -> dict:
    k = _int_param(request, "k", 10, 30)
    return {"k": k, **_unsupervised(k), "code": UNSUPERVISED_CODE.replace("{k}", str(k))}


OPS: dict = {"preprocess": op_preprocess, "semi": op_semi, "unsupervised": op_unsupervised}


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
