#!/usr/bin/env python3
"""Modellprobe zu SICHT.md. Rohdaten aus GLO-30 und osm.py separat bereitstellen."""
import argparse
from hashlib import sha256
import json
from math import ceil, cos, hypot, radians, sin
from pathlib import Path
import re
import sys
from xml.etree import ElementTree
from osm import AUSSCHNITTE

from flug import SCHNITT, HZ, bild, flug, faden
from glo30 import DSM

OSM = {
    "florenz": "a39bbd3b9163b278db10ccb2a0735cad858423811e2a3a9757df46d9ff547aaa",
    "sgg": "5bfd31df38ef1aa6cc0ce7be8960b900ce047346de343c5b021a69f2569c6f95",
    "siena": "7be4f5d5698f81ac01403a051d5f4193ce0852505340313d0d2477c60775fb6c",
}
# Untere Ansätze für die Hindernishöhe nach den in SICHT.md genannten Quellen.
BAUTEN = {"w397848200": 116, "w251650632": 84.7, "w361442653": 95,
          "w182529612": 56.25, "w255644374": 50.65, "w182529610": 42.9,
          "w182531254": 39.11, "w182533648": 35, "w182529611": 26,
          "w182531255": 20.8, "w182531754": 32.34, "w182534070": 29.45,
          "w182533652": 25.92, "w182533653": 20.28, "w265416598": 102}
# Kartenpunkte, Höhe über der jeweiligen Bezugsebene und Zielbauwerk.
ZIELE = {
    "03": [("Laterne", 43.7731209, 11.2569332, 116, "w397848200"),
           ("Kuppel", 43.7731209, 11.2569332, 74, "w397848200")],
    "05": [("Grossa", 43.4676298, 11.0429233, 54, "w182529612"),
           ("Rognosa", 43.4678481, 11.0434966, 50.65, "w255644374")],
    "10": [("Mangia", 43.318289, 11.332200, 87, "w265416598")],
}
CAMPO = (43.31849159, 11.33163869)
SENSOR = 36 * 1206 / 2622


def hoehe(b):
    h = BAUTEN.get(b["id"], 0)
    t = b["tags"]
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*m?", t.get("height", "").strip())
    if m:
        h = max(h, float(m[1].replace(",", ".")))
    if h:
        return h
    if t.get("man_made") in ("tower", "mast", "spire", "chimney", "communications_tower"):
        return 60
    if t.get("building") in ("church", "cathedral", "basilica"):
        return 45
    if t.get("building:levels", "").isdigit():
        return 4 * int(t["building:levels"]) + 6
    return 26


def gebaeude(ordner, dsm, ort, aktuell=False):
    roh = (ordner / (ort + ".json")).read_bytes()
    if sha256(roh).hexdigest() != OSM[ort]:
        if not aktuell:
            raise ValueError(f"{ort}: anderer OSM-Stand. Für eine neue Rechnung --aktuell setzen")
        print(f"Neue Rechnung {ort}, SHA-256 {sha256(roh).hexdigest()}", file=sys.stderr)
    daten = []
    for b in json.loads(roh):
        y, x = zip(*b["ring"])
        box = min(y), max(y), min(x), max(x)
        cy, cx = (min(y)+max(y))/2, (min(x)+max(x))/2
        r = max((max(y)-min(y))*56000, (max(x)-min(x))*41000)
        # Für den Nahraum bewusst auch dort auf das DSM aufschlagen, wo bereits
        # Bebauung im Radar steckt. Sichtstrahlen verwenden getrennte Stadtsockel.
        h = hoehe(b)
        daten.append((box, b["id"], b["ring"], dsm.maximum(cy, cx, r) + h, h))
    if not daten:
        raise ValueError(f"Keine Gebäudedaten für {ort}")
    return daten


def lage(p, z0):
    return p["lat"], p["lon"], z0 + p["entfernung_m"] * cos(radians(p["neigung_deg"]))


def xy(a, b):
    return ((b[1] - a[1]) * 111500 * cos(radians((a[0]+b[0])/2)),
            (b[0] - a[0]) * 111120)


