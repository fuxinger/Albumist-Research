"""Liest ein TIFF-Verzeichnis und eine 512er Mittelkachel pro angegebener Capella-Szene."""
from array import array
import json
from pathlib import Path
import struct
import sys
from urllib.request import urlopen, Request
import zlib


def bereich(url, start, n):
    if not url.startswith("https://capella-open-data.s3.amazonaws.com/data/") or not 0 < n <= 1_000_000:
        raise ValueError("Quelle oder Größe unerwartet")
    span = f"{start}-{start + n - 1}"
    with urlopen(Request(url, headers={"Range": "bytes=" + span}), timeout=25) as r:
        if r.status != 206 or not r.headers["Content-Range"].startswith("bytes " + span + "/"):
            raise ValueError("Kein begrenztes Teilstück")
        b = r.read(n)
        if len(b) != n:
            raise ValueError("Unvollständige Probe")
        return b, int(r.headers["Content-Range"].split("/")[-1])


def pruefe(url):
    b, total = bereich(url, 0, 262144)
    if b[:4] not in (b"II*\0", b"II+\0"):
        raise ValueError("Unerwartetes TIFF")
    big = b[2] == 43
    pos = struct.unpack_from("<Q" if big else "<I", b, 8 if big else 4)[0]
    count = struct.unpack_from("<Q" if big else "<H", b, pos)[0]
    pos += 8 if big else 2
    tags = {}
    for i in range(count):
        tag, typ, n, val = struct.unpack_from("<HHQQ" if big else "<HHII", b, pos)
        pos += 20 if big else 12
        tags[tag] = typ, n, val
    if [tags[k][2] for k in (258, 259, 277, 317, 322, 323, 339)] != [16, 8, 1, 1, 512, 512, 1]:
        raise ValueError("Nur UInt16, 512er Kacheln, DEFLATE ohne Prädiktor")
    w, h = tags[256][2], tags[257][2]
    idx = (h // 1024) * ((w + 511) // 512) + w // 1024

    def feld(k):
        typ, n, offset = tags[k]
        if idx >= n:
            raise ValueError("Kachel fehlt")
        fmt = {4: "<I", 16: "<Q"}[typ]
        return struct.unpack_from(fmt, b, offset + idx * struct.calcsize(fmt))[0]

    start, size = feld(324), feld(325)
    teil, check = bereich(url, start, size)
    if total != check:
        raise ValueError("Dateigröße geändert")
    raw = zlib.decompressobj().decompress(teil, 524289)
    if len(raw) != 524288:
        raise ValueError("Falsche Kachelgröße")
    arr = array("H", raw)
    if sys.byteorder == "big":
        arr.byteswap()
    return dict(bytes=total, raster=[w,h], kachel_index=idx, probe_bytes=len(b)+size,
                pixel_ueber_null=len(arr)-arr.count(0), min_raw=min(arr), max_raw=max(arr))


if __name__ == "__main__":
    for f in json.loads(Path(sys.argv[1]).read_text())["funde"]:
        if f.get("urheber") == "Capella Space":
            print(f["ort"], pruefe(f["datei"]), flush=True)
