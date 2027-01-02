#!/usr/bin/env python3
"""Lokale RGB-Proben aus FUNDE.json prüfen. Python 3, GDAL und NumPy.
Aufruf: python3 orthoprobe.py probe.tif [weitere.tif ...]
Misst Raster und Maske, führt keine automatische Dachklassifikation aus.
"""
from pathlib import Path
import math
import sys

import numpy as np
from osgeo import gdal


def messen(pfad):
    datei = Path(pfad).resolve(strict=True)
    if not datei.is_file() or datei.stat().st_size > 20_000_000:
        raise ValueError("Keine zulässige lokale Probe")
    ds = gdal.OpenEx(str(datei), gdal.OF_RASTER, allowed_drivers=["GTiff"])
    if ds is None or ds.RasterCount != 3 or ds.RasterXSize * ds.RasterYSize > 200_000_000:
        raise ValueError("Unerwartetes Farbraster")
    farben = [ds.GetRasterBand(i).GetColorInterpretation() for i in [1,2,3]]
    if farben != [gdal.GCI_RedBand, gdal.GCI_GreenBand, gdal.GCI_BlueBand]:
        raise ValueError("Kein RGB")
    ref = ds.GetSpatialRef()
    if not ref or not ref.IsProjected() or not math.isclose(ref.GetLinearUnits(), 1):
        raise ValueError("Kein projiziertes Meterraster")
    maske = ds.GetRasterBand(1).GetMaskBand()
    gueltig = sum(np.count_nonzero(maske.ReadAsArray(
        0, y, ds.RasterXSize, min(256, ds.RasterYSize-y)))
        for y in range(0, ds.RasterYSize, 256))
    _, a, b, _, c, d = ds.GetGeoTransform()
    print(datei.name, ds.RasterXSize, ds.RasterYSize, ref.GetName(), "RGB",
          gueltig, "Pixel laut Maske,", round(gueltig*abs(a*d-b*c), 1), "m² im Raster")


if __name__ == "__main__":
    gdal.UseExceptions()
    for arg in sys.argv[1:]:
        messen(arg)
