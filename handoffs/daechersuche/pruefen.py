"""Offline-Kontrolle der Zuordnungen in FUNDE.json. Keine Lizenz- oder Inhaltsprüfung."""
from collections import Counter
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit


def check(ok, where):
    if not ok:
        raise ValueError(where)


def main(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = data["funde"]
    by_id = {f["id"]: f for f in rows}
    check(len(by_id) == len(rows), "Doppelte ID")
    shares = {"Italien": 4.3, "Türkei": 2.9, "Indien": 2, "Thailand": 1.9, "Griechenland": 1.8}
    order = []
    held, access = [], []
    for f in rows:
        key = f["id"]
        check(all(f[k] for k in ("titel", "ort", "urheber", "nutzen", "grenze", "probe")), key)
        for k in ("bbox", "flaeche_km2", "jahr", "aufloesung", "format", "groesse", "konto",
                  "bitte", "lizenz_url", "lizenz_original"):
            check(k in f, (key, k))
        for k in ("url", "lizenz_url"):
            if k == "lizenz_url" and not f[k] and f["rechte"] != "offen":
                continue
            url = urlsplit(f[k])
            check(url.scheme in ("https", "http") and url.hostname, (key, k))
        if f["bbox"] is not None:
            west, south, east, north = f["bbox"]
            check(-180 <= west <= east <= 180 and -90 <= south <= north <= 90, key)
        if f["flaeche_km2"] is not None:
            check(f["flaeche_km2"] >= 0, key)
        share = shares.get(f["land"])
        check(f["anteil_reisetage_prozent"] == share, key)
        restricted = f["rechte"] != "offen"
        order.append((restricted, -(share or 0)))
        if restricted:
            held.append(key)
        else:
            text = f["lizenz_original"]
            check(text and not re.search(r"\b(NC|ND|SA|ShareAlike|NonCommercial|NoDerivatives)\b", text, re.I), key)
            if not (f["konto"] or "").startswith("nein"):
                access.append(key)
        if f["teil"] == "A":
            check((f["probe"] == "nicht geprüft") == (f["dachbeleg"] == "nicht geprüft"), key)
        if f["teil"] == "B4":
            if f["ausschnitt_s"] is not None:
                start, end = f["ausschnitt_s"]
                check(0 <= start < end <= f["dauer_s"], key)
            else:
                check(not f["nur_ausschnitt"], key)
    check(order == sorted(order), "Sortierung Rechte und Anteile")
    check(held == [a["id"] for a in data["anfrageliste"]], "Anfrageliste")
    check(all(a["ansprechstelle"] and a["grund"] for a in data["anfrageliste"]), "Ansprechstellen")
    check(access == data["zugang_pruefen"], "Zugangswege")
    check(all(g["ergebnis_oder_luecke"] for g in data["gesucht"]), "Suchprotokoll")
    countries = {"Türkei", "Indien", "Thailand", "Griechenland", "Indonesien", "Brasilien", "Mexiko", "Philippinen"}
    check(set(data["bildproben"]) == countries, "B1-Länder")
    images = []
    for country, keys in data["bildproben"].items():
        check(keys, country)
        for key in keys:
            f = by_id[key]
            check(f["land"] == country and f["probe"] != "nicht geprüft", key)
            images.append(key)
    check(sorted(images) == sorted(f["id"] for f in rows if f["teil"] == "B1" and f["rechte"] == "offen"), "B1")
    tested = [f for f in rows if f["rechte"] == "offen" and f["probe"] != "nicht geprüft"]
    trees = {f["titel"].split(" · ")[0] for f in tested if f["teil"] == "B3"}
    sounds = {f["klang"] for f in tested if f["teil"] == "B4"}
    check(trees == {"Palme", "Zypresse", "Olive", "Pinie", "Eiche", "Buche", "Platane", "Akazie", "Affenbrotbaum"}, "B3")
    check(sounds == {"Brandung", "Hafen", "Glocken", "Zikaden", "Markt", "Altstadt", "Bergbach", "Regenwald"}, "B4")
    print(len(rows), "Einträge,", len(held), "zurückgestellt,", len(access), "offene Zugänge zu klären")
    print("Offene Lizenz mit Protokoll einer Probe", dict(sorted(Counter(f["teil"] for f in tested).items())))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("FUNDE.json"))
