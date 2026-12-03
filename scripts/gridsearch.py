"""Precomputes the grid search over k from notebook 07 (cells 98-113).

The browser lab shows this curve instead of running 294 fits live. The code
below is the notebook's code; only the JSON export is added.

The shipped JSON was made with scipy 1.18.1 (one thread): best k = 77 as in the notebook.
With scipy 1.14.1 (the Pyodide version) six k values tie at the top (69, 75, 77, 79-81) and
GridSearchCV takes the smallest, 69 - the curve is flat there. Pyodide itself (scripts/
gridsearch-pyodide.mjs) also gives 69 (tie 69, 77, 79, 80, 81); see docs/ZAHLEN.md. Re-running this
script drops the "pyodide_check" field, add it again from docs/gridsearch-pyodide.json.

    uv run --native-tls --python 3.13 --with scikit-learn==1.7.0 --with numpy==2.2.5 \
        --with scipy==1.18.1 python scripts/gridsearch.py
"""

import datetime
import json
import os
from pathlib import Path

# Single thread like Pyodide: multi-threaded KMeans can flip borderline results.
os.environ["OMP_NUM_THREADS"] = "1"

import numpy as np
import scipy
import sklearn
from sklearn.cluster import KMeans
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import Pipeline

OUT = Path(__file__).resolve().parents[1] / "public" / "data" / "gridsearch.json"

X_digits, y_digits = load_digits(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X_digits, y_digits, random_state=42)

pipeline = Pipeline([
    ("kmeans", KMeans(n_clusters=50, random_state=42, n_init='auto')),
    ("log_reg", OneVsRestClassifier(
        LogisticRegression(solver="lbfgs", max_iter=5000, random_state=42)
    )),
])

param_grid = dict(kmeans__n_clusters=range(2, 100))
grid_clf = GridSearchCV(pipeline, param_grid, cv=3, verbose=1)
grid_clf.fit(X_train, y_train)

result = {
    "k": [int(p["kmeans__n_clusters"]) for p in grid_clf.cv_results_["params"]],
    "mean_cv_accuracy": [round(float(v), 6) for v in grid_clf.cv_results_["mean_test_score"]],
    "best_k": int(grid_clf.best_params_["kmeans__n_clusters"]),
    "test_accuracy_best": round(float(grid_clf.score(X_test, y_test)), 6),
    "sklearn_version": sklearn.__version__,
    "scipy_version": scipy.__version__,
    "generated": datetime.date.today().isoformat(),
}
assert result["best_k"] == result["k"][int(np.argmax(result["mean_cv_accuracy"]))]
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
print(f"best_k={result['best_k']} test={result['test_accuracy_best']} -> {OUT}")
