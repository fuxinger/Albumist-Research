"""Unabhängige Referenz zu SOLL.md: rechnet `soll` aus `fotos`, `ja`, `nein`. Nur Standardbibliothek, kein App-Code."""
from collections import defaultdict
from datetime import datetime
from math import gcd

MIN = 3    # E30-92 T1-F3
SCANS = 5  # Z711: mehr als so viele gleiche auf einer vollen Sekunde zählen einzeln


def zeit(f):
    return datetime.fromisoformat(f["zeit"])


def tag(f):
    return f["zeit"][:10]  # Datum auf der Uhr des Aufnahmeorts


def schluessel(f):
    b, h = f["px"]
    t = gcd(b, h)
    return zeit(f).timestamp(), f["breite"], f["laenge"], f["art"], b // t, h // t


def aufnahmen(fotos, einzeln=False):
    """Zahl der Aufnahmen: (mit herausgenommenen Fotos, nur mit den übrigen)."""
    if einzeln:
        return len(fotos), sum(not f["herausgenommen"] for f in fotos)
    gruppen = defaultdict(list)
    for f in fotos:
        gruppen[schluessel(f)].append(f)
    alle = uebrig = 0
    for g in gruppen.values():
        rest = sum(not f["herausgenommen"] for f in g)
        scans = len(g) > SCANS and zeit(g[0]).microsecond == 0
        alle += len(g) if scans else 1
        uebrig += rest if scans else min(rest, 1)
    return alle, uebrig


def soll(fall, einzeln=False):
    """`einzeln` zählt jede Kopie als eigene Aufnahme (absichtlich falsch, für --negativ)."""
    je_land, je_ort = defaultdict(list), defaultdict(list)
    for f in fall["fotos"]:
        je_land[f["land"]].append(f)
        if f["reise"]:
            je_ort[f["reise"], f["ort"]].append(f)

    laender, gefragt = {}, {}
    for land, fotos in je_land.items():
        if land == fall["heimatland"]:
            continue
        da = [f for f in fotos if not f["herausgenommen"]]
        if land in fall["ja"]:
            zaehlt = da
        else:
            besucht = {r for r in {f["reise"] for f in fotos} - {""}
                       if aufnahmen([f for f in fotos if f["reise"] == r], einzeln)[0] >= MIN}
            zaehlt = [f for f in da if f["reise"] in besucht]
        if zaehlt:
            laender[land] = {"erster_tag": tag(min(zaehlt, key=zeit)), "fotos": len(zaehlt),
                             "reisen": sorted({f["reise"] for f in zaehlt} - {""})}
        elif da and land not in fall["nein"]:
            gefragt[land] = len(da)

    staedte = {r: {} for r in sorted({f["reise"] for f in fall["fotos"]} - {""})}
    for (reise, ort), fotos in je_ort.items():
        if aufnahmen(fotos, einzeln)[1] >= MIN:
            staedte[reise][ort] = sum(not f["herausgenommen"] for f in fotos)
    return {"laender": laender, "staedte": staedte, "gefragt": gefragt}
