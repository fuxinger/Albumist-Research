#!/usr/bin/env python3
"""Schnittliste → JSON-Liste für ../filmkamera/kamera_pruefen.py, Python ≥ 3.9."""
import argparse
from bisect import bisect_right
from datetime import datetime
import json
import math
from pathlib import Path
import sys

HZ = 60
FELDER = ("lat", "lon", "brennweite_mm", "entfernung_m", "neigung_deg", "richtung_deg")
SCHNITT = Path(__file__).with_name("schnitt.json")


def zahl(x):
    if type(x) not in (int, float) or not math.isfinite(x):
        raise ValueError(f"Endliche Zahl erwartet, erhalten {x!r}")
    return x


def bild(s):
    k = zahl(s) * HZ
    if abs(k - round(k)) > 1e-7:
        raise ValueError(f"{s} s liegt zwischen zwei Bildern")
    return round(k)


def entrollen(werte):
    """Über Nord auf dem kürzeren Bogen, erst bei der Ausgabe normalisieren."""
    y = [werte[0]]
    for v in werte[1:]:
        y.append(y[-1] + math.remainder(v - y[-1], 360))
    return y


def spline(x, y):
    """Natürlicher kubischer Spline, auch für ungleiche Abstände.

    Tridiagonales System der zweiten Ableitungen mit freien Enden.
    C² im Inneren, keine Verbindung zu einer anderen Einstellung.
    """
    h = [b - a for a, b in zip(x, x[1:])]
    if len(x) != len(y) or not h or min(h) <= 0:
        raise ValueError("Stützstellen müssen streng steigen")
    q = [(b - a) / d for a, b, d in zip(y, y[1:], h)]
    n = len(x)
    c, m = [0.] * n, [0.] * n
    for i in range(1, n - 1):
        a, b = h[i-1], h[i]
        diag = 2 * (a + b) - a * c[i-1]
        c[i] = b / diag
        m[i] = (6 * (q[i] - q[i-1]) - a * m[i-1]) / diag
    for i in range(n - 2, 0, -1):
        m[i] -= c[i] * m[i+1]

    def wert(t):
        if not x[0] <= t <= x[-1]:
            raise ValueError("Extrapolation ist kein Schnitt")
        if t == x[-1]:
            return y[-1]
        i = bisect_right(x, t) - 1
        b = (t - x[i]) / h[i]
        a = 1 - b
        return (a * y[i] + b * y[i+1]
                + ((a**3 - a) * m[i] + (b**3 - b) * m[i+1]) * h[i]**2 / 6)
    return wert


def kamera(p):
    for k in FELDER:
        zahl(p[k])
    if not (abs(p["lat"]) <= 90 and abs(p["lon"]) <= 180
            and p["brennweite_mm"] > 0 and p["entfernung_m"] > 0
            and 0 <= p["neigung_deg"] < 90):
        raise ValueError(f"Kamera außerhalb des Wertebereichs: {p}")


