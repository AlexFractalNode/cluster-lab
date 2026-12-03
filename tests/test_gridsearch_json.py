import json
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parents[1] / "public" / "data" / "gridsearch.json"


def test_gridsearch_json_shape():
    g = json.loads(DATA.read_text(encoding="utf-8"))
    assert g["k"] == list(range(2, 100))
    assert len(g["mean_cv_accuracy"]) == len(g["k"])
    assert all(0 < v <= 1 for v in g["mean_cv_accuracy"])
    assert g["best_k"] == g["k"][int(np.argmax(g["mean_cv_accuracy"]))]
    assert 0 < g["test_accuracy_best"] <= 1
    assert g["sklearn_version"] == "1.7.0"
