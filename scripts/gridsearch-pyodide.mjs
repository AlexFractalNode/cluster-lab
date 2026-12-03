// Runs the notebook's grid search (cell 110) inside Pyodide under Node - the same
// runtime as the browser lab (scikit-learn 1.7.0, numpy 2.2.5, scipy 1.14.1, one thread).
// The core comes from node_modules/pyodide (CommonJS there; public/ is "type": "module"),
// the verified wheels from public/pyodide (npm run fetch:pyodide). Writes docs/gridsearch-pyodide.json.
//   node scripts/gridsearch-pyodide.mjs
import { readdir, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { loadPyodide } from 'pyodide'

const wheelDir = fileURLToPath(new URL('../public/pyodide/', import.meta.url))
const out = fileURLToPath(new URL('../docs/gridsearch-pyodide.json', import.meta.url))
const order = ['numpy', 'scipy', 'joblib', 'threadpoolctl', 'scikit_learn']
const files = await readdir(wheelDir)
const wheels = order.map((name) => {
  const file = files.find(f => f.startsWith(`${name}-`) && f.endsWith('.whl'))
  if (!file)
    throw new Error(`wheel for ${name} missing in public/pyodide - run npm run fetch:pyodide`)
  return join(wheelDir, file).replaceAll('\\', '/') // pyodide takes the package name after the last '/'
})

const started = Date.now()
const pyodide = await loadPyodide()
await pyodide.loadPackage(wheels)
const json = await pyodide.runPythonAsync(`
import datetime, json, numpy as np, scipy, sklearn
from sklearn.cluster import KMeans
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import Pipeline

X_digits, y_digits = load_digits(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X_digits, y_digits, random_state=42)
pipeline = Pipeline([
    ("kmeans", KMeans(n_clusters=50, random_state=42, n_init='auto')),
    ("log_reg", OneVsRestClassifier(
        LogisticRegression(solver="lbfgs", max_iter=5000, random_state=42)
    )),
])
param_grid = dict(kmeans__n_clusters=range(2, 100))
grid_clf = GridSearchCV(pipeline, param_grid, cv=3)
grid_clf.fit(X_train, y_train)
scores = [float(v) for v in grid_clf.cv_results_["mean_test_score"]]
ks = [int(p["kmeans__n_clusters"]) for p in grid_clf.cv_results_["params"]]
top = max(scores)
json.dumps({
    "k": ks,
    "mean_cv_accuracy": [round(v, 6) for v in scores],
    "best_k": int(grid_clf.best_params_["kmeans__n_clusters"]),
    "tied_best_k": [k for k, v in zip(ks, scores) if v == top],
    "best_mean_cv_accuracy": round(top, 6),
    "test_accuracy_best": round(float(grid_clf.score(X_test, y_test)), 6),
    "runtime": "pyodide",
    "sklearn_version": sklearn.__version__,
    "numpy_version": np.__version__,
    "scipy_version": scipy.__version__,
    "generated": datetime.date.today().isoformat(),
})
`)
await writeFile(out, `${JSON.stringify(JSON.parse(json), null, 1)}\n`)
const r = JSON.parse(json)
console.log(`pyodide grid search: best_k=${r.best_k} tied=${r.tied_best_k} cv=${r.best_mean_cv_accuracy} test=${r.test_accuracy_best} (${Math.round((Date.now() - started) / 1000)} s)`)
