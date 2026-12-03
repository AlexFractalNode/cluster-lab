import type { Stage, View } from './types'

// Texts for the tabs, the stage switch and the help dialog.

export const viewLabels: Record<View, string> = {
  preprocess: '1 · Vorverarbeitung',
  semi: '2 · Semi-supervised',
  unsupervised: '3 · Ohne Labels',
}

export const stageLabels: Record<Stage, { short: string, long: string }> = {
  random: { short: '50 beliebige', long: '50 beliebige (die ersten 50) Trainingsbilder beschriftet' },
  representatives: { short: 'Repräsentanten', long: '50 Repräsentanten beschriftet (je Cluster das zentrumsnächste Bild)' },
  full: { short: 'volle Übertragung', long: 'Label jedes Repräsentanten auf seinen ganzen Cluster übertragen' },
  partial: { short: 'Teilübertragung', long: 'Label nur auf die zentrumsnächsten Punkte je Cluster übertragen' },
}

export interface HelpText {
  title: string
  intro: string
  items: [string, string][]
}

export const helpTexts: Record<View, HelpText> = {
  preprocess: {
    title: 'Bereich 1 – Clustering als Vorverarbeitung',
    intro: 'K-Means ersetzt jedes 8×8-Ziffernbild (64 Pixel) durch seine k Abstände zu den k Clusterzentren. Auf diesen neuen Merkmalen lernt eine logistische Regression die Ziffern.',
    items: [
      ['Regler k', 'Anzahl der Cluster und damit der neuen Merkmale (2–99). Jede Änderung trainiert KMeans und die Regression neu – live im Browser.'],
      ['Baseline / Pipeline', 'Testgenauigkeit der Regression auf den rohen Pixeln gegenüber der Pipeline KMeans → Regression.'],
      ['Fehlerreduktion', '1 − (Fehler Pipeline / Fehler Baseline). Beispiel k = 50: 1 − 0,02/0,0311 = 35,7 %.'],
      ['Vom Bild zu k Abständen', 'Ein Testbild und die k Abstände, die die Pipeline daraus macht. Kurze Balken = nahes Zentrum.'],
      ['Kurve über k', 'Mittlere Genauigkeit der 3-fachen Kreuzvalidierung für k = 2…99, vorberechnet mit dem Notebook-Code (GridSearchCV, 294 Fits). Das beste k wird über die Klassifikationsgüte gewählt, nicht über Elbow oder Silhouette.'],
    ],
  },
  semi: {
    title: 'Bereich 2 – Semi-supervised Learning',
    intro: 'Nur 50 Bilder dürfen beschriftet werden. Welche man beschriftet und wie man die Labels weitergibt, entscheidet über die Testgenauigkeit.',
    items: [
      ['50 beliebige', 'Die ersten 50 Trainingsbilder werden beschriftet (wie im Notebook, Zelle 118).'],
      ['Repräsentanten', 'KMeans mit 50 Clustern; je Cluster wird das Bild beschriftet, das dem Zentrum am nächsten liegt.'],
      ['Volle Übertragung', 'Jedes Trainingsbild bekommt das Label des Repräsentanten seines Clusters.'],
      ['Teilübertragung', 'Nur die zentrumsnächsten Bilder je Cluster (Perzentil-Regler) bekommen das Label. Die übertragenen Labels stimmen dann fast alle – die Testgenauigkeit steigt dadurch aber nicht automatisch, weil weniger Trainingsdaten übrig bleiben.'],
      ['Label aus den Daten', 'Das Lab nimmt als Label der Repräsentanten die wahren Labels (y_train). Das simuliert einen Menschen, der richtig beschriftet. Die im Notebook von Hand getippten Labels passen nur zu genau einer Clusterreihenfolge.'],
      ['Treppe', 'Testgenauigkeit aller bereits berechneten Stufen. Die Achse beginnt bei 70 %.'],
    ],
  },
  unsupervised: {
    title: 'Bereich 3 – Ziffern ohne Labels finden',
    intro: 'KMeans(10, random_state=0) gruppiert alle 1797 Bilder, ohne die Labels zu kennen. Die Zentren sehen aus wie „typische“ Ziffern.',
    items: [
      ['Zentren', 'Jedes Clusterzentrum als 8×8-Bild, darunter die häufigste wahre Ziffer im Cluster.'],
      ['Genauigkeit', 'Anteil der Bilder, deren Cluster-Ziffer stimmt. Die Zuordnung Cluster → Ziffer wurde mit den wahren Labels auf denselben Daten gelernt – das ist keine unabhängige Testgenauigkeit.'],
      ['Verwechslungsmatrix', 'Zeilen = wahre Ziffer, Spalten = zugeordnete Ziffer. Bei k = 10 bekommt kein Cluster die Ziffer 9: Alle Neunen landen woanders, die meisten bei 3. Danach folgt 1 → 8 (Notebook-Text: „1 und 8“).'],
      ['Regler k', '10–30 Cluster. Mehr Cluster als Klassen erhöhen die Genauigkeit; zwei Cluster können dieselbe Ziffer bekommen.'],
    ],
  },
}
