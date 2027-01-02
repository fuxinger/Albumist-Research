"""Kleine öffentliche Stichprobe. Python 3 mit GDAL und NumPy. Kein Datenexport."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import numpy as np
from osgeo import gdal, ogr, osr

gdal.UseExceptions()
ROOT = "https://sit.comune.fe.it/"
BOX = "11.6162,44.8282,11.6192,44.8309,EPSG:4326"


def fetch(url, start=None, size=1_500_000):
    args = ["curl", "-fsS", "--max-time", "50", "--max-filesize", str(size)]
    if start is not None:
        args += ["-r", f"{start}-{start+size-1}"]
    data = subprocess.check_output(args + [url])
    if len(data) > size or (start is not None and len(data) != size):
        raise ValueError("Größenabweichung")
    return data


def layer(name, group, n, box=""):
    url = (ROOT + f"geoserverckan/Ferrara/{name}/wfs?service=WFS&version=1.1.0"
           f"&request=GetFeature&typename={group}:{name}&outputformat=application%2Fjson"
           f"&maxFeatures={n}&srsName=EPSG:4326{box}")
    data = json.loads(fetch(url))
    print(name, data["numberMatched"], data["numberReturned"], data["bbox"])
    return data["features"]


def tile(name, directory):
    # Nur TIFF-Kopf und ein komprimierter Block, keine ganze Rasterdatei.
    url = ROOT + f"raster/{name.upper()}/fe_{name}_merged_cog.tif"
    path = Path(directory) / (name + ".tif")
    path.write_bytes(fetch(url, 0, 262144))
    ds = gdal.Open(str(path))
    band = ds.GetRasterBand(1)
    assert band.GetBlockSize() == [512, 512]
    assert ds.GetSpatialRef().GetAuthorityCode(None) == "7791"
    x, dx, _, y, _, dy = ds.GetGeoTransform()
    assert (dx, dy) == (1, -1)
    off, size = (int(band.GetMetadataItem(f"BLOCK_{key}_15_16", "TIFF"))
                 for key in ("OFFSET", "SIZE"))
    assert 0 < size < 2_000_000 and 0 < off < 510_000_000
    print(name, x, y, ds.RasterXSize, ds.RasterYSize, off, size)
    with path.open("r+b") as stream:
        stream.seek(off)
        stream.write(fetch(url, off, size))
    return band.ReadAsArray(15*512, 16*512, 512, 512), x+15*512, y-16*512


def main():
    roofs = layer("Potenziale_solare_edifici_preview", "Ferrara_public", 300)
    homes = layer("Fabbricati_USAGE_preview", "Ferrara", 500, "&bbox="+BOX)
    with TemporaryDirectory() as tmp:
        surface, x, y = tile("dsm", tmp)
        ground, u, v = tile("dtm", tmp)
    assert (u, v) == (x, y)
    wgs = osr.SpatialReference()
    wgs.ImportFromEPSG(4326)
    wgs.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    local = osr.SpatialReference()
    local.ImportFromEPSG(7791)
    transform = osr.CoordinateTransformation(wgs, local)

    def geometry(feature):
        g = ogr.CreateGeometryFromJson(json.dumps(feature["geometry"]))
        g.Transform(transform)
        return g if g.IsValid() else g.Buffer(0)

    buildings = list(map(geometry, homes))
    print("Materialcodes", sorted(set(str(f["properties"]["MATERIALE"]) for f in homes)))
    print("Winkelbereich", np.percentile([f["properties"]["PENDGRADI"] for f in roofs], [0,50,100]))
    rows = []
    for f in roofs:
        g = geometry(f)
        anchor = g.PointOnSurface()
        if not any(h.Contains(anchor) for h in buildings):
            continue
        a, b, c, d = g.GetEnvelope()
        if a < x or b >= x+512 or d > y or c <= y-512:
            continue
        cells = []
        for i in range(int(a-x), int(b-x)+1):
            for j in range(int(y-d), int(y-c)+1):
                p = ogr.Geometry(ogr.wkbPoint)
                p.AddPoint_2D(x+i+0.5, y-j-0.5)
                if g.Contains(p) and min(surface[j,i], ground[j,i]) > -999:
                    cells.append((i, -j, 1, surface[j,i], surface[j,i]-ground[j,i]))
        if len(cells) < 12:
            continue
        data = np.array(cells)
        A = data[:, :3]
        z = data[:, 3]
        coef, _, rank, _ = np.linalg.lstsq(A, z, rcond=None)
        if rank < 3:
            continue
        slope = np.degrees(np.arctan(np.linalg.norm(coef[:2])))
        rmse = np.mean((z-A@coef)**2)**0.5
        row = [np.median(data[:,4]), slope, rmse, f['properties']['PENDGRADI']]
        if len(rows) < 3:
            print(f["id"], len(cells), np.round(row, 2))
        rows.append(row)
    h, pitch, error, reported = np.array(rows).T
    good = (h > 2.5) & (pitch > 10) & (error < 0.4)
    print("Auswertbar, erhöht, davon geneigt und eben", len(h), sum(h>2.5), sum(good))
    print("Mediane Höhe, Neigung, Ebenenfehler (Auswahl)", np.median(np.array(rows)[good], axis=0))
    # Dieselbe Datengrundlage. Nur Konsistenz gegen das Attribut, keine Genauigkeit.
    diff = np.abs(pitch[good] - reported[good])
    if len(diff):
        print("Absolute Differenz zu PENDGRADI, Median und 90. Perzentil", np.percentile(diff, [50, 90]))
        print("Davon höchstens fünf Grad Unterschied", int(np.count_nonzero(diff <= 5)))


if __name__ == "__main__":
    main()
