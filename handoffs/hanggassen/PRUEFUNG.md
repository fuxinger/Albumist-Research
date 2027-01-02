# Teil 58 · Nachstellen

Basis `a231r/programm/` auf `main` bei `7b1f1e649ce7a9556d9b84e8f991a83e5635a460`. Nur auf genau diesem Stand in einer separaten Kopie anwenden. Der Patch enthält ausschließlich Ergänzungen ohne Kontext. Vom Wurzelverzeichnis dieser Kopie mit absolutem Pfad `T` zu diesem Testordner und `D` zu den sechs Quelldateien arbeiten. Für den Vorhervergleich die beiden Patchbefehle auslassen.

```sh
git apply --unidiff-zero --directory=a231r/programm --check "$T/hanggassen.patch"
git apply --unidiff-zero --directory=a231r/programm "$T/hanggassen.patch"
cd a231r/programm
export PYTHONPATH="$PWD/regeln:$PWD/welt" NUMBA_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
python -m pytest -q "$T/test_hanggassen.py" regeln/test_{hangdach,gruener_hang,gassenlicht,strassenlage,strassenlage_brueckenkopf}.py
python "$T/waende.py"
python "$T/messen.py" "$D"
python "$T/ort.py"
```

GeoBasis NRW, [DGM1](https://www.opengeodata.nrw.de/produkte/geobasis/hm/dgm1_tiff/) und [LoD2](https://www.opengeodata.nrw.de/produkte/geobasis/3dg/lod2_gml/), [DL-DE Zero 2.0](https://www.govdata.de/dl-de/zero-2-0). URLs und SHA-256 in `quellen.json`, Einzelmessungen in `messwerte.json`. Python 3.12, NumPy 2.3.5, SciPy 1.17, Numba 0.68.1, Shapely 2.2, OpenCV 5.1, Rasterio 1.5.2, PyArrow 25, pytest 9.2.

## Gegenprobe zu den Wänden

In drei eigenen Kopien vergleichen. Die erste bleibt beim oben genannten Ursprung. Auf die zweite den [ersten Patch](https://github.com/fuxinger/Albumist-Research/blob/e8ecaadef9e607806e7ae2626513a037d28d1fa1/handoffs/hanggassen/hanggassen.patch) anwenden, auf die dritte nur den aktuellen Patch. In jeder Kopie `PYTHONPATH` neu setzen, immer die **neuen** Prüfprogramme verwenden.

```sh
python "$T/test_fassade.py"
python -m pytest -q "$T/test_fassade.py"
PYTHONPATH="$T:$PYTHONPATH" python - <<'PY'
from waende import bauen_netz, stadt
import numpy as np
import shapely
h, b = stadt()
a = bauen_netz(h, b)
print(a['haus'][:len(h), :2].sum(1).tolist())
print([float(b(*shapely.get_coordinates(shapely.segmentize(p.exterior, .25)).T).max()) for p, _ in h])
PY
```

Der erste Aufruf erzeugt je Stand die zehn Messzeilen in `fassaden.json`. Dessen letzter Abschnitt enthält zusätzlich die Traufen der 144 langen Häuser vor und nach der Korrektur. Alte Traufen auch gegen die **neuen** Maxima der Randhöhe prüfen. Die reinen Bodenmessungen in `messwerte.json` bleiben gültig. Die dortige kombinierte Zeitmessung gehört zum ersten Patch.

Die Reihe besteht aus 5 × 5 Häusern von 12 × 12 m mit 4 m Abstand. Gemessen wird das Haus in der Mitte. Das freie Haus steht unmittelbar auf der mathematischen Ebene, die Reihe auf dem über `richten` erzeugten Boden im 0,5-m-Raster. Mit dem ersten Patch scheitern die Tests für Traufe, Sockel und Reihenzahl. Die Ebene besteht bereits vorher. Im neuen Stand bestehen alle vier Tests. Die ergänzte Stufenprobe prüft bei einer 8 m hohen Einzelspitze durch ein 5 m hohes Haus die feste Dachhöhe und eine geschlossene Teilwand. Die Spitze ragt hier zwangsläufig über das Dach. Die frühere Forderung, selbst in diesem Fall das ganze Haus auf die Spitze zu setzen, widersprach dem festen Dachbezug.

Die Wandprüfung liest die Dreiecke und die tatsächlich zugeordneten Fassadenzeilen. Sie vergleicht den unteren Bezug jeder Fensterwand mit der maximalen Bodenhöhe über die ganze Breite. In der Zehnerprobe werden 241 Stellen je Abschnitt geprüft, an den langen Häusern höchstens 5 cm Abstand. Der Sockel reicht vom tiefsten Rand bis zum Geschossbeginn. Die Brüstung unter dem Fensterglas gehört zum Geschoss. Brandwände und fensterlose Teilwände bleiben bei dieser Zählung außen vor. Keine Aussage über einzelne im Film sichtbare Fenster, zufällig ausgelassene Fenster oder Spezialfassaden.

Die 40. Perzentile der ehemaligen Hausplatten liegen am Übergang zum Zeichner nicht mehr vor. Bei Relief und einem Nachbarn in höchstens 8 m Entfernung schätzt der Patch sie an 144 gleichmäßig verteilten Proben im Begrenzungsrechteck. Punkte außerhalb des Grundrisses fallen weg. Das ist eine Näherung, vor allem bei Höfen, schmalen Gassen, unregelmäßigen Flächen und anderen Rasterweiten. Die Korrektur lässt das ursprüngliche Mindestmaß für freie Flachdächer bestehen. An Einzelstufen und sehr kurzen Wänden können die Anforderungen an Sockel und ganze Fenster gleichzeitig unerfüllbar sein.
