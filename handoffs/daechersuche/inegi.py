"""NumPy. INEGI, E14A39b4, Ausgabe 2020. Eigene Auswertung des Nordrands."""
from urllib.request import Request, urlopen
import struct
import zlib
import numpy as np

url = ("https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/"
       "bvinegi/productos/geografia/imagen_cartografica/1_10_000/lidar/1_5m/Superficie/889463843191_b.zip")


def get(start, size):
    span = f"{start}-{start+size-1}"
    if size > 1048576:
        raise ValueError("Größenlimit")
    with urlopen(Request(url, headers={"Range":"bytes="+span}), timeout=30) as r:
        if r.status != 206 or r.headers["Content-Range"] != f"bytes {span}/40330974":
            raise ValueError("Datei oder Bereich verändert")
        return r.read(size)


def examine(begin, end):
    key = b"conjunto_de_datos\\e14a39b4_ms.hdr"
    pos = end.index(key)-30
    if end[pos:pos+4] != b"PK\x03\x04" or begin[:4] != b"PK\x03\x04":
        raise ValueError("ZIP-Header fehlt")
    length, extra = struct.unpack_from("<HH", end, pos+26)
    header = zlib.decompressobj(-15).decompress(end[pos+30+length+extra:],1000)
    info = dict(line.split() for line in header.decode().splitlines())
    w = int(info["NCOLS"])
    print(info)
    skip = 30 + sum(struct.unpack_from("<HH", begin, 26))
    raw = zlib.decompressobj(-15).decompress(begin[skip:],4000000)
    a = np.frombuffer(raw[:len(raw)//(w*4)*(w*4)],dtype="<f4").reshape(-1,w)
    a = np.where(a < -1e35,np.nan,a)
    print(a.shape, np.isfinite(a).sum(), np.nanmin(a), np.nanmedian(a), np.nanmax(a))
    rows, cols = np.where(a>2340)
    print("Z > 2340", len(rows), [rows.min(),rows.max()], [cols.min(),cols.max()])
    print("Zeile 80, Spalten 1257 bis 1279",a[80,1257:1280])


if __name__ == "__main__":
    examine(get(0,1048576),get(40265438,65536))
