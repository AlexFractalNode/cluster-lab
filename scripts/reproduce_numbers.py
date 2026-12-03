"""Writes docs/ZAHLEN.md: notebook outputs vs. the lab's numbers with scikit-learn 1.7.0.

The lab numbers come from src/py/engine.py (the code the browser runs, which follows
notebook 07 cells 98-153) and from public/data/gridsearch.json (scripts/gridsearch.py).

    uv run --native-tls --python 3.13 --with scikit-learn==1.7.0 --with numpy==2.2.5 \
        --with scipy==1.14.1 python scripts/reproduce_numbers.py
"""

import datetime
import json
import os
import platform
import sys
from pathlib import Path

# Single thread like Pyodide: multi-threaded KMeans can flip borderline results.
os.environ["OMP_NUM_THREADS"] = "1"

import numpy as np
import scipy
import sklearn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "py"))
import engine  # noqa: E402

# Saved outputs of notebook 07 (scikit-learn 1.5.0), cell number -> value
NOTEBOOK = [
    ("Block 1", "Baseline-Genauigkeit (LogReg)", 102, 0.9688888888888889),
    ("Block 1", "Pipeline KMeans(50) + LogReg", 106, 0.98),
    ("Block 1", "Fehlerreduktion", 107, 0.3571428571428561),
    ("Block 1", "Bestes k der Gittersuche", 112, 77),
    ("Block 1", "Testgenauigkeit mit bestem k", 113, 0.9866666666666667),
    ("Block 2", "(a) 50 beliebige (die ersten 50)", 118, 0.8333333333333334),
    ("Block 2", "(b) 50 Repräsentanten", 126, 0.9133333333333333),
    ("Block 2", "(c) volle Übertragung", 131, 0.9288888888888889),
    ("Block 2", "(d) Teilübertragung 20 %", 136, 0.9155555555555556),
    ("Block 2", "Genauigkeit der übertragenen Labels bei (d)", 139, 0.9862542955326461),
    ("Block 3", "Genauigkeit KMeans(10) ohne Labels", 150, 0.7440178074568725),
]


def call(**request):
    out = json.loads(engine.run(json.dumps(request)))
    assert out["ok"], out
    return out


def lab_numbers() -> list:
    grid = json.loads((ROOT / "public" / "data" / "gridsearch.json").read_text(encoding="utf-8"))
    pre = call(op="preprocess", k=50)
    semi = {s: call(op="semi", stage=s, pct=20) for s in engine.STAGES}
    unsup = call(op="unsupervised", k=10)
    return [
        pre["baseline_accuracy"],
        pre["pipeline_accuracy"],
        pre["error_reduction"],
        grid["best_k"],
        grid["test_accuracy_best"],
        semi["random"]["accuracy"],
        semi["representatives"]["accuracy"],
        semi["full"]["accuracy"],
        semi["partial"]["accuracy"],
        semi["partial"]["propagated_label_accuracy"],
        unsup["accuracy"],
    ], unsup, semi


def fmt(v) -> str:
    return str(v) if isinstance(v, int) else f"{v:.4f}"


