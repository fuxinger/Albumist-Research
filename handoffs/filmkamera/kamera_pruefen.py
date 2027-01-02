#!/usr/bin/env python3
"""Kamerafolge mit 60 Hz prüfen. Python ab 3.9, nur Standardbibliothek.

Eine Liste von Objekten, ein Objekt je Bild. lat/lon sind das Kameralot in
Grad, entfernung_m ist die Strecke auf der optischen Achse zum Ziel auf
einer gemeinsamen waagerechten Bezugsebene. Die Höhe folgt aus d·cos(t).
Die Annahme eines ebenen Bezugs pro Einstellung ist wichtig: Ein nachgeführter
wechselnder Geländetreffer anstelle des Bezugs kann falsche Rucke erzeugen.
Das Bewegungsmodell schätzt, was eine ruhende Szene in Zieltiefe täte.
"""
import argparse
import json
import math
import statistics
import sys
from itertools import groupby

HZ = 60
SENSOR_H = 36.0
SENSOR_B = SENSOR_H * 1206 / 2622
PUNKTE = ((0, 0), (-.30, -.20), (.30, -.20), (-.30, .20), (.30, .20))
GRENZEN = {
    "STILLSTAND": {"unter_B_s": .012, "ruhig_unter_B_s": .006, "dauer_s": 1.25},
    "TEMPO": {"ueber_B_s": .30, "ruhig_ueber_B_s": .15, "dauer_s": .20},
    "DREHUNG": {"ueber_gier_grad_s": 12, "ruhig_ueber_gier_grad_s": 6,
                "ueber_neigung_grad_s": 9, "ruhig_ueber_neigung_grad_s": 4.5, "dauer_s": .10},
    "ZOOM": {"ueber_abs_dlnf_s": .20, "ruhig_ueber_abs_dlnf_s": .10, "dauer_s": .20},
    "RUCK": {"ueber_B_s2": 2.4, "ruhig_ueber_B_s2": 1.2, "dauer_s": 0,
             "messung": "Maximum aus Betrag der mittleren Vektoränderung und Median der fünf Änderungsbeträge je Sekunde",
             "oder": "Messpunkt auf oder hinter der Kamera"},
    "HORIZONT": {"ausserhalb_von_oben": [.04, .48], "oder_himmel_anteil_unter": .04,
                 "dauer_s": 3.0, "ueber_schnitte": True},
    "VERDECKT": {"verdeckt_anteil_ueber": .20, "dauer_s": .20},
    "WAND": {"nah_anteil_ueber": .35, "nah_wenn_tiefe_unter_vielfache_entfernung": .08, "dauer_s": .10},
    "KOLLISION": {"wandabstand_m_unter": 2, "dauer_s": 0},
    "ZU_KURZ": {"bilder_unter": 3, "dauer_s": 0},
    "LEER": {"bilder": 0, "dauer_s": 0},
}
FELDER = {
    "lat": ("breite", "latitude"),
    "lon": ("laenge", "länge", "longitude", "long"),
    "brennweite_mm": ("brennweite", "focal_length_mm"),
    "entfernung_m": ("entfernung", "distance_m"),
    "neigung_deg": ("neigung", "tilt_deg"),
    "richtung_deg": ("richtung", "heading_deg", "yaw_deg"),
}
OPTIONAL = ("himmel_anteil", "verdeckt_anteil", "nah_anteil", "wandabstand_m")
PAARE = {"STILLSTAND", "TEMPO", "DREHUNG", "ZOOM"}


def _lesen(bild, nr):
    if not isinstance(bild, dict):
        raise ValueError(f"Bild {nr} muss ein Objekt sein.")
    b = {}
    for feld in (*FELDER, *OPTIONAL):
        werte = [bild[k] for k in (feld, *FELDER.get(feld, ())) if k in bild]
        if not werte and feld in OPTIONAL:
            continue
        if len(werte) != 1:
            raise ValueError(f"Bild {nr} braucht genau einen Wert für {feld}.")
        v = werte[0]
        if type(v) not in (int, float) or not math.isfinite(v):
            raise ValueError(f"Bild {nr} hat keine endliche Zahl für {feld}.")
        if ((feld == "lat" and abs(v) > 90) or (feld == "lon" and abs(v) > 180)
                or (feld == "neigung_deg" and not 0 <= v <= 90)
                or (feld in ("brennweite_mm", "entfernung_m") and v <= 0)
                or (feld.endswith("_anteil") and not 0 <= v <= 1)
                or (feld == "wandabstand_m" and v < 0)):
            raise ValueError(f"Bild {nr} hat einen unzulässigen Wert für {feld}.")
        b[feld] = v
    if "einstellung" in bild and "shot" in bild:
        raise ValueError(f"Bild {nr} hat zwei Schnittmarkierungen.")
    name = bild.get("einstellung", bild.get("shot", 1))
    if type(name) not in (str, int) or (isinstance(name, str) and not name.strip()):
        raise ValueError(f"Bild {nr} braucht eine ganze Zahl oder Text als Einstellung.")
    b["einstellung"] = name
    b["richtung_deg"] %= 360
    t, a = map(math.radians, (b["neigung_deg"], b["richtung_deg"]))
    st, ct, sa, ca = math.sin(t), math.cos(t), math.sin(a), math.cos(a)
    # Lokales System Ost, Nord, oben. Rollwinkel ist null.
    b["rechts"] = (ca, -sa, 0)
    b["oben"] = (ct*sa, ct*ca, st)
    b["blick"] = (st*sa, st*ca, -ct)
    b["hoehe"] = b["entfernung_m"] * ct
    b["horizont"] = .5 - b["brennweite_mm"] * ct / (SENSOR_H * st) if st else -math.inf
    return b


