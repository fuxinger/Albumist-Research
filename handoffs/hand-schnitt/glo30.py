"""Liest nur die zwei in SICHT.md festgelegten GLO-30-COGs (Standardbibliothek)."""
from array import array
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate
from math import ceil, cos, floor, isfinite, radians
from pathlib import Path
from struct import unpack_from
import sys
import zlib


SHA256 = {
    10: "c97f97db6637b4100b20c894d9b609e79e21ba69eed07ef6532ca06494b0472d",
    11: "40c9f102b9a5731777456a78b5f5a8fc1c1b0f90421eaf625a3f3070d2ca4f98",
}
N, B = 3600, 1024  # Kantenlängen in Rasterpunkten (Datei und TIFF-Block)


def _lesen(ordner, ost):
    pfad = Path(ordner) / f"Copernicus_DSM_COG_10_N43_00_E{ost:03}_00_DEM.tif"
    daten = pfad.read_bytes()
    if sha256(daten).hexdigest() != SHA256[ost]:
        raise ValueError(f"{pfad}: SHA-256 stimmt nicht mit SICHT.md überein")
    # Die Prüfsumme bindet auch das Format, die Georeferenz und die NoData-Metadaten.
    # Erster IFD = volle Auflösung, je 4 × 4 Blöcke, Little Endian, Float32.
    pos, = unpack_from("<I", daten, 4)
    anzahl, = unpack_from("<H", daten, pos)
    tags = {}
    for i in range(anzahl):
        tag, typ, n, ort = unpack_from("<HHII", daten, pos + 2 + i * 12)
        if tag in (324, 325):
            tags[tag] = unpack_from("<16I", daten, ort)
    return daten, tags[324], tags[325]


def _auspacken(daten, start, laenge):
    roh = zlib.decompress(daten[start:start + laenge])
    if len(roh) != B * B * 4:
        raise ValueError("Unvollständiger Höhenblock")
    # TIFF Predictor 3: je Zeile erst Byte-Differenzen auflösen, dann die
    # vier nach Wertigkeit geordneten Ebenen zu Float32 zusammenfügen.
    werte = array("f")
    zeile = bytearray(B * 4)
    for i in range(0, len(roh), B * 4):
        ebenen = bytes(x & 255 for x in accumulate(roh[i:i + B * 4]))
        for j in range(4):
            zeile[j::4] = ebenen[j * B:(j + 1) * B]
        werte.frombytes(zeile)
    if sys.byteorder == "little":
        werte.byteswap()
    # Beide TIFFs enthalten keinen ausgewiesenen NoData-Code. Auch bei
    # ungültigen Werten wie NaN oder -32768 niemals auf Höhe null ausweichen.
    if not all(-500 < z < 9000 for z in werte):
        raise ValueError("Ungültige Höhen im DSM")
    return werte


class DSM:
    """Höhen in m über EGM2008. Geografische Eingaben in WGS84-Grad."""

    def __init__(self, ordner):
        self._dateien = [_lesen(ordner, ost) for ost in (10, 11)]
        self._bloecke = {}
        self._fenster = lru_cache(maxsize=65536)(self._maximum)

    def _block(self, datei, index):
        key = datei, index
        if key not in self._bloecke:
            daten, orte, laengen = self._dateien[datei]
            self._bloecke[key] = _auspacken(daten, orte[index], laengen[index])
        return self._bloecke[key]

    def hoehe(self, lat, lon):
        """Nächster Messpunkt. Bei Gleichstand zählt die östliche/südliche Zelle."""
        x = floor((lon - 10) * N + 0.5)
        y = floor((44 - lat) * N + 0.5)
        if not (0 <= x < 2 * N and 0 <= y < N):
            raise ValueError("Punkt außerhalb der beiden GLO-30-Kacheln")
        datei, spalte = divmod(x, N)
        block = self._block(datei, (y // B) * 4 + spalte // B)
        return block[(y % B) * B + spalte % B]

    def maximum(self, lat, lon, radius_m):
        """Maximalhöhe aller Zellen, die den umschließenden Kasten berühren."""
        if not isfinite(radius_m) or radius_m < 0:
            raise ValueError("Ungültiger Radius")
        # In 43–44° N sind 111000 m/° Breite und 111300*cos(phi) m/° Länge
        # untere Schranken. Den Längengrad am nördlichen Rand ansetzen.
        dy = radius_m / 111000
        if not 43 <= lat - dy <= lat + dy <= 44:
            raise ValueError("Fenster außerhalb der GLO-30-Abdeckung")
        dx = radius_m / (111300 * cos(radians(lat + dy)))
        x, y = (lon - 10) * N, (44 - lat) * N
        # Halbe Rasterweite für angeschnittene Zellen, Reserve für Rundungsfehler.
        rx, ry = dx * N + 0.500000001, dy * N + 0.500000001
        return self._fenster(ceil(x - rx), floor(x + rx), ceil(y - ry), floor(y + ry))

    def _maximum(self, x0, x1, y0, y1):
        if not (0 <= x0 <= x1 < 2 * N and 0 <= y0 <= y1 < N):
            raise ValueError("Fenster nicht vollständig in den GLO-30-Kacheln")
        z = -float("inf")
        x = x0
        while x <= x1:
            datei, spalte = divmod(x, N)
            breite = min(x1 - x + 1, N - spalte, B - spalte % B)
            y = y0
            while y <= y1:
                block = self._block(datei, (y // B) * 4 + spalte // B)
                hoehe = min(y1 - y + 1, B - y % B)
                i = (y % B) * B + spalte % B
                for _ in range(hoehe):
                    z = max(z, max(block[i:i + breite]))
                    i += B
                y += hoehe
            x += breite
        return z
