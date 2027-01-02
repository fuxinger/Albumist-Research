"""Liest eine OAM-Originalkachel, kein Download des Gesamtbilds. Benötigt NumPy und Pillow."""
import io
import json
from pathlib import Path
import struct
import sys
import zlib
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image


def lesen(url, start, n):
    if not url.startswith(("https://oin-hotosm-temp.s3.amazonaws.com/",
                           "https://oin-hotosm-temp.s3.us-east-1.amazonaws.com/")) or not 0 < n <= 2000000:
        raise ValueError("Keine zulässige Kachel")
    span = f"{start}-{start+n-1}"
    with urlopen(Request(url, headers={"Range":"bytes="+span}), timeout=30) as r:
        if r.status != 206 or not r.headers["Content-Range"].startswith("bytes "+span+"/"):
            raise ValueError("Server bestätigt Teilstück nicht")
        b = r.read(n)
        if len(b) != n:
            raise ValueError("Unvollständige Kachel")
        return b


def probe(url, x=None, y=None):
    b = lesen(url, 0, 524288)
    if b[:4] not in (b"II*\0", b"II+\0"):
        raise ValueError("Nur Little-Endian-TIFF")
    big = b[2] == 43
    pos = struct.unpack_from("<Q" if big else "<I", b, 8 if big else 4)[0]
    count = struct.unpack_from("<Q" if big else "<H", b, pos)[0]
    pos += 8 if big else 2
    tags = {}
    for i in range(count):
        tag, typ, n, val = struct.unpack_from("<HHQQ" if big else "<HHII", b, pos)
        pos += 20 if big else 12
        tags[tag] = typ, n, val

    def feld(k, idx=0):
        typ, n, offset = tags[k]
        if idx >= n:
            raise ValueError("Kachel fehlt")
        if n == 1:
            return offset
        fmt = {3:"<H", 4:"<I", 16:"<Q"}[typ]
        return struct.unpack_from(fmt, b, offset + idx * struct.calcsize(fmt))[0]

    if feld(322) != 512 or feld(323) != 512 or feld(284) != 1:
        raise ValueError("Kachelformat unerwartet")
    w, h = feld(256), feld(257)
    if x is None:
        x, y = w//1024, h//1024
    idx = y*((w+511)//512)+x
    data = lesen(url, feld(324,idx), feld(325,idx))
    if feld(259) == 7 and feld(277) == 3:
        _, n, off = tags[347]
        jpg = b[off:off+n-2] + data[2:]
        a = np.array(Image.open(io.BytesIO(jpg)).convert("RGB"))
    elif (big and feld(259)==8 and feld(317)==3 and feld(277)==4
          and tags[258][2]==0x0020002000200020 and tags[339][2]==0x0003000300030003):
        raw = zlib.decompressobj().decompress(data, 4194305)
        if len(raw) != 4194304:
            raise ValueError("Unerwartete Größe")
        arr = np.frombuffer(raw, dtype=np.uint8).reshape(512,-1,4)
        tmp = arr.cumsum(axis=1, dtype=np.uint8)
        a = tmp.reshape(512,4,512,4).transpose(0,2,3,1).copy().view(">f4")[:,:,:3,0]
    elif feld(259) == 8 and feld(317) in (2,3):
        raw = zlib.decompressobj().decompress(data, 1048577)
        if len(raw) != 1048576:
            raise ValueError("Unerwartete Größe")
        arr = np.frombuffer(raw, dtype=np.uint8)
        if feld(317)==2 and feld(277)==4:
            a = arr.reshape(512,512,4).cumsum(axis=1,dtype=np.uint8)[:,:,:3]
        elif feld(317)==3 and feld(258)==32 and feld(339)==3:
            tmp = arr.reshape(512,-1).cumsum(axis=1,dtype=np.uint8)
            a = tmp.reshape(512,4,512).transpose(0,2,1).copy().view(">f4")[:,:,0]
        else:
            raise ValueError("Unerwarteter Datentyp")
    else:
        raise ValueError("Unbekannte Komprimierung")
    valid = a[np.isfinite(a)]
    return dict(x=x,y=y,probe_bytes=len(b)+len(data),raster=[w,h],min=float(valid.min()),
                max=float(valid.max()),median=float(np.median(valid))), a


if __name__ == "__main__":
    for f in json.loads(Path(sys.argv[1]).read_text())["funde"]:
        if f.get("kontrolle") == "luftprobe.py FUNDE.json":
            m = f["messung"]
            print(f["ort"], probe(f["datei"], m["x"], m["y"])[0], flush=True)
