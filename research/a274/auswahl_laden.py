#!/usr/bin/env python3
"""A274: einzelne Bilder aus einem großen Archiv holen, ohne das Archiv zu laden (auf dem Weg von A227, `laden.py`).

Der Auftrag kommt verschlüsselt und nennt nur Byte-Bereiche: [Anfang, Länge, [[Nummer, Stelle im Bereich], …]], oder statt dessen einzelne
Adressen: "adressen": [[Nummer, Adresse], …]; was es dort nicht mehr gibt, wird gezählt. Bilder mit maschinenlesbarem Vorbehalt
gegen automatische Auswertung werden ausgelassen und gezählt. Aufruf: python3 auswahl_laden.py <auftrag.json> <Ordner>
"""
import json, sys, time, urllib.error, urllib.parse, urllib.request
from collections import Counter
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


def einzeln(liste, ordner):
    def eins(z):
        nummer, adresse = z
        for versuch in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(adresse, headers={"User-Agent": "a274"}), timeout=60) as antwort:
                    roh = antwort.read()
                break
            except urllib.error.HTTPError as fehler:
                if fehler.code in (403, 404, 410):
                    return "fehlt"
            except OSError:
                pass
            time.sleep(2 ** versuch)
        else:
            return "fehler"
        if roh[:2] != b"\xff\xd8":
            return "kein_bild"
        if laden.vorbehalten(roh):
            return "vorbehalten"
        (ordner / f"{nummer}.jpg").write_bytes(roh)
        return "geladen"

    with ThreadPoolExecutor(24) as faeden:
        zahlen = Counter(faeden.map(eins, liste))
    print("A274 " + " ".join(f"{k}={v}" for k, v in sorted(zahlen.items())))
    if zahlen["geladen"] < 0.8 * len(liste):
        raise SystemExit("zu wenig geladen")


def main():
    auftrag, ordner = json.load(open(sys.argv[1])), Path(sys.argv[2])
    ordner.mkdir(parents=True)
    if "adressen" in auftrag:
        return einzeln(auftrag["adressen"], ordner)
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
