#!/usr/bin/env python3
"""A274: einzelne Bilder aus einem großen Archiv holen, ohne das Archiv zu laden (auf dem Weg von A227, `laden.py`).

Der Auftrag kommt verschlüsselt und nennt nur Byte-Bereiche: [Anfang, Länge, [[Nummer, Stelle im Bereich], …]]. Bilder mit maschinenlesbarem Vorbehalt
gegen automatische Auswertung werden ausgelassen und gezählt. Aufruf: python3 auswahl_laden.py <auftrag.json> <Ordner>
"""
import json, sys, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import laden


class Bleiben(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None


def ziel(adresse):
    """Wohin die Quelle weiterleitet: einmal gefragt statt bei jedem Bild."""
    try:
        urllib.request.build_opener(Bleiben).open(urllib.request.Request(adresse, headers={"User-Agent": "a274", "Range": "bytes=0-0"}), timeout=60).close()
        return adresse
    except urllib.error.HTTPError as antwort:
        if antwort.code not in (301, 302, 303, 307, 308):
            raise SystemExit(f"Quelle antwortet mit {antwort.code}")   # ohne Adresse: das Log ist öffentlich
        return urllib.parse.urljoin(adresse, antwort.headers["Location"])


def main():
    auftrag, ordner = json.load(open(sys.argv[1])), Path(sys.argv[2])
    ordner.mkdir(parents=True)
    quelle = ziel(auftrag["quelle"])

    def stueck(s):
        anfang, laenge, bilder = s
        daten, aus = laden.holen(quelle, anfang, laenge), [0, 0]
        for nummer, stelle in bilder:
            roh = next(laden.dateien(daten[stelle:], 1))
            if laden.vorbehalten(roh):
                aus[1] += 1
                continue
            (ordner / f"{nummer}.jpg").write_bytes(roh)
            aus[0] += 1
        return aus

    with ThreadPoolExecutor(12) as faeden:
        zahlen = list(faeden.map(stueck, auftrag["bereiche"]))
    print(f"A274 geladen={sum(z[0] for z in zahlen)} vorbehalten={sum(z[1] for z in zahlen)} bereiche={len(zahlen)}")


if __name__ == "__main__":
    main()