def bildpunkt(p, z0, ziel):
    """Projektion wie in Teil 50. Nullpunkt des Bildes oben links."""
    a, t = radians(p["richtung_deg"]), radians(p["neigung_deg"])
    c = lage(p, z0)
    x, y = xy(c, ziel)
    z = ziel[2] - c[2]
    quer, vor = x*cos(a)-y*sin(a), x*sin(a)+y*cos(a)
    tiefe = vor*sin(t)-z*cos(t)
    if tiefe <= 0:
        raise ValueError("Motiv liegt hinter der Kamera")
    f = p["brennweite_mm"] / tiefe
    return .5 + f*quer/SENSOR, .5 - f*(vor*cos(t)+z*sin(t))/36


def nahraum(p, c, folge, dsm, haus, ort):
    # Die Kugel umfasst selbst die vier Ecken der vorderen 8 % Z-Tiefe.
    d = .08 * p["entfernung_m"]
    r = d * hypot(1, hypot(18, SENSOR/2) / p["brennweite_mm"])
    # Gesamten Schritt, 8 m Planungsabstand und 6 m horizontale Reserve einschließen.
    r += 14 + hypot(112000*(folge[0]-c[0]), 82000*(folge[1]-c[1]))
    z = min(c[2], folge[2]) - d*(cos(radians(p["neigung_deg"]))
                                + 18/p["brennweite_mm"]*sin(radians(p["neigung_deg"])))
    if haus:
        w, s, o, n = map(float, AUSSCHNITTE[ort].split(","))
        if min((c[1]-w)*79900, (o-c[1])*79900, (c[0]-s)*111000, (n-c[0])*111000) < r:
            raise ValueError(f"Nahraum außerhalb des OSM-Ausschnitts für {ort}")
    boden = dsm.maximum(*c[:2], r)
    dach, ref = boden, "DSM"
    for (s, n, w, o), nr, _, top, _ in haus:
        if s <= c[0]+r/111000 and n >= c[0]-r/111000 and w <= c[1]+r/79900 and o >= c[1]-r/79900:
            if top > dach:
                dach, ref = top, nr
    if not haus:
        dach += 150
        ref = "DSM+150"
    return z - dach - 4, ref, z - boden - 4


def schnitt(a, b, ring):
    """Letzter Durchtritt des Strahls durch einen Ring, inklusive Innentreffer."""
    ax, ay = a[1], a[0]
    dx, dy = b[1]-ax, b[0]-ay
    letztes, innen = None, False
    for (py, px), (qy, qx) in zip(ring, ring[1:]):
        if (py > b[0]) != (qy > b[0]) and b[1] < px + (b[0]-py)*(qx-px)/(qy-py):
            innen = not innen
        ex, ey = qx-px, qy-py
        det = dx*ey-dy*ex
        if not det:
            continue
        u = ((px-ax)*ey-(py-ay)*ex) / det
        v = ((px-ax)*dy-(py-ay)*dx) / det
        if 0 <= u <= 1 and 0 <= v <= 1 and (letztes is None or u > letztes):
            letztes = u
    return 1. if innen else letztes


def strahl(c, ziel, z0, haus, eigen):
    if ziel[2] >= c[2]:
        raise ValueError("Diese Prüfung setzt fallende Strahlen voraus")
    s, n = sorted((c[0], ziel[0]))
    w, o = sorted((c[1], ziel[1]))
    rest, ref = float("inf"), "-"
    for (a, b, l, r), nr, ring, _, h in haus:
        if a > n or b < s or l > o or r < w or nr == eigen:
            continue
        # Dieselbe Spitze besteht in OSM aus mehreren übereinanderliegenden Teilen.
        if eigen == "w255644374" and nr in {"w255644373", "w255644375", "w255644376",
                                           "w255644377", "w255644378", "w255644379"}:
            continue
        if eigen == "w265416598" and all(hypot(*xy(ziel, p)) < 10 for p in ring):
            continue
        u = schnitt(c, ziel, ring)
        if u is not None:
            frei = c[2] + u*(ziel[2]-c[2]) - (z0+h)
            if frei < rest:
                rest, ref = frei, nr
    return rest, ref