def main() -> None:
    values, unsup, semi = lab_numbers()
    rows, deviations = [], []
    for (block, what, cell, nb), lab in zip(NOTEBOOK, values):
        diff = lab - nb
        same = diff == 0 if isinstance(nb, int) else abs(diff) < 5e-5
        mark = "gleich" if same else f"**{diff:+.4f}**"
        if not same:
            deviations.append(f"{what}: Notebook {fmt(nb)}, Lab {fmt(lab)}")
        rows.append(f"| {block} | {what} | {cell} | {fmt(nb)} | {fmt(lab)} | {mark} |")

    conf = np.array(unsup["confusion"])
    off = conf.copy()
    np.fill_diagonal(off, 0)
    order = np.argsort(-off.ravel(), kind="stable")[:3]
    top = [np.unravel_index(int(i), off.shape) for i in order]
    unassigned = [d for d in range(10) if d not in unsup["cluster_digit"]]
    labels = semi["representatives"]["representative_labels"]
    cell_124 = [9, 2, 6, 0, 1, 7, 9, 4, 5, 1, 9, 6, 1, 0, 1, 2, 7, 1, 7, 2,
                1, 5, 9, 8, 8, 3, 5, 3, 2, 4, 8, 0, 7, 6, 2, 8, 3, 9, 0, 3,
                1, 7, 2, 3, 4, 7, 1, 2, 8, 4]

    text = f"""# Zahlenprotokoll: Notebook 07 gegen das Cluster Lab

Erzeugt am {datetime.date.today().isoformat()} mit `scripts/reproduce_numbers.py`
(Python {platform.python_version()}, scikit-learn {sklearn.__version__}, numpy {np.__version__},
scipy {scipy.__version__}, ein Thread; Pyodide 0.29.5 hat scikit-learn 1.7.0, numpy 2.2.5,
scipy 1.14.1). Das Notebook lief mit Python 3.10 und scikit-learn 1.5.0.

Die Lab-Spalte kommt aus `src/py/engine.py` (genau der Code, der im Browser läuft) und aus
`public/data/gridsearch.json` (Notebook-Zelle 110 wörtlich, `scripts/gridsearch.py`, erzeugt mit
scipy 1.18.1 – die beiden Block-1-Zeilen „Bestes k“ und „Testgenauigkeit mit bestem k“; siehe unten).

| Block | Kennzahl | Zelle | Notebook-Ausgabe | scikit-learn 1.7.0 | Abweichung |
|---|---|---|---|---|---|
{chr(10).join(rows)}

## Weitere Prüfungen

- Größte Verwechslungen in Block 3 (Zeile = wahre Ziffer, Spalte = zugeordnet):
  {", ".join(f"{i} → {j} ({off[i, j]} Bilder)" for i, j in top)}.
  Keinem Cluster zugeordnete Ziffern: {unassigned or "keine"}.
  **Notebook-Text (Zellen 147/153): Hauptverwechslung 1 ↔ 8.** Der Text stammt aus der Vorlage
  (VanderPlas). Die gespeicherte Heatmap des Notebooks (Zelle 152, nur als Bild, transponiert:
  Zeile = vorhergesagt) zeigt dieselbe Matrix wie das Lab (am 03.12. von Hand verglichen):
  Die größte Verwechslung ist 9 → 3 (144), weil kein Cluster die Ziffer 9 bekommt;
  1 → 8 (99) ist die zweitgrößte.
- Labels der 50 Repräsentanten (`y_train[idx]`) gleich den von Hand getippten Labels aus
  Zelle 124: **{"ja" if labels == cell_124 else "nein"}**.
- Zuordnung Cluster → Ziffer in Block 3: {unsup["cluster_digit"]}.

## Ergebnis

{"Alle Zahlen stimmen mit den Notebook-Ausgaben überein." if not deviations else "Abweichungen:" + chr(10) + chr(10).join("- " + d for d in deviations)}

## Referenzplattform und Grenzfälle

Referenz für die Zahlen des Labs ist **Pyodide 0.29.5 im Browser** (scikit-learn 1.7.0, numpy 2.2.5,
scipy 1.14.1, ein Thread). Am 03.12.2026 im Browser gemessen: 96,89 % · 98,00 % · 35,7 % ·
83,3 % · 91,3 % · 92,9 % · 91,6 % (übertragen 98,6 %) · 74,4 % und k = 77: 98,67 % – alles wie im Notebook.
Die Tabelle oben ist **CPython unter Windows** mit denselben Versionen; sie stimmt bis auf einen
Grenzfall mit Pyodide überein.

Die logistische Regression (L-BFGS-B aus scipy) reagiert auf winzige Rechenunterschiede. Liegt ein
Testbild auf der Kippe, ändert sich eine Genauigkeit um 1/450 = 0,22 Prozentpunkte:

| Fall | Pyodide (Referenz) | CPython Windows, scipy 1.14.1 | andere Umgebung |
|---|---|---|---|
| Pipeline k = 77 (Notebook 0,9867) | 0,9867 | 0,9844 | scipy 1.18.1 mit mehreren Threads: wechselnd 0,9844 / 0,9867 |
| Teilübertragung 20 % (Notebook 0,9156) | 0,9156 | 0,9156 | GitHub-Linux-Runner, scipy unfixiert: 0,9111 |
| Gittersuche bestes k (Notebook 77) | **69** – Gleichstand k = 69, 77, 79, 80, 81 (unten) | **69** – Gleichstand k = 69, 75, 77, 79, 80, 81 bei 0,96659 | scipy 1.18.1: 77 (0,96733), Test 0,9867 |

Folgen:
- `public/data/gridsearch.json` ist mit scipy 1.18.1 (ein Thread) erzeugt und zeigt bestes k = 77 wie das
  Notebook. In Pyodide selbst und mit scipy 1.14.1 entsteht ein Gleichstand, bei dem `GridSearchCV` das
  kleinste k (69) nimmt. Das Lab beschriftet die Kurve mit ihrer Herkunft und nennt den Gleichstand.
  Aussage für die Folie: Die Kurve ist ab etwa k = 60 flach; „das beste k“ ist kein robuster Einzelwert.
- Tests mit exakten Notebook-Zahlen laufen nur auf den Referenzplattformen (Windows, Pyodide); sonst
  werden sie mit Begründung übersprungen, und ein Strukturtest prüft dieselbe Aussage.
- Tests und Skripte rechnen mit `OMP_NUM_THREADS=1` wie Pyodide.
"""
    pyo_path = ROOT / "docs" / "gridsearch-pyodide.json"
    if pyo_path.exists():
        pyo = json.loads(pyo_path.read_text(encoding="utf-8"))
        grid = json.loads((ROOT / "public" / "data" / "gridsearch.json").read_text(encoding="utf-8"))
        cv = dict(zip(pyo["k"], pyo["mean_cv_accuracy"]))
        text += f"""
## Gittersuche in Pyodide (Referenzplattform)

`node scripts/gridsearch-pyodide.mjs` führt Zelle 110 in Pyodide unter Node aus – dieselbe Laufzeit wie
im Browser (scikit-learn {pyo["sklearn_version"]}, numpy {pyo["numpy_version"]}, scipy {pyo["scipy_version"]}),
Ergebnis in `docs/gridsearch-pyodide.json` ({pyo["generated"]}).

| | Notebook | Pyodide | ausgelieferte Kurve (`gridsearch.json`, scipy {grid.get("scipy_version", "?")}) |
|---|---|---|---|
| bestes k | 77 | **{pyo["best_k"]}** | {grid["best_k"]} |
| gleichauf an der Spitze (mittlere CV-Genauigkeit) | – | {", ".join(map(str, pyo["tied_best_k"]))} ({pyo["best_mean_cv_accuracy"]:.5f}) | {grid["best_k"]} ({max(grid["mean_cv_accuracy"]):.5f}) |
| CV-Genauigkeit bei k = 77 | – | {cv[77]:.5f} | {dict(zip(grid["k"], grid["mean_cv_accuracy"]))[77]:.5f} |
| Testgenauigkeit des besten Modells | 0.9867 | {pyo["test_accuracy_best"]:.4f} | {grid["test_accuracy_best"]:.4f} |

Die Testgenauigkeit in der Pyodide-Spalte gehört zu k = {pyo["best_k"]}; mit k = 77 liefert Pyodide 0,9867 wie das
Notebook (im Lab live nachprüfbar). Größte Abweichung der beiden Kurven: {max(abs(a - b) for a, b in zip(pyo["mean_cv_accuracy"], grid["mean_cv_accuracy"])):.4f}.
Das Lab zeigt die ausgelieferte Kurve und beschriftet sie mit ihrer Herkunft und dem Hinweis, dass viele k fast
gleichauf liegen.
"""
    out = ROOT / "docs" / "ZAHLEN.md"
    out.write_text(text, encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