def _winkel(delta):
    return math.remainder(delta, 360)


def _schritt(a, b):
    # WGS84, Tangentialebene um die mittlere Breite eines 1/60-s-Schritts.
    phi = math.radians((a["lat"] + b["lat"]) / 2)
    e2 = 6.6943799901413165e-3
    q = 1 - e2 * math.sin(phi)**2
    n = 6378137 / math.sqrt(q)
    m = n * (1 - e2) / q
    ost = math.radians(_winkel(b["lon"] - a["lon"])) * n * math.cos(phi)
    nord = math.radians(b["lat"] - a["lat"]) * m
    return ost, nord, b["hoehe"] - a["hoehe"]


def _fluss(a, b):
    """Einen festen Punkt der alten Aufnahme in der neuen Kamera abbilden."""
    delta = _schritt(a, b)
    d, f = a["entfernung_m"], a["brennweite_mm"]
    vektoren = []
    for x, y in PUNKTE:
        p = [d * (a["blick"][j] + x*SENSOR_B/f*a["rechts"][j]
                  + y*SENSOR_H/f*a["oben"][j]) - delta[j] for j in range(3)]
        rechts, oben, tiefe = (sum(u*v for u, v in zip(p, b[k]))
                               for k in ("rechts", "oben", "blick"))
        if tiefe <= 0:
            return None
        skala = b["brennweite_mm"] / tiefe
        vx = HZ * (rechts * skala / SENSOR_B - x)
        vy = HZ * (oben * skala - y*SENSOR_H) / SENSOR_B
        if not math.isfinite(vx) or not math.isfinite(vy):
            raise ValueError("Projektion außerhalb des Zahlenbereichs.")
        vektoren.append((vx, vy))
    tempo = statistics.median(math.hypot(*v) for v in vektoren)
    return tempo, vektoren


def _aenderung(vorher, jetzt):
    # Reines Zoomen und Drehung um die Bildmitte können sich bei einfacher
    # Mittelung aufheben. Der Median verlangt Bewegung an mindestens 3 Punkten.
    delta = [(u-x, v-y) for (x, y), (u, v) in zip(vorher, jetzt)]
    gemeinsam = math.hypot(*(statistics.mean(achse) for achse in zip(*delta)))
    lokal = statistics.median(math.hypot(*p) for p in delta)
    return max(gemeinsam, lokal) * HZ


def _zeit(i):
    return round(i / HZ, 6)


def _ereignisse(regel, indizes):
    # Ausgabe als halboffene Zeitintervalle. Bei Paaren bezeichnet i den
    # zweiten Frame, das tatsächlich gemessene Intervall beginnt bei i−1.
    minimum = max(1, round(HZ * GRENZEN[regel]["dauer_s"]))
    for _, gruppe in groupby(enumerate(indizes), lambda p: p[1] - p[0]):
        folge = [i for _, i in gruppe]
        if len(folge) >= minimum:
            von = folge[0] - int(regel in PAARE)
            bis = von + len(folge)
            yield {"regel": regel, "von_s": _zeit(von), "bis_s_exklusiv": _zeit(bis),
                   "erkannt_s": _zeit(von + minimum - 1 + int(regel in PAARE)),
                   "von_bild": von, "bis_bild_exklusiv": bis}


def _note(treffer, von, bis):
    regeln = {e["regel"] for e in treffer}
    if "ZU_KURZ" in regeln:
        return 6
    note = min(6, 1 + len(regeln))
    if regeln & {"RUCK", "VERDECKT", "WAND"}:
        note = max(4, note)
    if "KOLLISION" in regeln or any(
        e["regel"] in ("HORIZONT", "STILLSTAND") and e["von_bild"] <= von
        and e["bis_bild_exklusiv"] >= bis - int(e["regel"] == "STILLSTAND")
        for e in treffer
    ):
        note = max(note, 5)
    return note


