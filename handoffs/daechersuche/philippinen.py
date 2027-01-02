#!/usr/bin/env python3
"""Kleine Vergleichsprofile aus vier DSM- und RGB-Paaren. GDAL und NumPy.
Urheber in FUNDE.json, contributors of Open Imagery Network, CC BY 4.0
https://creativecommons.org/licenses/by/4.0/ · Auswertung von Ausschnitten.
"""
from urllib.request import Request, urlopen

import numpy as np
from osgeo import gdal, osr

# Name, Höhenraster, Farbraster, Blockspalte und -zeile, lokale Profilspalte,
# zwei halboffene Zeilenintervalle. Alle Raster sind in UTM 51N.
PROBEN = [
    ('Boracay', 27, 24, 39, 53, 512, 100, 250, 560, 780),
    ('Dumaguete', 44, 43, 11, 9, 300, 210, 320, 395, 500),
    ('Lupang Arenda', 206, 207, 12, 10, 660, 235, 280, 315, 355),
    ('Batad', 274, 273, 8, 14, 428, 282, 304, 317, 332),
]
QUELLEN = {
    24: ("https://oin-hotosm-temp.s3.us-east-1.amazonaws.com/69e8249253250d21afed548c/0/69e8249253250d21afed548d.tif",
          723937017),
    27: ("https://oin-hotosm-temp.s3.us-east-1.amazonaws.com/69e8249253250d21afed548c/1/69e8249253250d21afed548f.tif",
          5834933961),
    43: ("https://oin-hotosm-temp.s3.amazonaws.com/5d48ffb6a3b26e00061b1368/0/5d48ffb6a3b26e00061b1369.tif",
          117959108),
    44: ("https://oin-hotosm-temp.s3.amazonaws.com/5d5980cf795da5000701de37/0/5d5980cf795da5000701de38.tif",
          1088733739),
    206: ("https://oin-hotosm-temp.s3.amazonaws.com/5da764c8e845550007306c73/0/5da764c8e845550007306c75.tif",
          1465875307),
    207: ("https://oin-hotosm-temp.s3.amazonaws.com/5dad0cea16c43b00058d0260/0/5dad0cea16c43b00058d0261.tif",
          144061091),
    273: ("https://oin-hotosm-temp.s3.amazonaws.com/5d29ebb07a18fd0005e2978c/0/5d29ebb07a18fd0005e2978d.tif",
          37039194),
    274: ("https://oin-hotosm-temp.s3.amazonaws.com/5d6dd7a2ada25100078c0896/0/5d6dd7a2ada25100078c0897.tif",
          245317968),
}
BUDGET = 19_000_000


def lesen(key, x, y):
    url, total = QUELLEN[key]
    prefix = f"/vsimem/oam-ph-{key}"
    parts = []

    def holen(start, size):
        global BUDGET
        if size <= 0 or start < 0 or start + size > total or size > BUDGET:
            raise ValueError("Unzulässige Datenmenge")
        BUDGET -= size
        span = f"{start}-{start+size-1}"
        request = Request(url, headers={"Range": "bytes=" + span})
        with urlopen(request, timeout=30) as reply:
            if reply.status != 206 or reply.headers.get("Content-Range") != f"bytes {span}/{total}":
                raise ValueError("Server bestätigt den angefragten Ausschnitt nicht")
            data = reply.read(size)
        if len(data) != size:
            raise ValueError("Unvollständige Probe")
        name = f"{prefix}-{start}"
        gdal.FileFromMemBuffer(name, data)
        parts.append(f"<SubfileRegion><Filename>{name}</Filename>"
                     f"<DestinationOffset>{start}</DestinationOffset>"
                     f"<RegionLength>{size}</RegionLength></SubfileRegion>")
        return name

    head = gdal.Open(holen(0, 1000000))
    band = head.GetRasterBand(1)
    if list(band.GetBlockSize()) != [512, 512] or head.GetSpatialRef().GetAuthorityCode(None) != "32651":
        raise ValueError("Raster geändert")
    for row in (y, y+1):
        for col in (x, x+1):
            def tag(field):
                return int(band.GetMetadataItem(f"BLOCK_{field}_{col}_{row}", "TIFF"))
            holen(tag("OFFSET"), tag("SIZE"))
    xml = f"<VSISparseFile><Length>{total}</Length>{''.join(parts)}</VSISparseFile>"
    gdal.FileFromMemBuffer(prefix + ".xml", xml.encode())
    ds = gdal.Open("/vsisparse/" + prefix + ".xml")
    return ds.ReadAsArray(x*512, y*512, 1024, 1024), np.array(ds.GetGeoTransform())


def main():
    gdal.UseExceptions()
    osr.UseExceptions()
    utm, geo = osr.SpatialReference(), osr.SpatialReference()
    utm.ImportFromEPSG(32651)
    geo.ImportFromEPSG(4326)
    geo.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    tr = osr.CoordinateTransformation(utm, geo)
    for name, z_id, rgb_id, x, y, col, a, b, c, d in PROBEN:
        z, gt = lesen(z_id, x, y)
        rgb, rg = lesen(rgb_id, x, y)
        # Beide Raster im gesamten ausgewerteten Profil auf maximal einen Pixel Versatz prüfen.
        for r in (a, d):
            delta = [np.array(gdal.ApplyGeoTransform(t, 512*x+col, 512*y+r)) for t in (rg, gt)]
            if np.linalg.norm(delta[0]-delta[1]) > abs(gt[1]):
                raise ValueError("Lageversatz über einem Pixel")
        stripe = slice(col-2, col+3)
        profile = np.median(z[:, stripe], axis=1)
        peak = int(profile[a:d].argmax()) + a
        en = gdal.ApplyGeoTransform(gt, 512*x+col+.5, 512*y+peak+.5)
        print(name, "Maximum O/N", tr.TransformPoint(*en)[:2], "Zeile", peak)
        print("Profil Anfang/Maximum/Ende (m)", profile[[a, peak, d-1]])
        print("Median RGB", np.median(rgb[:,a:d,stripe], axis=(1,2)))
        for start, stop in ((a,b), (c,d)):
            dist = np.arange(start,stop)*abs(gt[5])
            line = np.polyfit(dist, profile[start:stop], 1)
            rms = np.sqrt(np.mean((profile[start:stop]-np.polyval(line,dist))**2))
            print("Profilneigung (Grad), RMS (m)", round(float(np.degrees(np.arctan(line[0]))),2),
                  round(float(rms),3))
    print("Gelesene Bytes", 19_000_000-BUDGET)


if __name__ == "__main__":
    main()
