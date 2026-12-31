# Fernsicht für Albumist

Auf einem Rechner mit Python 3, NumPy und Pillow ausführen. Für die einmalige Aufbereitung der GEBCO-Datei kommt GDAL hinzu. Der Paketbauer selbst liest lokale Dateien.

```sh
python3 -m unittest discover -s kampagnen/welt/ferne -v
python3 kampagnen/welt/ferne/kamera.py
```

## Drei Probebilder reproduzieren

Die öffentlichen NASA- und GEBCO-Quellen stehen im [Übergabebericht](../../../handoffs/chatgpt-FERNSICHT-1.md). Das NASA-JPEG mit 21.600 × 10.800 Pixeln als `nasa-juli.jpg` ablegen. GDAL mittelt für diese Probe die Farbdatei auf 10.800 × 5.400 und liest bei GEBCO ausschließlich die gewählte COG-Übersicht mit 5.400 × 2.700.

```sh
gdal_translate -of JPEG -r average -outsize 10800 5400 -co QUALITY=94 \
  nasa-juli.jpg nasa-10800.jpg
GDAL_HTTP_TIMEOUT=10 GDAL_DISABLE_READDIR_ON_OPEN=EMPTY_DIR GDAL_HTTP_MULTIRANGE=SERIAL \
  gdal_translate -ovr 3 -outsize 5400 2700 \
  /vsicurl/https://data.source.coop/ausantarctic/gebco/GEBCO_2025.tif gebco-5400.tif
python3 - <<'PY'
import numpy as np
from PIL import Image

with Image.open("gebco-5400.tif") as image:
    heights = np.asarray(image).astype(np.float32)
heights[heights == -32767] = np.nan
np.save("gebco-5400.npy", heights)
PY
printf '%s\n' '[[46.85,9.53],[46.49,11.35]]' > alpen.json
python3 kampagnen/welt/ferne/fernsicht.py \
  --places alpen.json --color nasa-10800.jpg --height gebco-5400.npy --output fernpaket
python3 kampagnen/welt/ferne/probebilder.py fernpaket probebilder
```

Die Beispiele zeigen den Kugelschnitt, den Farbausschnitt und eine Dunstprobe am Rechner. Die Bildvorschau zeichnet mit einer Kugel ohne Höhenversatz. Die vom Paketbauer exportierte Höhe wurde separat als PNG geprüft. Der Alpenblick nutzt das erste Streckenfenster, die anderen Ansichten verwenden die Weltfarbe. Bei den Alpen liefert das für die Probe verwendete Farbraster rund 2,5 km je Texel in Ost-West-Richtung und 3,7 km in Nord-Süd-Richtung. Es wirkt entsprechend weich.

## Paket lesen

Eingaben sind geordnete `[Breite, Länge]`-Paare in Grad und zwei globale equirektangulare 2:1-Raster mit Zellzentren, Norden oben. Die Höhendatei enthält Meter relativ zum Meeresspiegel und `NaN` für fehlende Werte. Der Paketbauer erlaubt unterschiedliche Eingabeauflösungen. Die Quelldateien bleiben außerhalb des Repos.

- `earth.jpg` und `earth-height.png` decken die gesamte Welt ab. Jedes Streckenfenster unter 310 km hat ein eigenes JPEG und Höhen-PNG. Bei Sprungstrecken steht `mode: jump` im Manifest. `leg` ist der nullbasierte Index der Abfahrt.
- `manifest.json` hat je Fenster Lage, Achsen, Randkoordinaten, Pixelmaße und Dateigrößen. Die `x_axis_xyz` zeigt entlang der Reise. Die Bildzeilen laufen von positivem zu negativem lokalem y. Der Aufrufer adressiert Texturen an Pixelzentren.
- In den 16-Bit-PNGs steht 0 für eine Lücke, 32768 für 0 m und ein negativer Höhenwert als Code kleiner als 32768. Höhenwerte mit einem 16-Bit-Decoder lesen, etwa in einen `R16UI`-Puffer für manuelle Interpolation. Aus dem Browser-Bilddecoder nur dann übernehmen, wenn die 16-Bit-Werte nachweisbar erhalten bleiben. Das Meer liegt für die Oberfläche bei 0 m, die Tiefenwerte bleiben im Paket.
- Pro Reise sind höchstens 5.000.000 Bytes für die Fenster einschließlich Manifest zulässig. Der Paketbauer verkleinert bei Bedarf alle Fenster gemeinsam. Die Weltdateien haben separat höchstens 15.000.000 Bytes. Wenn ein Paket auch mit 128 × 64 Streckenfarbpixeln zu groß bleibt, bricht das Programm mit einer Fehlermeldung ab und veröffentlicht kein halbfertiges Verzeichnis.
- Die Übergangsfunktionen passen passpunktgleiche Nah- und Ferndaten im linearen Farbraum an und messen eine sichtbare Kante. Die Integration auf dem iPhone benötigt als zusätzliche Eingabe den echten Sentinel-2-Überlappungsstreifen.
