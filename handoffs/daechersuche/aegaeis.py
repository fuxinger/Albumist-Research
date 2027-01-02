"""Gezielte OAM-Probe, Python 3 mit GDAL und NumPy. Keine Bilder speichern."""
from pathlib import Path
import tempfile
import subprocess
import numpy as np
from osgeo import gdal, osr

gdal.UseExceptions()
ROOT = "https://oin-hotosm-temp.s3."
URL = {
    "Ios": "us-east-1.amazonaws.com/66e9db687bec8a000175b6d5/0/66e9db687bec8a000175b6d6.tif",
    "Ios RGB": "us-east-1.amazonaws.com/66e583d5cd0baa0001b62163/0/66e583d5cd0baa0001b62164.tif",
    "Kreta": "amazonaws.com/5f09be8c577f160006c1ab66/0/5f09be8c577f160006c1ab67.tif",
    "Kreta RGB": "amazonaws.com/5f09be59577f160006c1ab64/0/5f09be59577f160006c1ab65.tif",
    "Bozcaada": "amazonaws.com/613bb20418b2fb000574fb75/0/613bb20418b2fb000574fb76.tif",
}


def measure(name, bx, by):
    def part(start, size):
        if not (0 < size <= 1_500_000 and 0 <= start < 3_000_000_000):
            raise ValueError("Bereich")
        data = subprocess.check_output(["curl", "-fsS", "--max-time", "50",
            "--max-filesize", str(size), "-r", f"{start}-{start+size-1}", ROOT+URL[name]])
        if len(data) != size:
            raise ValueError("Antwortlänge")
        return data

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"probe.tif"
        path.write_bytes(part(0, 524288))
        ds = gdal.Open(str(path))
        band = ds.GetRasterBand(1)
        assert band.GetBlockSize() == [512,512]
        off, size = (int(band.GetMetadataItem(f"BLOCK_{k}_{bx}_{by}", "TIFF"))
                     for k in ("OFFSET","SIZE"))
        with path.open("r+b") as out:
            out.seek(off)
            out.write(part(off, size))
        a = ds.ReadAsArray(512*bx,512*by,512,512)
        print(name, ds.RasterXSize, ds.RasterYSize, a.shape, a.dtype, size+524288)
        if name != "Ios":
            print("RGB-Mediane", np.median(a, axis=(1,2)))
            return
        local = ds.GetSpatialRef()
        target = osr.SpatialReference()
        target.ImportFromEPSG(4326)
        target.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
        transform = osr.CoordinateTransformation(local, target)
        for label, x, y in (("Dach",423,128),("Gasse",214,369)):
            win = a[y-30:y+31,x-30:x+31]
            p = gdal.ApplyGeoTransform(ds.GetGeoTransform(),512*bx+x+.5,512*by+y+.5)
            print(label, transform.TransformPoint(*p)[:2], np.percentile(win,[5,50,95]))


if __name__ == "__main__":
    for key, x, y in [("Ios",36,33),("Ios RGB",36,33),("Kreta",13,26),
                      ("Kreta RGB",26,52),("Bozcaada",13,8)]:
        measure(key,x,y)
