# Zahlenprotokoll: Notebook 07 gegen das Cluster Lab

Erzeugt am 2026-12-03 mit `scripts/reproduce_numbers.py`
(Python 3.13.5, scikit-learn 1.7.0, numpy 2.2.5,
scipy 1.18.1 – dieselben Versionen wie Pyodide 0.29.5 im Browser, außer scipy:
Pyodide hat 1.14.1). Das Notebook lief mit scikit-learn 1.5.0.

Die Lab-Spalte kommt aus `src/py/engine.py` (genau der Code, der im Browser läuft) und aus
`public/data/gridsearch.json` (Notebook-Zelle 110 wörtlich, `scripts/gridsearch.py`).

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
  (VanderPlas). Mit scikit-learn 1.7.0 – bei exakt derselben Genauigkeit wie im Notebook (0,7440),
  also sehr wahrscheinlich derselben Clusterung – ist die größte Verwechslung 9 → 3, weil kein
  Cluster die Ziffer 9 bekommt; 1 → 8 ist die zweitgrößte. Die Heatmap des Notebooks ist nur als
  Bild gespeichert und wurde hier nicht maschinell verglichen.
- Labels der 50 Repräsentanten (`y_train[idx]`) gleich den von Hand getippten Labels aus
  Zelle 124: **ja**.
- Zuordnung Cluster → Ziffer in Block 3: [2, 5, 1, 6, 7, 3, 4, 5, 0, 8].

## Ergebnis

Alle Zahlen stimmen mit den Notebook-Ausgaben überein.

Noch nicht in dieser Datei: die Ausführung in Pyodide/WebAssembly selbst. Die Browser-Werte
werden beim Browser-Check gegen diese Tabelle verglichen (siehe `docs/ARCHITEKTUR.md`).