def pruefen(bilder, ruhig=False):
    """Liefert Treffer und Noten. Bildnummern beginnen bei null."""
    if not isinstance(bilder, list):
        raise ValueError("Eingabe muss eine Liste von Bildern sein.")
    if not bilder:
        return {"bilder": 0, "note": 6, "verstoesse": [{"regel": "LEER", "von_s": 0}],
                "einstellungen": []}
    frames = [_lesen(b, i) for i, b in enumerate(bilder)]
    if any("einstellung" in b or "shot" in b for b in bilder) and not all(
            "einstellung" in b or "shot" in b for b in bilder):
        raise ValueError("Schnittmarkierung entweder bei allen Bildern oder bei keinem angeben.")

    def grenze(regel, feld):
        return GRENZEN[regel][("ruhig_" if ruhig else "") + feld]

    schnitte = [0] + [i for i in range(1, len(frames))
                      if frames[i]["einstellung"] != frames[i-1]["einstellung"]] + [len(frames)]
    ereignisse, himmel = [], []
    for von, bis in zip(schnitte, schnitte[1:]):
        verletzt = {k: [] for k in GRENZEN}
        if bis - von < GRENZEN["ZU_KURZ"]["bilder_unter"]:
            verletzt["ZU_KURZ"].append(von)
        vorher = None
        for i in range(von, bis):
            b = frames[i]
            h = GRENZEN["HORIZONT"]
            unten, oben = h["ausserhalb_von_oben"]
            if not unten - 1e-12 <= b["horizont"] <= oben + 1e-12 or b.get("himmel_anteil", 1) < h["oder_himmel_anteil_unter"]:
                himmel.append(i)
            if b.get("verdeckt_anteil", 0) > GRENZEN["VERDECKT"]["verdeckt_anteil_ueber"]:
                verletzt["VERDECKT"].append(i)
            if b.get("nah_anteil", 0) > GRENZEN["WAND"]["nah_anteil_ueber"]:
                verletzt["WAND"].append(i)
            if b.get("wandabstand_m", math.inf) < GRENZEN["KOLLISION"]["wandabstand_m_unter"]:
                verletzt["KOLLISION"].append(i)
            if i == von:
                continue
            a = frames[i-1]
            if (abs(_winkel(b["richtung_deg"] - a["richtung_deg"])) * HZ > grenze("DREHUNG", "ueber_gier_grad_s") + 1e-9
                    or abs(b["neigung_deg"] - a["neigung_deg"]) * HZ > grenze("DREHUNG", "ueber_neigung_grad_s") + 1e-9):
                verletzt["DREHUNG"].append(i)
            if abs(math.log(b["brennweite_mm"]) - math.log(a["brennweite_mm"])) * HZ > grenze("ZOOM", "ueber_abs_dlnf_s") + 1e-9:
                verletzt["ZOOM"].append(i)
            werte = _fluss(a, b)
            if werte is None:
                verletzt["RUCK"].append(i)
                vorher = None
                continue
            tempo, vektoren = werte
            if tempo < grenze("STILLSTAND", "unter_B_s") - 1e-9:
                verletzt["STILLSTAND"].append(i)
            if tempo > grenze("TEMPO", "ueber_B_s") + 1e-9:
                verletzt["TEMPO"].append(i)
            if vorher is not None and _aenderung(vorher, vektoren) > grenze("RUCK", "ueber_B_s2") + 1e-7:
                verletzt["RUCK"].append(i)
            vorher = vektoren
        for regel, werte in verletzt.items():
            ereignisse.extend(_ereignisse(regel, werte))
    ereignisse.extend(_ereignisse("HORIZONT", himmel))
    ereignisse.sort(key=lambda e: (e["von_bild"], e["regel"]))
    einstellungen = []
    for von, bis in zip(schnitte, schnitte[1:]):
        treffer = [e for e in ereignisse if e["von_bild"] < bis and e["bis_bild_exklusiv"] > von]
        einstellungen.append({
            "einstellung": frames[von]["einstellung"], "von_s": _zeit(von),
            "bis_s_exklusiv": _zeit(bis), "note": _note(treffer, von, bis),
            "regeln": sorted({e["regel"] for e in treffer}),
            "messanteile": {k: sum(k in b for b in frames[von:bis]) / (bis - von) for k in OPTIONAL}
        })
    return {"bilder": len(bilder), "ruhig": ruhig, "verstoesse": ereignisse,
            "einstellungen": einstellungen}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("datei", nargs="?", default="-", help="JSON-Datei, sonst Standardeingabe")
    parser.add_argument("--ruhig", action="store_true", help="Bewegung reduzieren")
    args = parser.parse_args()
    try:
        if args.datei == "-":
            bilder = json.load(sys.stdin)
        else:
            with open(args.datei, encoding="utf-8") as datei:
                bilder = json.load(datei)
        ausgabe = pruefen(bilder, args.ruhig)
    except (OSError, ValueError, ArithmeticError) as exc:
        print(json.dumps({"fehler": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(ausgabe, indent=2, ensure_ascii=False, allow_nan=False))
    return int(bool(ausgabe["verstoesse"]))


if __name__ == "__main__":
    sys.exit(main())
