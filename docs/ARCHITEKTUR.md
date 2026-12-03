# Architektur

Das Cluster Lab ist ein Klon der Architektur des Imputation Labs: eine zustandslose
Python-Engine im Web Worker (Pyodide), eine Vue-3-Oberfläche und der Zustand in der URL.

## Überblick

```
Browser
├── Oberfläche (Vue 3, src/)          Zustand ⇄ URL (urlState.ts)
│     │  compute(request)                 nur die jüngste Anfrage zählt
│     ▼
├── engineClient.ts  ── postMessage ──▶  Web Worker (src/worker/pyodide.worker.ts)
│                                          └── Pyodide 0.29.5 (Python 3.13, scikit-learn 1.7.0)
│                                                └── engine.py: run(request_json) -> response_json
└── public/data/gridsearch.json   (vorberechnet mit scripts/gridsearch.py)
```

Zur Laufzeit wird kein fremder Server gebraucht: Pyodide und alle Pakete liegen nach
`npm run build` in `dist/pyodide/` (ca. 36 MB).

## Die drei Schichten

### 1. Engine – `src/py/engine.py`

Einziger Einstieg: `run(request_json: str) -> str`. Die Anfrage hat ein Feld `op`:

| op | Parameter | Antwort (zusätzlich zu `ok`, `op`, `code`, `elapsed_ms`) | Notebook-Zellen |
|---|---|---|---|
| `preprocess` | `k` 2–99 | `baseline_accuracy`, `pipeline_accuracy`, `error_reduction`, `example {image, label, distances}` | 98–107 |
| `semi` | `stage` ∈ random/representatives/full/partial, `pct` 5–100 (nur bei partial) | `accuracy`, `n_labeled`, `n_human_labels`, `propagated_label_accuracy`, `representatives` (50 × 64), `representative_labels` | 117–139 |
| `unsupervised` | `k` 10–30 | `centers` (k × 64), `cluster_digit`, `accuracy`, `confusion` (10 × 10, Zeile = wahr) | 142–152 |

Fehler kommen nie als Ausnahme heraus, sondern als `{"ok": false, "code", "message"}` mit
`code` ∈ `bad_json`, `unknown_op`, `bad_param`, `internal`.

Modelle wie im Notebook: `train_test_split(X, y, random_state=42)`,
`OneVsRestClassifier(LogisticRegression(solver="lbfgs", max_iter=5000, random_state=42))`,
`KMeans(k, random_state=42, n_init="auto")` in den Blöcken 1 und 2, `KMeans(k, random_state=0, n_init="auto")`
auf allen 1797 Bildern in Block 3. Ausnahme: Stufe `random` (Zelle 118) läuft wie im Notebook
ohne `max_iter=5000`; das Ergebnis ist mit beiden Einstellungen 0,8333.

Teure Zwischenergebnisse werden per `functools.lru_cache` für die Lebensdauer des Workers gehalten
(Split, Baseline, Pipeline je k, KMeans(50) des Semi-Blocks, jede Semi-Stufe, Block 3 je k).
Dadurch ist jede schon berechnete Einstellung sofort wieder da.

Der `code` in der Antwort ist der Python-Code des Notebooks mit eingesetzten Parametern. Einziger
Unterschied in Block 2: Statt der von Hand getippten Labels (Zelle 124) steht
`y_train[representative_digit_idx]`.

### 2. Worker – `src/worker/pyodide.worker.ts`

Unverändert aus dem Imputation Lab bis auf die Paketliste (`scikit-learn`, numpy und scipy kommen als
Abhängigkeiten mit). Protokoll: Hauptthread → `{id, request}`, Worker → `status | ready | fatal | result`.

### 3. Oberfläche – `src/`

| Datei | Aufgabe |
|---|---|
| `engineClient.ts` | `compute(request)`, `bootState`/`bootStage`/`bootError`. Läuft eine Berechnung, wird höchstens eine weitere vorgemerkt; ältere Wartende bekommen `null` („latest wins“). |
| `urlState.ts` | `LabState`, `parseState`, `toSearch`, Klemmen ungültiger Werte |
| `App.vue` | Tabs, Boot- und Fehlerbanner, Entprellung (120 ms), Treppen-Historie der Semi-Stufen |
| `views/*View.vue` | je Bereich Regler, Kennzahlen, Grafiken, Code |
| `components/` | `DigitImage` (8×8 als SVG), `AccuracyStairs`, `KCurve`, `ConfusionHeatmap`, `CodePanel`, `HelpDialog` |
| `notebook.ts` | gespeicherte Notebook-Ausgaben; die Oberfläche zeigt sie nur, wenn eine Lab-Zahl sichtbar abweicht |
| `help.ts` | Texte für Tabs, Stufen und Hilfe |

