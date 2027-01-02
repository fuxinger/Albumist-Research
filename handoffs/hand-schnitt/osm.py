#!/usr/bin/env python3
"""Bauwerksringe aus drei OSM-Kartenausschnitten für die Sichtprobe.

Aufruf: python3 osm.py ORDNER [--laden]
Ohne --laden nur vorhandene .osm lesen. Mit --laden fehlende Dateien einmal
abrufen. Ein neuer Abruf liefert den dann aktuellen Datenstand.
© OpenStreetMap-Mitwirkende, ODbL 1.0, https://www.openstreetmap.org/copyright
"""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request
from xml.etree import ElementTree

API = "https://api.openstreetmap.org/api/0.6/map?bbox="
AUSSCHNITTE = {
    "florenz": "11.25060,43.76480,11.26330,43.77777",
    "sgg": "11.03657,43.46298,11.04927,43.47228",
    "siena": "11.32585,43.31364,11.33855,43.32294",
}
FELDER = {"name", "building", "building:part", "building:levels", "height",
          "min_height", "roof:height", "roof:levels", "roof:shape", "man_made",
          "tower:type", "building:height", "est_height"}


def ringe(teile):
    """Verbinde Außenwege über gemeinsame Knoten, nie quer über Lücken."""
    while teile:
        pfad = teile.pop()
        while pfad[-1] != pfad[0]:
            for i, t in enumerate(teile):
                if pfad[-1] in (t[0], t[-1]):
                    teile.pop(i)
                    pfad += (t if pfad[-1] == t[0] else t[::-1])[1:]
                    break
            else:
                raise ValueError("Offener Außenring")
        if len(pfad) < 4:
            raise ValueError("Ungültiger Außenring")
        yield pfad


def bauwerke(xml):
    wurzel = ElementTree.fromstring(xml)
    punkte = {n.get("id"): [float(n.get("lat")), float(n.get("lon"))]
              for n in wurzel.findall("node")}
    wege = {w.get("id"): [n.get("ref") for n in w.findall("nd")]
            for w in wurzel.findall("way")}
    daten, luecken = [], []
    for obj in wurzel.findall("way") + wurzel.findall("relation"):
        tags = {t.get("k"): t.get("v") for t in obj.findall("tag")
                if t.get("k") in FELDER}
        if not (tags.get("building", "no") != "no"
                or tags.get("building:part", "no") != "no"
                or tags.get("man_made") in {"tower", "mast", "spire", "chimney",
                                            "communications_tower"}):
            continue
        nummer = obj.get("id")
        kennung = obj.tag[0] + nummer
        # Höfe bleiben für die Gegenprobe absichtlich geschlossen.
        if obj.tag == "relation":
            ids = [m.get("ref") for m in obj.findall("member")
                   if m.get("type") == "way" and m.get("role") in ("outer", "")]
        else:
            ids = [nummer]
        if not ids or any(i not in wege for i in ids):
            luecken.append(kennung)
            continue
        for ring in ringe([wege[i].copy() for i in ids]):
            daten.append({"id": kennung, "tags": tags, "ring": [punkte[i] for i in ring]})
    if not daten:
        raise ValueError("Keine Bauwerke im Ausschnitt")
    return daten, luecken


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ordner", type=Path)
    parser.add_argument("--laden", action="store_true")
    args = parser.parse_args()
    args.ordner.mkdir(exist_ok=True, parents=True)
    for ort, bbox in AUSSCHNITTE.items():
        quelle = args.ordner / (ort + ".osm")
        if args.laden and not quelle.exists():
            anfrage = urllib.request.Request(API + bbox, headers={
                "User-Agent": "Albumist-Research/52 (https://github.com/fuxinger/Albumist-Research)"})
            with urllib.request.urlopen(anfrage, timeout=60) as antwort:
                xml = antwort.read()
            daten, luecken = bauwerke(xml)
            quelle.write_bytes(xml)
        else:
            daten, luecken = bauwerke(quelle.read_bytes())
        ausgabe = json.dumps(daten, ensure_ascii=False, sort_keys=True,
                            separators=(",", ":"), allow_nan=False).encode("utf-8")
        (args.ordner / (ort + ".json")).write_bytes(ausgabe)
        hoehen = sum("height" in b["tags"] for b in daten)
        etagen = sum("height" not in b["tags"] and "building:levels" in b["tags"] for b in daten)
        print(ort, len(daten), "Ringe,", hoehen, "mit Höhe,", etagen,
              "nur mit Geschossen, fehlende Außenwege in", luecken,
              "SHA-256 JSON", hashlib.sha256(ausgabe).hexdigest())


if __name__ == "__main__":
    main()
