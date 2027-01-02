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
