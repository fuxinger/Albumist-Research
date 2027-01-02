#!/usr/bin/env python3
"""Dachprobe Sanpatong. Aufruf mit Python 3, GDAL (osgeo) und NumPy.

UR Flood Lab Chiang Mai 2019, contributors of Open Imagery Network, CC BY 4.0
https://creativecommons.org/licenses/by/4.0/ · Dateien und Lizenz in FUNDE.json.
Ausschnitte und Profilauswertung, keine Änderung der Quelldateien.
Es werden nur Header und die erforderlichen TIFF-Blöcke gelesen.
"""
from urllib.request import Request, urlopen

import numpy as np
from osgeo import gdal, osr

ROOT = "https://oin-hotosm-temp.s3.amazonaws.com/"
DATA = {
    "rgb": ("5d050c3673de290005853a91/0/5d050c3673de290005853a92.tif", 840415701),
    "dsm": ("5d05153873de290005853a94/0/5d05153873de290005853a95.tif", 5494810770),
    "dtm": ("5d05156173de290005853a96/0/5d05156173de290005853a97.tif", 236360345),
}
LIMIT = 19_000_000


def sample(key):
    path, total = DATA[key]
    prefix = "/vsimem/sanpatong-" + key
    regions = []
    used = 0

    def load(start, n):
        nonlocal used
        if n <= 0 or start < 0 or start + n > total or used + n > LIMIT:
            raise ValueError("Bereich oder Datenmenge unzulässig")
        interval = f"{start}-{start + n - 1}"
        req = Request(ROOT + path, headers={"Range": "bytes=" + interval})
        with urlopen(req, timeout=30) as resp:
            if resp.status != 206 or resp.headers.get("Content-Range") != f"bytes {interval}/{total}":
                raise ValueError("Server bestätigt den angefragten Ausschnitt nicht")
            data = resp.read(n)
        if len(data) != n:
            raise ValueError("Unvollständige Probe")
        used += n
        name = f"{prefix}-{start}"
        gdal.FileFromMemBuffer(name, data)
        regions.append(f"<SubfileRegion><Filename>{name}</Filename>"
                       f"<DestinationOffset>{start}</DestinationOffset>"
                       f"<RegionLength>{n}</RegionLength></SubfileRegion>")
        return name

    # Nur die festgelegten Fenster lesen. GDAL greift auf lokale Speicherblöcke zu.
    x, y, w, h = (16, 15, 2, 1) if key == "dtm" else (83, 77, 2, 2)
    header = gdal.Open(load(0, 64_000 if key == "dtm" else 1_000_000))
    band = header.GetRasterBand(1)
    if list(band.GetBlockSize()) != [512, 512] or header.GetSpatialRef().GetAuthorityCode(None) != "32647":
        raise ValueError("Unerwartetes Raster")
    for row in range(y, y+h):
        for col in range(x, x+w):
            def tag(field):
                return int(band.GetMetadataItem(f"BLOCK_{field}_{col}_{row}", "TIFF"))
            load(tag("OFFSET"), tag("SIZE"))
    xml = f"<VSISparseFile><Length>{total}</Length>{''.join(regions)}</VSISparseFile>"
    gdal.FileFromMemBuffer(prefix + ".xml", xml.encode())
    ds = gdal.Open("/vsisparse/" + prefix + ".xml")
    print(key, used, "Bytes")
    return ds.ReadAsArray(x*512, y*512, w*512, h*512), np.array(ds.GetGeoTransform())


def main():
    gdal.UseExceptions()
    osr.UseExceptions()
    rgb, rgb_gt = sample("rgb")
    dsm, gt = sample("dsm")
    dtm, dt = sample("dtm")
    if not np.allclose(gt, rgb_gt, rtol=0, atol=1e-8) or not np.allclose(gt[[0,3]], dt[[0,3]]):
        raise ValueError("Unterschiedliche Rasterlage")
    utm, geo = osr.SpatialReference(), osr.SpatialReference()
    utm.ImportFromEPSG(32647)
    geo.ImportFromEPSG(4326)
    geo.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    project = osr.CoordinateTransformation(utm, geo)
    for x in (288, 588):
        sl = slice(x-5, x+6)
        profile = np.median(dsm[:, sl], axis=1)
        peak = int(profile[370:650].argmax()) + 370
        east, north = gdal.ApplyGeoTransform(gt, 83*512+x+.5, 77*512+peak+.5)
        print("Firstkandidat WGS84 (Ost, Nord)", project.TransformPoint(east, north)[:2])
        print("DSM am Maximum", round(float(profile[peak]), 3), "m")
        print("RGB-Median", np.median(rgb[:, 365:650, sl], axis=(1,2)))
        for start, stop in ((365, 500), (570, 650)):
            a, b = np.polyfit(np.arange(start, stop)*abs(gt[5]), profile[start:stop], 1)
            print("Profilneigung (Grad)", round(float(np.degrees(np.arctan(a))), 2))
        col = int((83*512+x+.5)*gt[1]/dt[1]) - 16*512
        for y in (320, peak, 700):
            row = int((77*512+y+.5)*gt[5]/dt[5]) - 15*512
            print("Zeile, Oberfläche, Gelände", y, round(float(profile[y]), 2),
                  round(float(dtm[row,col]), 2))


if __name__ == "__main__":
    main()