def flug(schnitt):
    """Stützpunkte schließen das Ende ein, die Ausgabe ist halboffen."""
    if not isinstance(schnitt, list) or not schnitt:
        raise ValueError("Leere oder ungültige Schnittliste")
    aus, namen = [], set()
    for s in schnitt:
        name = s["einstellung"]
        if not isinstance(name, str) or not name.strip() or name in namen:
            raise ValueError("Einstellungsname fehlt oder ist doppelt")
        namen.add(name)
        von, bis = bild(s["beginn_s"]), bild(s["ende_s"])
        if von != len(aus) or not von + 3 <= bis <= 120 * HZ:
            raise ValueError(f"{name}: Zeitlücke, Überlappung oder unzulässige Länge")
        punkte = s["stuetzpunkte"]
        x = [bild(p["sekunde"]) for p in punkte]
        if (len(x) < 2 or x[0] != von or x[-1] != bis
                or any(not 0 < b - a <= HZ // 2 for a, b in zip(x, x[1:]))):
            raise ValueError(f"{name}: Abstand oder Rand der Stützpunkte")
        for p in punkte:
            kamera(p)
            if p["einstellung"] != name:
                raise ValueError(f"{name}: falsche Schnittmarke")
        kurven = {}
        for feld in FELDER:
            y = [p[feld] for p in punkte]
            kurven[feld] = spline(x, entrollen(y) if feld in ("richtung_deg", "lon") else y)
        for i in range(von, bis):
            p = {k: fn(i) for k, fn in kurven.items()}
            p["richtung_deg"] %= 360
            p["lon"] = math.remainder(p["lon"], 360)
            p["einstellung"] = name
            kamera(p)  # Auch Überschwinger zwischen gültigen Stützpunkten erkennen.
            aus.append(p)
    return aus


def sonnenstand(zeit, lat, lon):
    """Geometrisches Sonnenzentrum in Grad, Nord über Ost, NOAA/Meeus.

    Lokale ISO-Zeit mit UTC-Versatz. Keine atmosphärische Refraktion.
    https://gml.noaa.gov/grad/solcalc/calcdetails.html
    """
    d = datetime.fromisoformat(zeit)
    if d.utcoffset() is None:
        raise ValueError("UTC-Versatz fehlt")
    rad, deg, sin, cos = math.radians, math.degrees, math.sin, math.cos
    t = (d.timestamp() / 86400 + 2440587.5 - 2451545) / 36525
    l = rad((280.46646 + t * (36000.76983 + t * .0003032)) % 360)
    g = rad(357.52911 + t * (35999.05029 - .0001537 * t))
    e = .016708634 - t * (.000042037 + .0000001267 * t)
    c = ((1.914602 - t * (.004817 + .000014 * t)) * sin(g)
         + (.019993 - .000101 * t) * sin(2 * g) + .000289 * sin(3 * g))
    omega = rad(125.04 - 1934.136 * t)
    lam = l + rad(c - .00569 - .00478 * sin(omega))
    eps = rad(23 + (26 + (21.448 - t * (46.815 + t * (.00059 - .001813 * t))) / 60) / 60
              + .00256 * cos(omega))
    dec = math.asin(sin(eps) * sin(lam))
    y = math.tan(eps / 2)**2
    eq = 4 * deg(y * sin(2*l) - 2*e*sin(g) + 4*e*y*sin(g)*cos(2*l)
                 - .5*y*y*sin(4*l) - 1.25*e*e*sin(2*g))
    minuten = d.hour * 60 + d.minute + d.second / 60 - d.utcoffset().total_seconds() / 60
    ha = rad((minuten + eq + 4 * lon) / 4 - 180)
    phi = rad(lat)
    az = math.atan2(sin(ha), cos(ha) * sin(phi) - math.tan(dec) * cos(phi))
    hoehe = math.asin(sin(phi) * sin(dec) + cos(phi) * cos(dec) * cos(ha))
    return {"azimut_deg": round((deg(az) + 180) % 360, 4), "hoehe_deg": round(deg(hoehe), 4)}


def weich(u):
    u = max(0., min(1., u))
    return u*u*(3 - 2*u)


def deckkraft(t, von, bis, ein, aus):
    if not von <= t < bis:
        return 0.
    return min(weich((t-von)/ein) if ein else 1., weich((bis-t)/aus) if aus else 1.)


def licht(fotos, t):
    """Echte Fotostände halten. In den zwei Reisezeitlücken keine rasenden Schatten."""
    def richtung(q):
        a, h = math.radians(q["azimut_deg"]), math.radians(q["hoehe_deg"])
        return math.sin(a)*math.cos(h), math.cos(a)*math.cos(h), math.sin(h)

    def stand(q, faktor=1):
        return {"azimut_deg": q["azimut_deg"], "hoehe_deg": q["hoehe_deg"],
                "direkt_faktor": q["direkt_faktor"]*faktor if q["hoehe_deg"] > 0 else 0}

    for f, g in zip(fotos, fotos[1:]):
        if t < f["ende_s"]:
            return stand(f["sonne"])
        if t < g["sekunde"]:
            u = (t-f["ende_s"])/(g["sekunde"]-f["ende_s"])
            if u <= .25:
                return stand(f["sonne"], 1-weich(4*u))
            if u >= .75:
                return stand(g["sonne"], weich(4*u-3))
            w = weich(2*u-.5)
            x, y, z = ((1-w)*a + w*b for a, b in zip(richtung(f["sonne"]), richtung(g["sonne"])))
            return {"azimut_deg": math.degrees(math.atan2(x, y)) % 360,
                    "hoehe_deg": math.degrees(math.atan2(z, math.hypot(x, y))),
                    "direkt_faktor": 0.}
    return stand(fotos[-1]["sonne"])


def faden(s):
    punkte = s["faden"]
    zeit = [p["sekunde"] for p in punkte]
    if (zeit[0] != s["beginn_s"] or zeit[-1] != s["ende_s"]
            or any(t >= u for t, u in zip(zeit, zeit[1:]))):
        raise ValueError("Zeitangaben des Fadens prüfen")
    if s["ortsschluessel"] == "land":
        fn = {k: spline(zeit, [p[k] for p in punkte]) for k in ("lat", "lon")}
        return lambda t: {k: f(t) for k, f in fn.items()}

    def kopf(t):
        j = min(len(zeit)-2, bisect_right(zeit, t)-1)
        w = weich((t-zeit[j])/(zeit[j+1]-zeit[j]))
        return {k: (1-w)*punkte[j][k]+w*punkte[j+1][k] for k in ("lat", "lon")}
    return kopf


def regie(schnitt, bilder):
    """Kameraliste optional für den Zeichner ergänzen. Zeit immer ab Filmanfang."""
    layout = schnitt[0]["film"]["layout"]
    titel, zeile = layout["titel"], layout["ort_tag"]
    for s in schnitt:
        von, bis = s["beginn_s"], s["ende_s"]
        kopf = faden(s)
        for i in range(bild(von), bild(bis)):
            t, p = i/HZ, bilder[i]
            p.update(sekunde=t, bezug_m=s["bezug_m"], fadenkopf=kopf(t),
                     sonne=licht(s["fotos"], t), foto=None, titel=None,
                     ort_tag={"text": zeile["muster"].format(**s),
                              "alpha": deckkraft(t, von, bis, zeile["ein_s"], zeile["aus_s"])})
            if s["titel"] and titel["von_s"] <= t < titel["bis_s"]:
                p["titel"] = {"text": s["titel"], "alpha": deckkraft(
                    t, titel["von_s"], titel["bis_s"], titel["ein_s"], titel["aus_s"])}
            for f in s["fotos"]:
                if f["sekunde"] <= t < f["ende_s"]:
                    p["foto"] = {k: f[k] for k in ("nr", "x", "y", "breite", "hoehe", "ausschnitt_xywh")}
                    p["foto"]["alpha"] = deckkraft(t, f["sekunde"], f["ende_s"], f["ein_s"], f["aus_s"])
    return bilder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schnitt", nargs="?", type=Path, default=SCHNITT)
    parser.add_argument("-o", "--ausgabe", type=Path, help="ohne -o auf die Standardausgabe")
    parser.add_argument("--regie", action="store_true", help="Zusätzlich Foto, Licht, Fadenkopf und Schrift")
    args = parser.parse_args()
    try:
        if args.ausgabe and args.ausgabe.resolve() == args.schnitt.resolve():
            raise ValueError("Ein- und Ausgabe müssen verschieden sein")
        schnitt = json.loads(args.schnitt.read_text(encoding="utf-8"))
        folge = flug(schnitt)
        if args.regie:
            regie(schnitt, folge)
        daten = json.dumps(folge, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n"
        if args.ausgabe:
            args.ausgabe.write_text(daten, encoding="utf-8")
        else:
            sys.stdout.write(daten)
    except (OSError, ValueError, TypeError, KeyError, ArithmeticError) as exc:
        print(f"Fehler im Flug: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
