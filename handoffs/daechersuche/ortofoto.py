"""Farbiges Orthofoto aus der INEGI-Produktficha. Benötigt NumPy."""
import json
import struct
import zlib
import numpy as np
from urllib.request import Request, urlopen


def get(url, start, n):
    if n > 6000000 or start < 0:
        raise ValueError("Größenlimit")
    span = f'{start}-{start+n-1}'
    with urlopen(Request(url, headers={"Range":"bytes="+span}), timeout=30) as r:
        if r.status != 206 or not r.headers["Content-Range"].startswith(f"bytes {span}/"):
            raise ValueError("Keine bestätigte Teilabfrage")
        return r.read(n), int(r.headers["Content-Range"].split("/")[-1])


def member(buf, suffix, limit):
    pos = buf.find(b"PK\x03\x04")
    while pos >= 0:
        n, m, length, extra = struct.unpack_from("<IIHH", buf, pos+18)
        name = buf[pos+30:pos+30+length]
        off = pos+30+length+extra
        if name.lower().endswith(suffix):
            if struct.unpack_from("<H", buf, pos+8)[0] != 8:
                raise ValueError("Kompression abweichend")
            return zlib.decompressobj(-15).decompress(buf[off:],limit)
        pos = buf.find(b"PK\x03\x04",off+n)
    raise ValueError("Archiv unvollständig")


def read(upc, size=3000000):
    api = f"https://www.inegi.org.mx/app/api/productos/interna_v2/ficha/datos?upc={upc}&lang=false"
    with urlopen(api, timeout=20) as r:
        meta = json.loads(r.read(300000))["info"]["generales"]
    url = "https://www.inegi.org.mx"+meta["formatos"][0]["url"]["valor"]
    if not url.startswith("https://www.inegi.org.mx/contenidos/productos/"):
        raise ValueError("Unbekannte Quelle")
    b, total = get(url, 0, size)
    tail, total2 = get(url, total-65536, 65536)
    assert total == total2
    txt = member(tail,b".hdr",3000).decode("latin1")
    info = dict(line.split(None,1) for line in txt.splitlines() if line.strip())
    prj = member(tail,b".prj",3000).decode("latin1")
    assert info["NBANDS"]=="3" and info["NBITS"]=="8" and info["LAYOUT"]=="BIL"
    w = int(info["NCOLS"])
    raw = member(b,b".bil",12000000)
    table = np.frombuffer(raw[:len(raw)//(3*w)*(3*w)],dtype=np.uint8).reshape(-1,3,w).transpose(0,2,1)
    return table, info, prj, total


if __name__ == "__main__":
    table, info, prj, total = read("889463181934")
    region = table[:,4640:5290,:]
    print(total, info, prj)
    print("Ausschnitt", region.shape, "Mediane", np.median(region, axis=(0,1)))
