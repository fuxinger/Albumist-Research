#!/usr/bin/env python3
"""Teil 49. Nur lokale Dateien bis 20 MB, Quellen und URLs in FUNDE.json.

python3 indien.py zensus hlpca-full.csv
python3 indien.py bhopal 121097.tif 121164.tif
python3 indien.py bhavanipuram bhava_dem.tif
python3 indien.py singhnagar vja.tif

Die drei Rasterbefehle brauchen GDAL mit Python-Bindings und NumPy.
Alle Fenster haben nullbasierte Pixelkoordinaten (x,y) ab links oben.
"""
import argparse
import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path


def zensus(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        reader = csv.reader(src)
        header = next(reader)
        if header[22:31] != ["Material_Roof_" + k for k in
                             "GTBW PP HMT MMT BB SS GMAS Concrete AOM".split()]:
            raise ValueError("Unerwartete Spalten für die neun Dachmaterialien")
        seen, districts, sums = set(), set(), []
        for n, row in enumerate(reader, 2):
            key = row[0], row[2], row[9]
            if len(row) != len(header) or key in seen or row[9] not in ("Urban", "Rural", "Total"):
                raise ValueError(f"Zeile {n} prüfen")
            seen.add(key)
            districts.add(key[:2])
            values = list(map(Decimal, row[22:31]))
            total = sum(values)
            if min(values) < 0 or max(values) > 100 or abs(total - 100) > Decimal("0.45"):
                raise ValueError(f"Ungültige Anteile in Zeile {n}")
            sums.append(total)
            if row[3] in ("North Goa", "Jaipur", "Pune", "New Delhi", "Ernakulam"):
                print(n, row[3], row[9], "Ziegel (%)", values[2]+values[3], "Beton (%)", values[7])
        print(len(seen), "Zeilen", len(districts), "Distrikte",
              Counter(k[2] for k in seen), "Summen (%)", min(sums), max(sums))


def raster(name, paths):
    import numpy as np
    from osgeo import gdal
    gdal.UseExceptions()
    ds = gdal.Open(str(paths[0]))
    shape = (ds.RasterXSize, ds.RasterYSize, ds.RasterCount)
    expected = {"bhopal": (2048, 2048, 1), "bhavanipuram": (640, 640, 2),
                "singhnagar": (3472, 7859, 3)}
    if shape != expected[name]:
        raise ValueError("Rastergröße oder Bandzahl weicht ab")
    if name == "singhnagar":
        print(shape, "RGB-Mittel 50 × 50 ab (1900,4350)",
              ds.ReadAsArray(1900, 4350, 50, 50).mean(axis=(1, 2)).round(2),
              "gültige Pixel", np.count_nonzero(ds.GetRasterBand(1).GetMaskBand().ReadAsArray()))
        return
    z = ds.GetRasterBand(1).ReadAsArray()
    if name == "bhopal":
        labels = gdal.Open(str(paths[1]))
        mask = labels.GetRasterBand(1).ReadAsArray()
        if z.shape != mask.shape or ds.GetGeoTransform() != labels.GetGeoTransform():
            raise ValueError("Klassen und Höhen passen nicht zusammen")
        print("Klasse 4", np.count_nonzero(mask == 4), "Pixel")
        coords = [(400, 1700), (400, 1860), (400, 1980), (996, 40), (996, 400)]
    else:
        mask = ds.GetRasterBand(2).ReadAsArray()
        coords = [(285, 165), (290, 65), (150, 410), (310, 476), (300, 371)]
    for x, y in coords:
        box = np.s_[y-8:y+9, x-8:x+9]
        if (mask[box] != (4 if name == "bhopal" else 255)).any() or not np.isfinite(z[box]).all():
            raise ValueError(f"Maske oder Werte prüfen bei {x}, {y}")
        print(x, y, "Median 17 × 17", round(float(np.median(z[box])), 3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("messung", choices=["zensus", "bhopal", "bhavanipuram", "singhnagar"])
    parser.add_argument("dateien", type=Path, nargs="+")
    args = parser.parse_args()
    if len(args.dateien) != (2 if args.messung == "bhopal" else 1):
        parser.error("Passende Dateien in der angegebenen Reihenfolge übergeben")
    if any(p.stat().st_size > 20_000_000 for p in args.dateien):
        parser.error("Probe über 20 MB")
    if args.messung == "zensus":
        zensus(args.dateien[0])
    else:
        raster(args.messung, args.dateien)