Jede interaktive Einheit trägt `data-verify-unit`, `data-verify-state` (`loading|empty|ready|error`),
bei Fehlern `data-verify-error`, bei Listen `data-verify-count` (z. B. `representatives=50`,
`centers=k`, `confusion=1797`, `k-curve=98`).

## URL-Vertrag (mit dem Vortragsdeck abgestimmt)

| Parameter | Werte | Standard | ungültig → |
|---|---|---|---|
| `embed` | `1` | aus | aus |
| `view` | `preprocess`, `semi`, `unsupervised` | `semi` | Standard |
| `k` | Zahl | 50 (preprocess), 10 (unsupervised) | geklemmt: preprocess 2–99, unsupervised 10–30, semi immer 50 |
| `stage` | `random`, `representatives`, `full`, `partial` | `random` | Standard |
| `pct` | Zahl | 20 | geklemmt auf 5–100 |

Demo-Folie: `?embed=1&view=semi&stage=random`. Im Embed-Modus fehlen Kopf und Tabs, das Layout
passt auf ca. 920 × 440 px, und PageDown/PageUp/Esc gehen per
`parent.postMessage({type: 'lab:key', key}, '*')` an das Deck.

## Entscheidungen

- **Gittersuche vorberechnet (Ansatz C).** 294 Fits sind im Browser zu langsam. `scripts/gridsearch.py`
  enthält Zelle 110 wörtlich und schreibt `public/data/gridsearch.json`; die Kurve ist im Lab als
  „vorberechnet mit Notebook-Code“ beschriftet. Alles andere rechnet live.
- **Stufe „50 beliebige“ = die ersten 50 Trainingsbilder**, fest wie im Notebook – Folien- und Lab-Zahl bleiben gleich.
- **Labels der Repräsentanten aus den Daten** (`y_train[idx]`); sie sind für diese Clusterung identisch mit Zelle 124.
- **Ein Thread für Referenzrechnungen.** Pyodide rechnet single-threaded. Natives KMeans mit mehreren
  Threads summiert in anderer Reihenfolge und kann Grenzfälle kippen (k = 77: mal 0,9844, mal 0,9867).
  Tests (`tests/conftest.py`) und Skripte setzen deshalb `OMP_NUM_THREADS=1`.
- **Referenzplattform ist Pyodide.** Die logistische Regression (L-BFGS-B aus scipy) hängt an
  scipy-Version und BLAS/libm; Grenzfälle kippen um ein Testbild (z. B. k = 77: Pyodide 0,9867,
  CPython/Windows mit scipy 1.14.1 0,9844). Die Engine-Tests fixieren scipy 1.14.1 wie Pyodide; Tests mit
  exakten Notebook-Zahlen laufen nur unter Windows und Pyodide und werden anderswo mit Begründung
  übersprungen, ein Strukturtest prüft dort dieselbe Aussage. Die Gittersuche-JSON stammt aus scipy 1.18.1
  (bestes k = 77 wie im Notebook); mit scipy 1.14.1 entsteht ein Gleichstand mehrerer k. Details: [ZAHLEN.md](ZAHLEN.md).
- **Kein Vorwärmen nötig.** Nach dem Start (ca. 10 s inkl. Pyodide) braucht jede Demo-Stufe im Browser
  unter 1,2 s (gemessen am 03.12.2026, Entwicklungsrechner).

## Tests

- `npm run test:py` – Engine gegen die Notebook-Zahlen, Parameterprüfung, Form der Gittersuche-JSON
  (pytest über `uv`, gleiche Versionen wie Pyodide).
- `npm test` – URL-Zustand (Vertrag, Klemmen, Round-Trip), „latest wins“ im Engine-Client mit
  gemocktem Worker, Vollständigkeit der Hilfetexte.
- `npx vue-tsc --noEmit` – Typprüfung (läuft auch in `npm run build`).
- Browser-Check mit `npm run preview` (Port 4173) über die `data-verify-*`-Attribute.
- `scripts/reproduce_numbers.py` schreibt den Abgleich mit dem Notebook nach [ZAHLEN.md](ZAHLEN.md).

## Veröffentlichung

`.github/workflows/pages.yml` testet und baut mit `BASE_PATH=/cluster-lab/` und veröffentlicht `dist/`
auf GitHub Pages. Repo-Anlage, Push und Aktivierung von Pages erfolgen erst nach ausdrücklicher Freigabe.