def profil(c, ziel, dsm):
    # Alle 10 m ein überlappendes Rasterfenster, tiefstes Strahlende je Intervall.
    n = ceil(hypot(*xy(c, ziel))/10)
    abstand = float("inf")
    for j in range(n):
        lat, lon = [a + (b-a)*(j+.5)/n for a, b in zip(c[:2], ziel[:2])]
        z = c[2] + (ziel[2]-c[2])*(j+1)/n
        abstand = min(abstand, z - dsm.maximum(lat, lon, 12) - 4)
    return abstand


def piazza(pfad):
    wurzel = ElementTree.parse(pfad)
    feld = wurzel.find("./way[@id='8678780']")  # Außenring von Relation 5965021
    if feld is None:
        raise ValueError("Außenring des Campo fehlt")
    refs = {p.get("ref") for p in feld.iter("nd")}
    knoten = [(float(n.get("lat")), float(n.get("lon"))) for n in wurzel.iter("node")
              if n.get("id") in refs]
    if len(knoten) != len(refs) or not refs:
        raise ValueError("Außenring des Campo unvollständig")
    return knoten


def spalt(p, z0, haus):
    kanten = []
    for _, lat, lon, h, nr in ZIELE["05"]:
        ring = next(r for _, ref, r, _, _ in haus if ref == nr)
        xx = [bildpunkt(p, z0, (a, b, z0+h))[0] for a, b in ring]
        kanten.append((min(xx), max(xx)))
    a, b = kanten
    return max(b[0]-a[1], a[0]-b[1])


def land(frames, z0, dsm):
    # Achse bis 80 % von d. Ein gemeinsames Hüllrechteck für alle Geraden.
    lat, lon, tief = [], [], []
    for p in frames:
        c = lage(p, z0)
        a = radians(p["richtung_deg"])
        l = .8 * p["entfernung_m"] * sin(radians(p["neigung_deg"]))
        lat.extend([c[0], c[0] + l*cos(a)/111120])
        lon.extend([c[1], c[1] + l*sin(a)/(111500*cos(radians(c[0])))])
        tief.append(z0 + .2*(c[2]-z0))
    y, x = (max(lat)+min(lat))/2, (max(lon)+min(lon))/2
    r = max((max(lat)-min(lat))*56000, (max(lon)-min(lon))*41000) + 100
    maximum = dsm.maximum(y, x, r)
    return maximum, min(tief) - maximum - 150 - 4


