#!/usr/bin/env python3
"""A139 klein, Schritt 1: die öffentliche YFCC100M-Datenbank einmal durchlesen und alle Fotos mit Ort behalten.

Quelle: https://multimedia-commons.s3.amazonaws.com/tools/etc/yfcc100m_dataset.sql (SQLite, Seiten zu 1.024 Byte, eine
Tabelle, kein Index). Die Datei wird in Stücken gelesen, nie ganz gespeichert. Behalten wird je Foto mit Ort: ein
Kurzwert des Kontos (BLAKE2b mit Zufallsschlüssel nur für diesen Lauf), Aufnahmezeit, Ort, Genauigkeit, Lizenz und die Teile
der Bildadresse. Ergebnis sind private Arbeitsdateien, nichts davon kommt ins Repo.

Aufruf: python3 yfcc_scan.py <leerer Ausgabeordner> [Prozesse]
"""
import hashlib, json, os, sys, time, urllib.request
from datetime import date
from multiprocessing import Pool
from pathlib import Path

import numpy as np

URL = "https://multimedia-commons.s3.amazonaws.com/tools/etc/yfcc100m_dataset.sql"
ETAG = '"cdac6677292ef841f53c56be25c66630-7826"'
BYTES = 65_644_027_904
PAGE = 1024
STUECK = 64 * 1024 * 1024
ZEILE = np.dtype([("konto", "<u8"), ("foto", "<i8"), ("minute", "<i4"), ("breite", "<f4"), ("laenge", "<f4"),
                  ("genau", "u1"), ("lizenz", "u1"), ("farm", "u1"), ("server", "<i4"), ("geheim", "<u8")])
LIZENZEN = {"licenses/by/2.0": 1, "licenses/by-sa/2.0": 2, "publicdomain/zero/1.0": 3, "publicdomain/mark/1.0": 4,
            "licenses/by-nc/2.0": 5, "licenses/by-nd/2.0": 6, "licenses/by-nc-sa/2.0": 7, "licenses/by-nc-nd/2.0": 8}
GROESSE = [0, 1, 2, 3, 4, 6, 8, 8, 0, 0, 0, 0]
TAGE = {}


def lade(von, bis):
    for versuch in range(8):
        try:
            anfrage = urllib.request.Request(URL, headers={"Range": f"bytes={von}-{bis - 1}", "User-Agent": "a139-klein"})
            with urllib.request.urlopen(anfrage, timeout=120) as antwort:
                if antwort.status != 206 or antwort.headers.get("ETag") != ETAG:
                    raise RuntimeError("Quelle hat sich geändert")
                daten = antwort.read()
            if len(daten) == bis - von:
                return daten
        except OSError:
            pass
        time.sleep(2 ** versuch)
    raise RuntimeError(f"nicht ladbar: {von}")


def varint(b, i):
    v = b[i]
    if v < 128:
        return v, i + 1
    v &= 127
    for k in range(1, 9):
        c = b[i + k]
        if k == 8:
            return (v << 8) | c, i + 9
        v = (v << 7) | (c & 127)
        if c < 128:
            return v, i + k + 1


def minute(t):
    tag = TAGE.get(t[:10])
    if tag is None:
        tag = TAGE[t[:10]] = date(int(t[:4]), int(t[5:7]), int(t[8:10])).toordinal() - 719163
    wert = tag * 1440 + int(t[11:13]) * 60 + int(t[14:16])
    if not 0 <= wert < 2 ** 31:  # Kamerauhren mit Jahr 8981 oder 0001
        raise ValueError("Zeit")
    return wert


def stueck(auftrag):
    nummer, ordner, schluessel = auftrag
    ziel = Path(ordner) / f"teil-{nummer:05}.npy"
    von = nummer * STUECK
    ende = min(von + STUECK, BYTES)
    b = lade(von, ende)
    zeilen, zahl = [], {"zeilen": 0, "zu_lang": 0, "ohne_ort": 0, "video": 0, "ungueltig": 0}
    lizenzen = {}
    for s in range(0, ende - von, PAGE):
        if b[s] != 13 or (von == 0 and s == 0):
            continue
        for k in range(int.from_bytes(b[s + 3:s + 5], "big")):
            z = s + 8 + 2 * k
            total, i = varint(b, s + ((b[z] << 8) | b[z + 1]))
            foto, i = varint(b, i)
            zahl["zeilen"] += 1
            if total > 989:  # Rest des Satzes liegt weit entfernt in der Datei (sehr lange Beschreibung, rund 3 %)
                zahl["zu_lang"] += 1
                continue
            satz = b[i:i + total]
            kopf, j = varint(satz, 0)
            platz, off = [], kopf
            while j < kopf:
                typ, j = varint(satz, j)
                n = (typ - 12) >> 1 if typ >= 12 else GROESSE[typ]
                platz.append((off, off + n, typ))
                off += n

            def text(k):
                return satz[platz[k][0]:platz[k][1]].decode("utf-8", "replace")

            def ganz(k):
                a, e, typ = platz[k]
                return 0 if typ in (0, 8) else 1 if typ == 9 else int.from_bytes(satz[a:e], "big", signed=True)
            if ganz(22) != 0:
                zahl["video"] += 1
                continue
            if platz[10][1] == platz[10][0] or platz[11][1] == platz[11][0]:
                zahl["ohne_ort"] += 1
                continue
            adresse = text(16)
            art = 0
            for muster, wert in LIZENZEN.items():
                if muster in adresse:
                    art = wert
                    break
            lizenzen[adresse] = lizenzen.get(adresse, 0) + 1
            try:
                konto = int.from_bytes(hashlib.blake2b(satz[platz[1][0]:platz[1][1]], digest_size=8, key=schluessel).digest(), "little")
                zeilen.append((konto, foto, minute(text(3)), float(text(11)), float(text(10)), max(0, min(ganz(12), 255)), art,
                               ganz(18), ganz(17), int(text(19), 16)))
            except (ValueError, IndexError, OverflowError):
                zahl["ungueltig"] += 1
    np.save(ziel, np.array(zeilen, dtype=ZEILE))
    return zahl, lizenzen, len(zeilen)


def main():
    ordner = Path(sys.argv[1])
    ordner.mkdir(mode=0o700, parents=True)
    prozesse = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    anzahl = -(-BYTES // STUECK)
    grenze = int(os.environ.get("A139_STUECKE", anzahl))
    schluessel = os.urandom(32)
    summe, lizenzen, behalten, start = {}, {}, 0, time.time()
    with Pool(prozesse) as pool:
        for fertig, (zahl, arten, n) in enumerate(pool.imap_unordered(stueck, ((k, str(ordner), schluessel) for k in range(grenze))), 1):
            for quelle, ziel in ((zahl, summe), (arten, lizenzen)):
                for k, v in quelle.items():
                    ziel[k] = ziel.get(k, 0) + v
            behalten += n
            if fertig % 50 == 0 or fertig == grenze:
                print(f"{fertig}/{grenze} Stücke, {behalten} Fotos mit Ort, {time.time() - start:.0f} s", flush=True)
    bericht = {"quelle": URL, "etag": ETAG, "stuecke": grenze, "von": anzahl, "behalten": behalten, "zahl": summe,
               "lizenzen": dict(sorted(lizenzen.items(), key=lambda x: -x[1])), "sekunden": round(time.time() - start)}
    (ordner / "bericht.json").write_text(json.dumps(bericht, indent=1))
    print(json.dumps(bericht, indent=1))


if __name__ == "__main__":
    main()
