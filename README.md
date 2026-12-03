# Cluster Lab

**[Live-Tool öffnen](https://alexfractalnode.github.io/cluster-lab/)**

K-Means als Werkzeug – drei Anwendungen aus dem Vorlesungs-Notebook 07 interaktiv,
mit echtem scikit-learn, das per [Pyodide](https://pyodide.org) direkt im Browser
läuft. Es gibt keinen Server; nach dem ersten Laden rechnet alles lokal.

Entstanden als Begleit-Tool zu einem Vortrag über K-Means (Data Science III,
Westsächsische Hochschule Zwickau, Prof. Dr. Mike Espig).

## Was das Tool kann

Datensatz ist `load_digits` aus scikit-learn (1797 Ziffernbilder, 8×8 Pixel), aufgeteilt
wie im Notebook mit `train_test_split(..., random_state=42)`.

| Bereich | Was passiert | Live oder vorberechnet |
|---|---|---|
| 1 · Vorverarbeitung | KMeans(k) ersetzt die 64 Pixel durch k Abstände zu den Zentren; eine logistische Regression lernt darauf. Baseline vs. Pipeline, Fehlerreduktion, Beispielbild → k Abstände. | live (Regler k = 2…99); die Kurve der Gittersuche über k ist vorberechnet |
| 2 · Semi-supervised | Nur 50 Labels: 50 beliebige · 50 Repräsentanten · volle Übertragung · Teilübertragung (Perzentil 5…100 %). Testgenauigkeit als Treppe. | live |
| 3 · Ohne Labels | KMeans(10) auf allen Bildern, Zentren als Bilder, Cluster → häufigste Ziffer, Genauigkeit, Verwechslungsmatrix. | live (Regler k = 10…30) |

Jeder Bereich zeigt den Python-Code, der gerade gelaufen ist. Die Zahlen stimmen mit den
gespeicherten Ausgaben des Notebooks überein – siehe [Zahlenprotokoll](docs/ZAHLEN.md).

## Dokumentation

- [Benutzerhandbuch](docs/BENUTZERHANDBUCH.md) – Bereiche, Kennzahlen, Experimente zum Einstieg
- [Architektur](docs/ARCHITEKTUR.md) – Aufbau, Entscheidungen, Tests, URL-Vertrag
- [Zahlenprotokoll](docs/ZAHLEN.md) – Notebook-Ausgaben gegen scikit-learn 1.7.0

Im Tool selbst erklärt der Knopf **Hilfe** alle Bereiche.

## Lokal starten

Voraussetzungen: Node.js 24, für die Python-Tests zusätzlich [uv](https://docs.astral.sh/uv/).

```bash
npm install
npm run build      # lädt Pyodide + scikit-learn nach public/pyodide (ca. 36 MB) und baut nach dist/
npm run preview    # http://localhost:4173 – funktioniert danach ohne Internet
```

Offline: Nach `npm run build` enthält `dist/` alles, was das Lab braucht (Pyodide,
Pakete, Daten). Jeder statische Webserver, der `dist/` ausliefert, reicht.
Eine per Doppelklick geöffnete `index.html` (`file://`) funktioniert **nicht**, weil
Browser dort keine Web Worker und Module laden.

Entwicklung: `npm run fetch:pyodide` einmalig, dann `npm run dev`.

Tests: `npm run test:py` (Engine, mit denselben Paketversionen wie im Browser) und `npm test`.

Gittersuche neu berechnen (dauert einige Minuten):

```bash
uv run --native-tls --python 3.13 --with scikit-learn==1.7.0 --with numpy==2.2.5 --with scipy==1.18.1 python scripts/gridsearch.py
uv run --native-tls --python 3.13 --with scikit-learn==1.7.0 --with numpy==2.2.5 --with scipy==1.14.1 python scripts/reproduce_numbers.py
```

## Einbetten

`?embed=1` zeigt ein kompaktes Layout ohne Kopf für eine Folie (ca. 920 × 440 px).
Beispiel der Demo-Folie: `?embed=1&view=semi&stage=random`. Parameter: `view`
(`preprocess`, `semi`, `unsupervised`), `k`, `stage` (`random`, `representatives`,
`full`, `partial`), `pct`. PageDown, PageUp und Esc gibt das Lab per `postMessage`
an die Präsentation zurück.

## Aufbau

- `src/py/engine.py` – die gesamte Fachlogik in Python; läuft unverändert im Browser und in den Tests
- `src/worker/` – Web Worker, der Pyodide startet
- `src/` – Oberfläche (Vue 3)
- `scripts/fetch-pyodide.mjs` – holt Pyodide und prüft die Pakete gegen ihre SHA-256-Summen
- `scripts/gridsearch.py` – Notebook-Gittersuche über k, schreibt `public/data/gridsearch.json`
- `scripts/reproduce_numbers.py` – schreibt `docs/ZAHLEN.md`

Versionen im Browser: Pyodide 0.29.5 (Python 3.13), scikit-learn 1.7.0, numpy 2.2.5, scipy 1.14.1.

## Quellen

- Notebook 07 „K-Means Clustering“, Data Science III, Prof. Dr. Mike Espig (WHZ). Die Blöcke 1
  und 2 folgen A. Géron, *Hands-On Machine Learning*, Block 3 J. VanderPlas,
  *Python Data Science Handbook*, Abschnitt „k-Means on digits“.
- Digits-Datensatz: UCI „Optical Recognition of Handwritten Digits“, über `sklearn.datasets.load_digits`.
- F. Pedregosa et al., „Scikit-learn: Machine Learning in Python“, *JMLR* 12, 2011.

## Lizenz

[MIT](LICENSE).
