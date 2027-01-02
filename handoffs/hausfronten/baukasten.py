"""Teil 57. Deskriptive Statistiken je Bauweise, keine Netzgewichte.

    python baukasten.py messungen.json -o baukasten.json --pruefort ort-03
    m = bauen(messungen, lesen(), prueforte=["ort-03"])
    v = vorhersage(m, haus)                      # Vergleich ohne Variation
    stil = profil(m, haus)                       # Bauweise mit Bereichen
    e = eintragen(m, haus, eintrag)              # Vorschlag für Zeichenprogramm

Hausfelder: id (anonym und stabil), ort (eindeutiger Ortsschlüssel),
gegend (größere Region), bauweise (genauer Tabellenname), alter (Kategorie),
hoehe_m (bis Traufe), breite_m (Front), optional block, karten_geschosse.
Gleiche Orte immer gleich kodieren, auch über Landes- und Sprachgrenzen.
Gruppierung vor der Messung festlegen. Ortsname allein ist keine Bauweise.

Eingabe: JSON-Liste oder Objekt mit messungen, prueforte und pruef_hashes.
Je Zeile die Hausfelder, quelle (öffentliche HTTPS-Referenz), lizenz, sha256,
werte und sicherheit (je Feld 0 bis 1). Eine Zeile je Front. nicht_lernen
sperrt die Aufnahme, gesperrt einzelne Felder. Unsichere Geometrie beim
Aufrufer unbedingt kennzeichnen. Herkunft und Lizenz am Original prüfen,
die technische Positivliste allein belegt keine Rechte.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import tempfile
import unicodedata
from bisect import bisect_right
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path
from statistics import NormalDist
from urllib.parse import urlsplit


MASSE = {
    "geschosse": "geschosse", "eg_m": "geschoss_eg_m", "og_m": "geschoss_m",
    "achse_m": "achse_m", "fenster_b_m": "fenster_b_m",
    "fenster_h_m": "fenster_h_m", "fensteranteil": "fensteranteil",
}
FLAGS = ("laeden", "balkone", "gesims", "sockel")
KLASSEN = {
    "erdgeschoss": ("Laden", "Bogengang", "Tür", "Tor"),
    "wandstoff": ("brick", "plaster", "stone", "wood", "glass", "concrete"),
}
FELDER = (*MASSE, *FLAGS, *KLASSEN, "wandfarbe")
HOEHEN, BREITEN = (7, 13, 22, 40), (6, 11, 20, 40)
MIN_SICHERHEIT, MIN_FOTOS = 0.65, 3  # Auswahlregeln, keine kalibrierten Wahrscheinlichkeiten


def lesen(pfad=None):
    """Liest die Vergleichstabelle unverändert, auch mit deren Nullwerten."""
    if pfad is None:
        pfad = Path(__file__).resolve().parents[2] / "kampagnen/welt/zutaten/bauweisen.json"
        if not pfad.exists():
            pfad = Path("bauweisen.json")
    return json.loads(Path(pfad).read_text(encoding="utf-8"))


def _json(d):
    return json.dumps(d, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":"))


def _hash(d):
    return hashlib.sha256(_json(d).encode()).hexdigest()


def _schluessel(x):
    s = unicodedata.normalize("NFKD", "" if x is None else str(x).casefold())
    return "".join(c for c in s if c.isalnum())


def _kennungen(werte):
    """Auch einen einzelnen Namen oder Hash als ganze Kennung behandeln."""
    return [werte] if isinstance(werte, str) else werte


def zulaessig(quelle, lizenz):
    """Geschlossene Kombinationen von Ursprung und Lizenz, kein Abruf."""
    if not isinstance(quelle, str) or not isinstance(lizenz, str):
        return False
    try:
        u = urlsplit(quelle)
        if (u.scheme != "https" or not u.path.strip("/") or u.netloc.lower() != u.hostname
                or any(c.isspace() or c == "\\" for c in quelle)):
            return False
    except ValueError:
        return False
    liz = re.sub(r"[ _-]", "", lizenz.lower())
    if u.hostname == "panoramax.ign.fr":
        return liz == "etalab2.0"
    if u.hostname in {"api.data.amsterdam.nl", "t1.data.amsterdam.nl"}:
        return liz == "ccby4.0"
    if u.hostname == "commons.wikimedia.org" or (
            u.hostname == "upload.wikimedia.org" and u.path.startswith("/wikipedia/commons/")):
        return liz in {"cc0", "cc01.0", "pd", "publicdomain"} or bool(
            re.fullmatch(r"ccby(?:[1234]\.0|2\.5)", liz))
    return False


def _zahl(x):
    return type(x) in (float, int) and math.isfinite(x)


def _wert(k, x):
    if k in MASSE:
        if not _zahl(x):
            return False
        if k == "fensteranteil":
            return 0 <= x <= 1
        if k == "geschosse":
            return 1 <= x <= 63 and int(x) == x
        return x > 0
    if k in FLAGS:
        return type(x) is bool
    if k in KLASSEN:
        return x in KLASSEN[k]
    return isinstance(x, str) and bool(re.fullmatch(r"#[a-fA-F0-9]{6}", x))


def _band(x, grenzen):
    if not _zahl(x) or x <= 0:
        return None
    i = bisect_right(grenzen, x)
    return [(0, *grenzen)[i], (*grenzen, None)[i]]


def _gruppe(h):
    name = h.get("bauweise")
    gegend, alter = _schluessel(h.get("gegend")), _schluessel(h.get("alter"))
    hoehe = _band(h.get("hoehe_m"), HOEHEN)
    breite = _band(h.get("breite_m"), BREITEN)
    if not all((name, gegend, alter, hoehe, breite)):
        return None, None
    key = f"{gegend}|{name}|{alter}|{hoehe[0]}|{breite[0]}"
    return key, dict(name=name, gegend=gegend,
                     erkennen=dict(alter=alter, hoehe_m=hoehe, breite_m=breite))


def _quantil(paare, q):
    grenze = math.fsum(w for _, w in paare) * q
    s = 0.0
    for x, w in sorted(paare):
        s += w
        if s + 1e-12 >= grenze:
            return x
    return max(paare)[0]


def _stat(k, belege, *, schwach=False):
    # Eine Aufnahme gibt insgesamt eine Stimme je Feld, auch mit Häuserzeile.
    anzahl = Counter(foto for foto, _, _ in belege)
    paare = [(x, 1 / anzahl[foto]) for foto, _, x in belege]
    d = dict(fronten=len(belege), fotos=len(anzahl), orte=len({o for _, o, _ in belege}),
             aktiv=not schwach and len(anzahl) >= MIN_FOTOS, herkunft="Frontmessung")
    if k in MASSE:
        d["wert"] = [_quantil(paare, q) for q in (0.1, 0.5, 0.9)]
        m = d["wert"][1]
        d["mad"] = round(_quantil([(abs(x - m), w) for x, w in paare], 0.5), 6)
    else:
        haeufigkeit = Counter()
        for x, w in paare:
            haeufigkeit[x] += w
        d["anteile"] = [[x, w / len(anzahl)] for x, w in sorted(haeufigkeit.items())]
        if k == "wandfarbe":
            # Beobachteter Ton nahe dem robusten Kanalmedian, keine Mischfarbe.
            rgb = {x: [int(x[i:i+2], 16) for i in (1, 3, 5)] for x in haeufigkeit}
            mitte = [_quantil([(rgb[x][i], w) for x, w in paare], 0.5) for i in range(3)]
            d["wert"] = min(sorted(rgb), key=lambda x: math.dist(rgb[x], mitte))
        else:
            d["wert"] = max(d["anteile"], key=lambda a: a[1])[0]
    return d


def _zusammenfassen(gruppe, zeilen):
    fotos = sorted({z[0] for z in zeilen})
    g = dict(gruppe, fronten=len(zeilen), fotos=len(fotos), fotos_sha256=fotos,
             orte=len({z[1] for z in zeilen}), merkmale={}, schwach={})
    for k in FELDER:
        liste = [(foto, ort, w[k]) for foto, ort, w, _ in zeilen if k in w]
        if liste:
            ziel = g if k in MASSE else g["merkmale"]
            ziel[MASSE.get(k, k)] = _stat(k, liste)
        schwach = [(foto, ort, s[k]) for foto, ort, _, s in zeilen if k in s]
        if schwach:
            g["schwach"][MASSE.get(k, k)] = _stat(k, schwach, schwach=True)
    return g


def _schreiben(pfad, d):
    """Atomar im selben Verzeichnis, vorhandenes Ergebnis bleibt bei Abbruch."""
    pfad = Path(pfad)
    temp = tempfile.NamedTemporaryFile(dir=pfad.parent, mode="w", encoding="utf-8", delete=False)
    try:
        with temp:
            json.dump(d, temp, indent=1, ensure_ascii=False, allow_nan=False)
            temp.write("\n")
        os.replace(temp.name, pfad)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def bauen(messungen, basis=None, *, prueforte=(), pruef_hashes=(), fortschritt=None):
    """Wiederaufnahme je fertiger Gruppe. Keine Bilder, Downloads oder Trainingsläufe."""
    m = deepcopy(lesen() if basis is None else basis)
    if "hausfronten" in m:
        raise ValueError("Unveränderte Vergleichstabelle als Basis erforderlich")
    namen = {b["name"] for b in m["bauweisen"]}
    test = {_schluessel(o) for o in _kennungen(prueforte)}
    test_fotos = {s.lower() for s in _kennungen(pruef_hashes)}
    if "" in test or any(not re.fullmatch("[0-9a-f]{64}", s) for s in test_fotos):
        raise ValueError("Ungültige Prüfkennung")
    ids, gruppen, beschreibung = set(), defaultdict(list), {}
    zaehler = Counter(eingang=0, genutzt=0, nur_schwach=0, gesperrt=0,
                      ohne_felder=0, nicht_zugeordnet=0)
    for r in messungen:
        zaehler["eingang"] += 1
        ort = _schluessel(r.get("ort"))
        foto = str(r.get("sha256", "")).lower()
        if not ort or not re.fullmatch("[0-9a-f]{64}", foto):
            raise ValueError("Eindeutiger Ortsschlüssel und SHA-256 erforderlich")
        if ort in test or foto in test_fotos:
            raise ValueError("Prüfort oder Prüffoto im Messsatz")
        if not zulaessig(r.get("quelle"), r.get("lizenz")):
            raise ValueError("Quelle oder Lizenz unzulässig")
        ident = "" if r.get("id") is None else str(r["id"]).strip()
        if not ident or ident in ids:
            raise ValueError("Fehlende oder doppelte Front-ID")
        ids.add(ident)
        if r.get("nicht_lernen"):
            zaehler["gesperrt"] += 1
            continue
        key, gruppe = _gruppe(r)
        if not key or r.get("bauweise") not in namen:
            zaehler["nicht_zugeordnet"] += 1
            continue
        w, schwach = {}, {}
        for k in FELDER:
            x = r["werte"].get(k)
            s = r["sicherheit"].get(k)
            if k in r.get("gesperrt", ()) or x is None or s is None:
                continue
            if not _zahl(s) or not 0 <= s <= 1 or not _wert(k, x):
                raise ValueError(f"Ungültiger Wert oder Sicherheit für {k}")
            if s > 0:
                ziel = w if s >= MIN_SICHERHEIT else schwach
                ziel[k] = x.upper() if k == "wandfarbe" else x
        if not w and not schwach:
            zaehler["ohne_felder"] += 1
            continue
        zaehler["genutzt" if w else "nur_schwach"] += 1
        gruppen[key].append((foto, ort, w, schwach))
        beschreibung[key] = gruppe

    daten = dict(
        schema=1, basis_sha256=_hash(m), eingang=dict(zaehler),
        fronten=zaehler["genutzt"] + zaehler["nur_schwach"],
        min_fotos=MIN_FOTOS, min_sicherheit=MIN_SICHERHEIT,
        hoehen_grenzen_m=list(HOEHEN), breiten_grenzen_m=list(BREITEN),
        regel="Untergrenze inklusive. P10, P50, P90 und mediane absolute Abweichung (MAD). "
              "Jedes Foto zählt pro Feld und Evidenzstufe einmal. Unter der Mindestzahl gilt "
              "die Basis. Schwache Indizien dienen nur der Diagnose. Fehlende Gruppen sind "
              "ungemessen. Keine trainierten Gewichte. SHA-256 über kanonisches JSON.",
        gruppen={},
    )
    if fortschritt is not None:
        fortschritt = Path(fortschritt)
        fortschritt.mkdir(parents=True, exist_ok=True)
        version = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    for key in sorted(gruppen):
        zeilen = sorted(gruppen[key], key=_json)
        p = None
        if fortschritt is not None:
            p = fortschritt / (_hash([version, key, zeilen]) + ".json")
        if p is not None and p.exists():
            g = lesen(p)
        else:
            g = _zusammenfassen(beschreibung[key], zeilen)
            if p is not None:
                _schreiben(p, g)
        g["belege_sha256"] = _hash(zeilen)
        daten["gruppen"][key] = g
    if gruppen:
        m["herkunft"]["Frontmessung"] = "Statistik aus Straßenfotos, Belege in der Messliste"
    m["hausfronten"] = daten
    return m


def _basis_gruppe(modell, haus):
    b = next((b for b in modell["bauweisen"] if b["name"] == haus.get("bauweise")), None)
    return b, modell["hausfronten"]["gruppen"].get(_gruppe(haus)[0], {})


def profil(modell, haus):
    """Vollständiger Bauweisen-Eintrag oder None, falls kein Stil zugeordnet ist."""
    b, g = _basis_gruppe(modell, haus)
    if not b:
        return None
    p = deepcopy(b)
    for feld in MASSE.values():
        if g.get(feld, {}).get("aktiv"):
            p[feld] = dict(wert=list(g[feld]["wert"]), herkunft="Frontmessung")
    return p


def _los(*teile):
    return int(_hash(teile)[:13], 16) / 2**52


def _variante(k, d, haus):
    # Gemeinsamer Anteil je Block. Ein gemeinsames Los für die Fenstergeometrie
    # vermeidet Kombinationen aus den entgegengesetzten Enden aller Bereiche.
    feld = "fenster" if k in ("achse_m", "fenster_b_m", "fenster_h_m") else k
    ort = haus.get("ort"), haus.get("block") or haus.get("gegend")
    # Gekoppelte Normalvariablen halten die Losnummer gleichverteilt, damit
    # auch seltene Farben am Rand der Verteilung ihren Anteil behalten.
    normal = NormalDist()
    def z(*teile):
        return normal.inv_cdf(max(1e-15, _los(*teile)))
    u = normal.cdf(0.6 * z(ort, feld) + 0.8 * z(ort, haus["id"], feld))
    if k in MASSE:
        a, b, c = d["wert"]
        x = a + 2*u*(b-a) if u <= 0.5 else b + (2*u-1)*(c-b)
        return int(x + 0.5) if k == "geschosse" else round(x, 6)
    for x, anteil in d["anteile"]:
        u -= anteil
        if u <= 0:
            return x
    return d["wert"]


def vorhersage(modell, haus, *, variante=False):
    """Vergleich gegen bauen([], basis) bei identischen Hausfeldern und variante=False."""
    b, g = _basis_gruppe(modell, haus)
    if variante and g and haus.get("id") in (None, ""):
        raise ValueError("Stabile, anonyme Haus-ID für Varianten erforderlich")
    werte, quelle, streuung = {}, {}, {}
    for k in FELDER:
        feld = MASSE.get(k, k)
        alt = (b or {}).get(feld) if k in MASSE else None
        d = (g if k in MASSE else g.get("merkmale", {})).get(feld)
        if d:
            streuung[k] = deepcopy(d)
        if d and d["aktiv"]:
            werte[k] = _variante(k, d, haus) if variante else d["wert"][1] if k in MASSE else d["wert"]
            quelle[k] = "Frontmessung"
        else:
            werte[k] = alt["wert"][1] if alt else None
            quelle[k] = "Basis" if alt else "unbekannt"
    n = haus.get("karten_geschosse")
    if _wert("geschosse", n):
        werte["geschosse"], quelle["geschosse"] = int(n), "Karte"
    if any(d["aktiv"] for d in streuung.values()):
        status = "gemessen"
    elif streuung:
        status = "zu_wenig_fotos"
    else:
        status = "nur_schwache_indizien" if g else "keine_messungen"
    return dict(werte=werte, herkunft=quelle, streuung=streuung, status=status)


def eintragen(modell, haus, eintrag):
    """Kopie der Hausangaben nach Karte und Amt, vor der Wandberechnung.

    Nur fehlende Angaben gewöhnlicher Wohnhäuser ergänzen. Einzelne Fenstermaße
    sind im heutigen Eingabeformat der Wand nicht frei einstellbar. Für diese
    Felder stehen profil() und vorhersage() getrennt zur Verfügung.
    """
    e = dict(eintrag)
    if e.get("class") not in ("house", "residential", "apartments", "detached",
                              "semidetached_house", "terrace") or e.get("subtype") == "religious":
        return e
    v = vorhersage(modell, haus, variante=True)
    w, q = v["werte"], v["herkunft"]
    if not e.get("num_floors") and q["geschosse"] in ("Karte", "Frontmessung"):
        if _zahl(haus.get("hoehe_m")) and 2.1 < haus["hoehe_m"] / w["geschosse"] < 6.5:
            e["num_floors"] = int(w["geschosse"])
    if not any(e.get(k) for k in ("facade_color", "facade_material", "amt_holz", "amt_stoff")):
        if w["wandfarbe"]:
            e["facade_color"] = w["wandfarbe"]
        if w["wandstoff"]:
            e["facade_material"] = w["wandstoff"]
    return e


def main():
    parser = argparse.ArgumentParser(description="Bauweisen mit örtlichen Frontstatistiken ergänzen")
    parser.add_argument("messliste", type=Path)
    parser.add_argument("-o", "--ausgabe", type=Path, default=Path("baukasten.json"))
    parser.add_argument("--basis", type=Path)
    parser.add_argument("--pruefort", action="append", default=[])
    args = parser.parse_args()
    d = lesen(args.messliste)
    if isinstance(d, list):
        d = {"messungen": d}
    m = bauen(d["messungen"], lesen(args.basis),
              prueforte=[*args.pruefort, *_kennungen(d.get("prueforte", []))],
              pruef_hashes=d.get("pruef_hashes", []),
              fortschritt=args.ausgabe.with_suffix(".fortschritt"))
    _schreiben(args.ausgabe, m)
    print("Fronten", m["hausfronten"]["fronten"], "· Gruppen", len(m["hausfronten"]["gruppen"]))


if __name__ == "__main__":
    main()
