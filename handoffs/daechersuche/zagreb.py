#!/usr/bin/env python3
"""python3 zagreb.py donji.zip [donji.geojson] bzw. python3 zagreb.py gornji.zip
GDAL mit Python-Bindings und OpenFileGDB erforderlich. Kein Netzzugriff.
Sucht geneigte obere Flächen, zählt je Objekt nur den ersten Treffer.
Die Schwellen sind ein Suchfilter, keine amtliche Dachklassifikation.
"""
import json
import math
import sys
import zipfile
from pathlib import Path
from osgeo import ogr

ogr.UseExceptions()


def punktwolke(geom):
    if geom.GetPointCount():
        yield from geom.GetPoints()
    else:
        for i in range(geom.GetGeometryCount()):
            yield from punktwolke(geom.GetGeometryRef(i))


def flaechen(geom):
    if geom.GetGeometryName() in ("POLYGON", "TRIANGLE"):
        yield geom
    else:
        for i in range(geom.GetGeometryCount()):
            yield from flaechen(geom.GetGeometryRef(i))


def oben(geom, zmax):
    for i, poly in enumerate(flaechen(geom)):
        ring = poly.GetGeometryRef(0)
        p = ring.GetPoints()
        z = [v[2] for v in p]
        if max(z) - min(z) < 0.20 or abs(max(z) - zmax) > 0.15:
            continue
        # Planfläche lokal in m². Senkrechte Wände und degenerierte
        # Polygone haben im Grundriss praktisch keine Fläche.
        area = poly.GetArea() * 111195**2 * math.cos(math.radians(p[0][1]))
        if area >= 1:
            return [i, round(area, 3), round(min(z), 3), round(max(z), 3)]


def messen(path):
    if path.stat().st_size > 20_000_000:
        raise ValueError("Über 20 MB")
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as archive:
            root, = {s.split("/")[0] for s in archive.namelist() if ".gdb/" in s}
        path = f"/vsizip/{path.resolve()}/{root}"
    ds = ogr.Open(str(path))
    layer = ds.GetLayer(0)
    if layer.GetSpatialRef().GetAuthorityCode(None) != "4326":
        raise ValueError("EPSG:4326 erwartet")
    w, e, s, n = layer.GetExtent()
    out = {"bbox": [w, s, e, n], "objekte": 0, "nur_null_z": 0,
           "mit_geneigter_oberflaeche": 0, "beispiel": None}
    for feature in layer:
        geom = feature.GetGeometryRef()
        out["objekte"] += 1
        if all(len(p) < 3 or p[2] == 0 for p in punktwolke(geom)):
            out["nur_null_z"] += 1
            continue
        hit = oben(geom, feature.GetField("Z_Max"))
        if hit:
            out["mit_geneigter_oberflaeche"] += 1
            if out["beispiel"] is None:
                out["beispiel"] = [feature.GetFID(), *hit]
    return out


if __name__ == "__main__":
    for name in sys.argv[1:]:
        print(json.dumps(messen(Path(name)), ensure_ascii=False))