def untersuchen(ordner, osm_ordner, aktuell=False):
    liste = json.loads(SCHNITT.read_text(encoding="utf-8"))
    frames = flug(liste)
    dsm = DSM(ordner)
    ort = {k: gebaeude(osm_ordner, dsm, k, aktuell) for k in OSM}
    ort["land"] = []
    feld = piazza(osm_ordner / "siena.osm")
    fehler = []
    for s in liste:
        key, z0 = s["einstellung"][:2], s["bezug_m"]
        haus = ort[s["ortsschluessel"]]
        von, bis = bild(s["beginn_s"]), bild(s["ende_s"])
        werte, strahlen, plaetze = [], {}, []
        luecken, rand, frei_feld = [], [], []
        kopf, spur = faden(s), []
        for i in range(von, bis):
            p, t = frames[i], i/HZ
            c = lage(p, z0)
            folge = lage(frames[min(i+1, bis-1)], z0)
            frei, nr, boden = nahraum(p, c, folge, dsm, haus, s["ortsschluessel"])
            werte.append((frei, t, nr, boden, c[2]))
            if not haus:
                k = kopf(t)
                ziel = k["lat"], k["lon"], dsm.hoehe(k["lat"], k["lon"])
                x, y = bildpunkt(p, z0, ziel)
                if not 0 < x < 1 or not 0 < y < 1 or any(
                        f["sekunde"] <= t < f["ende_s"] and abs(x-f["x"]) <= f["breite"]/2
                        and abs(y-f["y"]) <= f["hoehe"]/2 for f in s["fotos"]):
                    raise ValueError(f"Fadenkopf bei {t} s verdeckt oder außerhalb des Bildes")
                spur.append((x, y))
            for name, lat, lon, h, eigen in ZIELE.get(key, []):
                ziel = lat, lon, z0+h
                x, y = bildpunkt(p, z0, ziel)
                rest, ref = strahl(c, ziel, z0, haus, eigen)
                strahlen.setdefault(name, []).append((rest, t, ref, profil(c, ziel, dsm), x, y))
            if key == "05":
                luecken.append((t, spalt(p, z0, haus)))
            if key == "10":
                ziel = *CAMPO, z0
                plaetze.append((t, *strahl(c, ziel, z0, haus, None), *bildpunkt(p, z0, ziel)))
                xy_feld = [bildpunkt(p, z0, (*v, z0)) for v in feld]
                rand.append((t, min(min(x, 1-x, y, 1-y) for x, y in xy_feld)))
                # Neun Prüfpunkte in einer Raute im Platzinneren.
                muster = [(0, 0), (0, 30), (0, -30), (-40, 0), (40, 0),
                          (-21, 17), (21, 17), (-21, -17), (21, -17)]
                if i % 30 == 0:
                    frei_feld.append((t, sum(strahl(c, (CAMPO[0]+y/111120, CAMPO[1]+x/81100, z0),
                                                    z0, haus, None)[0] > 0 for x, y in muster)))
        eng, sek, obj, _, _ = min(werte)
        if eng < 8:
            fehler.append((key, "Nahraum"))
        print(f"{s['einstellung']}: Nahraum {eng:.2f} m bei {sek:.3f} s ({obj}), "
              f"DSM {min(v[3] for v in werte):.2f} m, min. Kamerahöhe {min(v[4] for v in werte):.2f} m")
        for name, reihe in strahlen.items():
            frei, t, ref, _, _, _ = min(reihe)
            if min(min(v[0], v[3]) for v in reihe) <= 0 or any(
                    not 0 < v[4] < 1 or not 0 < v[5] < 1 for v in reihe):
                fehler.append((key, name))
            print(f"  {name}: Dächer {frei:.2f} m bei {t:.3f} s ({ref}), "
                  f"DSM {min(v[3] for v in reihe):.2f} m, "
                  f"x {min(v[4] for v in reihe):.3f}–{max(v[4] for v in reihe):.3f}, "
                  f"y {min(v[5] for v in reihe):.3f}–{max(v[5] for v in reihe):.3f}")
        if not haus:
            berg, luft = land(frames[von:bis], z0, dsm)
            xx, yy = zip(*spur)
            print(f"  Fadenkopf x {min(xx):.4f}–{max(xx):.4f}, y {min(yy):.4f}–{max(yy):.4f}")
            print(f"  Achse bis 0,8 d: DSM-Maximum {berg:.2f} m, mindestens {luft:.2f} m Luft")
            if luft <= 0:
                fehler.append((key, "Hügel"))
        if luecken:
            print("  Spalt", [(t, round(g, 4)) for t, g in luecken if t in (52.1, 54.7, 56, 59, 62)])
            print("  Zuletzt unter 3,5 %", max((t for t, g in luecken if g < .035), default=None))
            if min(g for t, g in luecken if t >= 56) < .035:
                fehler.append((key, "Turmabstand"))
        if plaetze:
            print("  Letzte Verdeckung der Platzmitte", max((t for t, r, *_ in plaetze if r <= 0), default=None))
            print("  Letzter Anschnitt", max((t for t, v in rand if v < 0), default=None))
            print("  Freie Strahlen von 9", frei_feld)
            print("  Ab 108 s min. Luft zur Mitte", min(r for t, r, *_ in plaetze if t >= 108))
            if (min(r for t, r, *_ in plaetze if t >= 108) <= 0
                    or min(v for t, v in rand if t >= 108) < 0
                    or min(n for t, n in frei_feld if t >= 109) < 9):
                fehler.append((key, "Campo"))
    if fehler:
        raise SystemExit(f"Modellprobe mit Befund: {fehler}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("daten", type=Path)
    ap.add_argument("--osm", type=Path)
    ap.add_argument("--aktuell", action="store_true", help="Neuen OSM-Stand gesondert auswerten")
    args = ap.parse_args()
    untersuchen(args.daten, args.osm or args.daten, args.aktuell)
