# Benutzerhandbuch

Das Cluster Lab zeigt drei Anwendungen von K-Means aus Notebook 07 (Data Science III, WHZ).
Gerechnet wird mit echtem scikit-learn 1.7.0, das per Pyodide im Browser läuft – derselbe Code
wie im Notebook, nur die Gittersuche über k ist vorberechnet.

## 1. Start

Beim ersten Aufruf lädt das Lab Python und scikit-learn (ca. 36 MB, einige Sekunden; oben steht
„Python-Laufzeit wird geladen …“). Danach rechnet alles lokal. Jedes Ergebnis wird für die
Sitzung zwischengespeichert: Eine schon berechnete Einstellung erscheint sofort wieder.

Unten rechts erscheint „rechnet …“, solange eine Berechnung läuft. Wer schnell am Regler zieht,
sieht immer nur das Ergebnis der zuletzt gewählten Einstellung.

Die Adresszeile enthält alle Einstellungen (`?view=semi&stage=partial&pct=35` usw.) und lässt sich teilen.

## 2. Bereich 1 – Clustering als Vorverarbeitung

| Element | Bedeutung |
|---|---|
| Regler k | Anzahl Cluster = Anzahl neuer Merkmale je Bild (2–99). Jede Änderung trainiert KMeans und die logistische Regression neu (1–3 s). |
| Baseline (64 Pixel) | Testgenauigkeit der logistischen Regression auf den rohen Pixeln (Notebook: 96,89 %). |
| Pipeline (k Abstände) | Testgenauigkeit von KMeans(k) → Regression (Notebook, k = 50: 98,00 %). |
| Fehlerreduktion | 1 − Fehler Pipeline / Fehler Baseline (k = 50: 1 − 0,020/0,031 = 35,7 %). |
| Vom Bild zu k Abständen | Ein Testbild und die k Abstände zu den Zentren. Der dunkle Balken ist das nächste Zentrum. |
| Genauigkeit über k | Mittlere Genauigkeit der 3-fachen Kreuzvalidierung für k = 2…99 aus `GridSearchCV` (Notebook-Zelle 110, 294 Fits, vorberechnet). Markiert: bestes k = 77 und das gewählte k. Klick in die Kurve wählt k. |

Pointe: k wird hier über die Klassifikationsgüte gewählt, nicht über Elbow oder Silhouette.

## 3. Bereich 2 – Semi-supervised Learning

Nur 50 Bilder dürfen beschriftet werden. Vier Stufen:

| Stufe | Was passiert | Notebook |
|---|---|---|
| 50 beliebige | Die ersten 50 Trainingsbilder werden beschriftet (Zelle 118). | 83,3 % |
| Repräsentanten | KMeans(50); je Cluster wird das zentrumsnächste Bild beschriftet. | 91,3 % |
| volle Übertragung | Jedes Trainingsbild bekommt das Label des Repräsentanten seines Clusters. | 92,9 % |
| Teilübertragung | Nur die zentrumsnächsten x % je Cluster bekommen das Label (Regler 5–100 %). | 91,6 % bei 20 % |

Kennzahlen: Testgenauigkeit, von Hand beschriftete Bilder (immer 50), Trainingsbilder mit Label,
und welcher Anteil der übertragenen Labels stimmt (bei 20 %: 98,6 %).

Die Treppe zeigt alle Stufen, die in dieser Sitzung schon berechnet wurden; ihre Achse beginnt bei 70 %.

**Labels der Repräsentanten:** Das Lab nimmt die wahren Labels (`y_train[idx]`) – es simuliert einen
Menschen, der richtig beschriftet. Im Notebook sind sie in Zelle 124 von Hand getippt; für diese
Clusterung sind beide identisch. Bei anderer Version oder anderem Startwert passen getippte Labels
nicht mehr zur Clusterreihenfolge.

**Präzisierung:** Die Teilübertragung ist mit 91,6 % *schlechter* als die volle Übertragung
(92,9 %), obwohl die übertragenen Labels zu 98,6 % stimmen – weniger, aber sauberere Trainingsdaten.
Der Notebook-Text („94 %“) stimmt nicht mit der Ausgabe überein.

## 4. Bereich 3 – Ziffern ohne Labels

`KMeans(10, random_state=0)` auf allen 1797 Bildern, ohne Labels.

| Element | Bedeutung |
|---|---|
| Zentren | Jedes Clusterzentrum als 8×8-Bild – eine „typische“ Ziffer. Darunter die häufigste wahre Ziffer im Cluster. |
| richtig gruppiert | Anteil der Bilder, deren Cluster-Ziffer stimmt (Notebook: 74,4 %; der Text sagt „80 %“). |
| Verwechslungsmatrix | Zeile = wahre Ziffer, Spalte = zugeordnete Ziffer. Die rot umrandete Zelle ist die häufigste Verwechslung. |
| Regler k | 10–30 Cluster. Mehr Cluster als Klassen erhöhen die Genauigkeit. |

**Präzisierungen:** Die Zuordnung Cluster → Ziffer wurde mit den wahren Labels auf denselben Daten
gelernt; das ist keine unabhängige Testgenauigkeit. Bei k = 10 bekommt kein Cluster die Ziffer 9
(zwei Cluster werden zu 5). Deshalb ist die größte Verwechslung 9 → 3 (144 Bilder), danach 1 → 8 (99).
Der Notebook-Text nennt nur „1 und 8“.

## 5. Drei Experimente zum Einstieg

1. **Welches k?** Bereich 1, Regler auf 2, 10, 20, 50, 77. Testgenauigkeit der Pipeline: 33,8 % · 93,3 % ·
   96,0 % · 98,0 % · 98,7 % (Baseline 96,9 %). Mit zu wenigen Clustern gehen Informationen verloren;
   ab etwa 30 flacht die Kurve der Kreuzvalidierung ab – das beste k ist nur knapp besser als viele andere.
2. **Mehr ist nicht besser.** Bereich 2, Teilübertragung, Regler auf 5 %, 20 %, 50 %, 100 %: 91,8 % · 91,6 % ·
   91,8 % · 92,9 %. Der Anteil korrekter Labels sinkt (100 % → 93,5 %), die Zahl der Trainingsbilder steigt
   (91 → 1347) – die Testgenauigkeit folgt keinem der beiden allein.
3. **Mehr Cluster als Ziffern.** Bereich 3, k von 10 über 15 auf 20: 74,4 % · 81,8 % · 90,2 %. Erst bei
   k = 20 bekommt auch die 9 einen eigenen Cluster.

## 6. Grenzen

- Ein Datensatz (`load_digits`), keine eigenen Daten.
- Die Gittersuche über k läuft nicht live (294 Fits wären im Browser zu langsam).
- Labels der Repräsentanten kommen aus den Daten; „selbst beschriften“ ist nicht eingebaut.

## 7. Wenn etwas nicht funktioniert

- **„Python konnte nicht gestartet werden“**: Pyodide fehlt oder ist unvollständig. Lokal `npm run build`
  ausführen und `npm run preview` (bzw. `dist/` über einen Webserver) verwenden, dann „Erneut versuchen“.
- **Seite bleibt leer bei Doppelklick auf `index.html`**: `file://` lädt keine Web Worker – einen Webserver benutzen.
- **Eine Zahl weicht vom Notebook ab**: Dann steht die Notebook-Zahl daneben; Hintergrund in [ZAHLEN.md](ZAHLEN.md).
