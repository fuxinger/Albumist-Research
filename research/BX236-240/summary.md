# Messwerte (kompakt, gerundet)
Erster Versuch, 104 simulierte Bibliotheken, 114 Parametereinstellungen, 416 Bibliothek/Arm-Zeilen.
| Verfahren | Test F1 | Stress F1 |
|---|---:|---:|
| Zeit Single | .8558 | .5066 |
| Kombiniert Single | .9320 | .4769 |
| Kombiniert Complete | .8700 | .4710 |
| Adjacent | .8558 | .5033 |

Zweiter Versuch: 48 neue gemischte Entwicklungsbibliotheken, 40 normale + 40 Stress-Holdouts, 330 Parametereinstellungen. Alle Baselines neu abgestimmt.
| Verfahren | Normal F1 | Stress F1 | Stress Precision | Stress Recall |
|---|---:|---:|---:|---:|
| Zeit Single | .8701 | .4949 | .5639 | .4754 |
| Kombiniert Single | .8954 | .5148 | .8583 | .4058 |
| Kombiniert Complete | .8610 | .6510 | .8939 | .5254 |
| Adjacent | .8701 | .4963 | .5980 | .4638 |
| Adaptiv Single | .9132 | .5377 | .8572 | .4292 |
| Adaptiv Complete | .8831 | .7423 | .7537 | .7425 |
Adaptiv Complete verbessert Stress-F1 um .0913 gegenüber stärkster neuer Baseline, aber vermischte Cluster pro Bibliothek 1.75 statt .625; keine Produktentscheidung. Generierte Merkmale, keine neuronalen Bildmerkmale.
Unabhängige Prüfung: 416 + 480 = 896 Zeilen, 114816 + 132480 = 247296 Paarentscheidungen (nicht unabhängige Stichproben); alle Metriken und ausgewählte Grid-Maxima bestätigt.
Rohdaten-SHA256: results.json 014f286542581bf5d4172d978422a63e96d787fdf8fe703520115fa9e6da6d3a; iteration2.json 672c97d6de28880c3118189c0bcd9c077ddeea8e1117485b700e1b68de195c9c. Im externen BX240-Master.
