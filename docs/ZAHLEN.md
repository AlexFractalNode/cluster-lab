# Zahlenprotokoll: Notebook 07 gegen das Cluster Lab

Erzeugt am 2026-12-03 mit `scripts/reproduce_numbers.py`
(Python 3.13.5, scikit-learn 1.7.0, numpy 2.2.5,
scipy 1.14.1, ein Thread; Pyodide 0.29.5 hat scikit-learn 1.7.0, numpy 2.2.5,
scipy 1.14.1). Das Notebook lief mit Python 3.10 und scikit-learn 1.5.0.

Die Lab-Spalte kommt aus `src/py/engine.py` (genau der Code, der im Browser läuft) und aus
`public/data/gridsearch.json` (Notebook-Zelle 110 wörtlich, `scripts/gridsearch.py`, erzeugt mit
scipy 1.18.1 – die beiden Block-1-Zeilen „Bestes k“ und „Testgenauigkeit mit bestem k“; siehe unten).

| Block | Kennzahl | Zelle | Notebook-Ausgabe | scikit-learn 1.7.0 | Abweichung |
|---|---|---|---|---|---|
| Block 1 | Baseline-Genauigkeit (LogReg) | 102 | 0.9689 | 0.9689 | gleich |
| Block 1 | Pipeline KMeans(50) + LogReg | 106 | 0.9800 | 0.9800 | gleich |
| Block 1 | Fehlerreduktion | 107 | 0.3571 | 0.3571 | gleich |
| Block 1 | Bestes k der Gittersuche | 112 | 77 | 77 | gleich |
| Block 1 | Testgenauigkeit mit bestem k | 113 | 0.9867 | 0.9867 | gleich |
| Block 2 | (a) 50 beliebige (die ersten 50) | 118 | 0.8333 | 0.8333 | gleich |
| Block 2 | (b) 50 Repräsentanten | 126 | 0.9133 | 0.9133 | gleich |
| Block 2 | (c) volle Übertragung | 131 | 0.9289 | 0.9289 | gleich |
| Block 2 | (d) Teilübertragung 20 % | 136 | 0.9156 | 0.9156 | gleich |
| Block 2 | Genauigkeit der übertragenen Labels bei (d) | 139 | 0.9863 | 0.9863 | gleich |
| Block 3 | Genauigkeit KMeans(10) ohne Labels | 150 | 0.7440 | 0.7440 | gleich |

## Weitere Prüfungen

- Größte Verwechslungen in Block 3 (Zeile = wahre Ziffer, Spalte = zugeordnet):
  9 → 3 (144 Bilder), 1 → 8 (99 Bilder), 8 → 3 (48 Bilder).
  Keinem Cluster zugeordnete Ziffern: [9].
  **Notebook-Text (Zellen 147/153): Hauptverwechslung 1 ↔ 8.** Der Text stammt aus der Vorlage
  (VanderPlas). Die gespeicherte Heatmap des Notebooks (Zelle 152, nur als Bild, transponiert:
  Zeile = vorhergesagt) zeigt dieselbe Matrix wie das Lab (am 03.12. von Hand verglichen):
  Die größte Verwechslung ist 9 → 3 (144), weil kein Cluster die Ziffer 9 bekommt;
  1 → 8 (99) ist die zweitgrößte.
- Labels der 50 Repräsentanten (`y_train[idx]`) gleich den von Hand getippten Labels aus
  Zelle 124: **ja**.
- Zuordnung Cluster → Ziffer in Block 3: [2, 5, 1, 6, 7, 3, 4, 5, 0, 8].

## Ergebnis

Alle Zahlen stimmen mit den Notebook-Ausgaben überein.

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

## Gittersuche in Pyodide (Referenzplattform)

`node scripts/gridsearch-pyodide.mjs` führt Zelle 110 in Pyodide unter Node aus – dieselbe Laufzeit wie
im Browser (scikit-learn 1.7.0, numpy 2.2.5, scipy 1.14.1),
Ergebnis in `docs/gridsearch-pyodide.json` (2026-12-03).

| | Notebook | Pyodide | ausgelieferte Kurve (`gridsearch.json`, scipy 1.18.1) |
|---|---|---|---|
| bestes k | 77 | **69** | 77 |
| gleichauf an der Spitze (mittlere CV-Genauigkeit) | – | 69, 77, 79, 80, 81 (0.96659) | 77 (0.96733) |
| CV-Genauigkeit bei k = 77 | – | 0.96659 | 0.96733 |
| Testgenauigkeit des besten Modells | 0.9867 | 0.9844 | 0.9867 |

Die Testgenauigkeit in der Pyodide-Spalte gehört zu k = 69; mit k = 77 liefert Pyodide 0,9867 wie das
Notebook (im Lab live nachprüfbar). Größte Abweichung der beiden Kurven: 0.0022.
Das Lab zeigt die ausgelieferte Kurve und beschriftet sie mit ihrer Herkunft und dem Hinweis, dass viele k fast
gleichauf liegen.
