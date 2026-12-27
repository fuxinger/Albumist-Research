#!/usr/bin/env python3
"""A227: Bilder eines Stücks aus einem großen Archiv holen, ohne das ganze Archiv zu laden.

Der Auftrag kommt verschlüsselt (auftrag.enc) und nennt je Stück nur Byte-Bereiche: [erste Nummer, Anzahl, Anfang, Länge]. Die Bilder heißen
danach nur noch 0.jpg, 1.jpg …; was im Archiv über sie steht (auch ihr Name), wird überlesen und nirgends geschrieben.
Aufruf: python3 laden.py <auftrag.json> <Stück> <Ordner>
"""
import json, struct, sys, time, urllib.request, zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BLOCK = 32 << 20


def holen(adresse, anfang, laenge):
    for versuch in range(6):
        try:
            anfrage = urllib.request.Request(adresse, headers={"Range": f"bytes={anfang}-{anfang + laenge - 1}", "User-Agent": "a227"})
            with urllib.request.urlopen(anfrage, timeout=120) as antwort:
                daten = antwort.read()
            if antwort.status == 206 and len(daten) == laenge:
                return daten
        except OSError:
            pass
        time.sleep(2 ** versuch)
    raise SystemExit("Quelle antwortet nicht")   # ohne Adresse: das Log ist öffentlich


def bereich(adresse, anfang, laenge, faeden=6):
    teile = [(anfang + i, min(BLOCK, laenge - i)) for i in range(0, laenge, BLOCK)]
    with ThreadPoolExecutor(faeden) as ex:
        return b"".join(ex.map(lambda t: holen(adresse, *t), teile))


def dateien(daten, anzahl):
    """Die ersten `anzahl` Dateien aus einem Stück Zip-Archiv, der Reihe nach (nur Größe und Prüfsumme aus dem Kopf)."""
    k = 0
    while anzahl:
        kopf, _, merker, art, _, _, summe, gepackt, gross, name, dazu = struct.unpack_from("<4sHHHHHIIIHH", daten, k)
        if kopf != b"PK\x03\x04" or merker & 8 or 0xFFFFFFFF in (gepackt, gross):
            raise SystemExit("Archiv anders als erwartet")
        k += 30 + name + dazu
        if gross:   # Ordner haben keinen Inhalt
            roh = daten[k:k + gepackt] if art == 0 else zlib.decompress(daten[k:k + gepackt], -15)
            if len(roh) != gross or zlib.crc32(roh) != summe:
                raise SystemExit("Prüfsumme passt nicht")
            yield roh
            anzahl -= 1
        k += gepackt


def main():
    auftrag, ordner = json.load(open(sys.argv[1])), Path(sys.argv[3])
    ordner.mkdir(parents=True)
    zahl = groesse = 0
    for erste, anzahl, anfang, laenge in auftrag["stuecke"][int(sys.argv[2])]:
        for i, roh in enumerate(dateien(bereich(auftrag["quelle"], anfang, laenge), anzahl)):
            (ordner / f"{erste + i}.jpg").write_bytes(roh)
            zahl, groesse = zahl + 1, groesse + len(roh)
    print(f"A227 geladen={zahl} MB={groesse >> 20}")


if __name__ == "__main__":
    main()
