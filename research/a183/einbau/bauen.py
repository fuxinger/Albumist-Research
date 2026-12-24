#!/usr/bin/env python3
"""A183, Einbau: die Regel als Tabelle für die App und unabhängige Prüfwerte. Rechnet nur mit Lernfotos, nie mit dem Prüfteil.

Schreibt neben sich:
  AlbumRuleTable.swift   regel.json (ohne die vier Alben, die bleiben) als Text, den die App beim ersten Gebrauch liest
  referenz.json          Fotos als Label-Werte, wie Albumist sie speichert, dazu die Sollwerte: Punkte, Alben, Kategorien, Störer
  bibliothek.json        900 davon mit Datum: welche Motiv-Alben heute und neu vorgeschlagen werden, was in vorhandene Alben dazukommt
  vision-labels.txt      alle Label-Namen, die Vision kennt (macOS 27, revision 2)
Die Fotos stehen nur als laufende Nummer darin, ohne Bild, Quelle oder Konto.

Aufruf: python3 bauen.py <Apple-Werte A139> <Apple-Werte A183> <Checkout albumist-ios>
"""
import hashlib, json, math, random, re, subprocess, sys
from collections import Counter
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parent))
import numpy as np

from albumregel import punkte
from daten import LABELS, lade

BLEIBT = {"seen", "kunst", "vogel", "blumen"}  # diese Alben behalten die Regel von heute (ergebnis.json)
DOKUMENT = ["document", "receipt", "printed_page", "envelope", "ticket"]  # documentLabels der App ohne die fünf, die Vision nicht kennt (Z429)
KARTEN = ["credit_card", "passport", "checkbook"]  # bleiben schon ab dem kleinsten gespeicherten Wert verborgen
STUFE = ["uncertain", "plausible", "likely"]
NEBENBEI = set("misc.clothing home.furniture home.interior home.realEstate home.garden misc.technology misc.shopping misc.collection "
               "work.tools work.documentation nature.landscape food.drink".split())  # incidentalThemes in ProposalEngine.swift
MIN_FOTOS, MIN_TAGE, HOECHSTENS = 15, 5, 8


def taxonomie(repo):
    text = subprocess.run(["git", "-C", repo, "show", "origin/main:Sources/AlbumistCore/Analysis/ContentClassifiers.swift"],
                          capture_output=True, text=True, check=True).stdout
    return {m[1]: re.findall(r'"([^"]+)"', m[2] or "") for m in re.finditer(r'^\s+c\("([^"]+)", "[^"]+", "[^"]+", \[([^\]]*)\]', text, re.M)}


def m(p):
    return math.log((p + .01) / .01) / math.log(101) if p > 0 else 0.


def punkte_von(regel, labels, utility=False, aesthetik=0.):
    """Absichtlich noch einmal geschrieben, nicht aus albumregel.py übernommen."""
    summe = regel["achse"]
    for name, wert in labels.items():
        summe += regel["gewichte"].get(name, 0.) * m(wert)
    if "hoechstes_von" in regel:
        return summe + regel["hoechstes_gewicht"] * m(max((labels.get(n, 0.) for n in regel["hoechstes_von"]), default=0.))
    return summe + regel["utility"] * utility + regel["aesthetik"] * aesthetik


def kategorien_heute(taxe, labels):
    aus = {}
    for album, namen in taxe.items():
        hoch = max((labels.get(n, 0.) for n in namen), default=0.)
        if hoch >= .35:
            aus[album] = 2 if hoch >= .8 else 1 if hoch >= .55 else 0
    return mit_eltern(aus)


def mit_eltern(aus):
    alle = dict(aus)
    for album, stufe in aus.items():
        if "." in album:
            eltern = album.split(".")[0]
            alle[eltern] = max(alle.get(eltern, 0), stufe)
    return alle


def kategorien_neu(taxe, regeln, labels):
    eigene = {}
    for album, namen in taxe.items():
        hoch = max((labels.get(n, 0.) for n in namen), default=0.)
        if hoch >= .35:
            eigene[album] = 2 if hoch >= .8 else 1 if hoch >= .55 else 0
    for album, regel in regeln.items():
        if punkte_von(regel, labels) > regel["schwelle"]:
            eigene[album] = 2
        elif eigene.get(album) == 2:
            eigene[album] = 1
    return mit_eltern(eigene)


def tabelle(regeln, stoerer, summe):
    zeilen = []

    def block(kopf, gewichte):
        zeilen.append(kopf)
        zeile = ""
        for name, g in sorted(gewichte.items()):
            paar = f"{name} {g!r}"
            if zeile and len(zeile) + len(paar) + 2 > 150:
                zeilen.append(zeile)
                zeile = ""
            zeile += ("  " if zeile else "") + paar
        zeilen.append(zeile)

    for album, r in regeln.items():
        block(f"album {album} {r['achse']!r} {r['schwelle']!r} {r['hoechstes_gewicht']!r} {' '.join(r['hoechstes_von'])}", r["gewichte"])
    block(f"papers {stoerer['achse']!r} {stoerer['schwelle']!r} {stoerer['utility']!r} {stoerer['aesthetik']!r}", stoerer["gewichte"])
    text = "\n".join(zeilen)
    swift = ["/// The learned album rule (A183, E30-149), made by `research/a183/einbau/bauen.py` in the research repo from `ergebnis/regel.json`.",
             "/// Never edited by hand: these very numbers were tested once, on photos nothing had been tuned on. Read by `AlbumRule`.", "///", "/// A line \"album <category> <base> <threshold> <weight of the highest> <labels the highest is taken from>\", then",
             "/// that album's labels, each with its weight; at the end \"papers <base> <threshold> <utility> <aesthetics>\" and its labels.",
             "enum AlbumRuleTable {", "    /// SHA-256 of `ergebnis/regel.json`.", f'    static let source = "{summe}"', '    static let text = """', *("    " + z for z in zeilen), '    """', "}", ""]
    return text, "\n".join(swift)


def lies(text):
    """Liest die Tabelle zurück, wie die App es tun soll."""
    alben, papiere, ziel = {}, None, None
    for zeile in text.splitlines():
        w = zeile.split()
        if w[0] == "album" and "." in w[1]:
            ziel = alben[w[1]] = {"achse": float(w[2]), "schwelle": float(w[3]), "hoechstes_gewicht": float(w[4]), "hoechstes_von": w[5:], "gewichte": {}}
        elif w[0] == "papers":
            ziel = papiere = dict(zip(("achse", "schwelle", "utility", "aesthetik"), map(float, w[1:]))) | {"gewichte": {}}
        else:
            ziel["gewichte"] |= {w[k]: float(w[k + 1]) for k in range(0, len(w), 2)}
    return alben, papiere


def main(apple139, apple183, repo):
    roh = (HIER.parent / "ergebnis/regel.json").read_bytes()
    regel, summe = json.loads(roh), hashlib.sha256(roh).hexdigest()
    kurz = {r["album"]: t for t, r in regel["alben"].items()}
    regeln = {r["album"]: r for t, r in regel["alben"].items() if t not in BLEIBT}
    stoerer, taxe = regel["stoerer"], taxonomie(repo)
    assert len(regeln) == 16 and all(sorted(r["hoechstes_von"]) == sorted(taxe[a]) for a, r in regeln.items())
    text, swift = tabelle(regeln, stoerer, summe)
    zurueck, papiere = lies(text)
    felder = ("achse", "schwelle", "hoechstes_gewicht", "hoechstes_von", "gewichte")
    assert zurueck == {a: {f: r[f] for f in felder} for a, r in regeln.items()} and papiere == stoerer
    assert max(map(len, swift.splitlines())) <= 160
    (HIER / "AlbumRuleTable.swift").write_text(swift)

    d = lade(apple139, apple183, pruefteil=False)
    namen = d.namen
    (HIER / "vision-labels.txt").write_text("\n".join(namen) + "\n")
    p = {a: punkte(r, d) - r["schwelle"] for a, r in regeln.items()}
    neu = {a: x > 0 for a, x in p.items()}
    heute = {a: d.label(LABELS[t]) >= .8 for a, t in kurz.items()}
    ps = punkte(stoerer, d) - stoerer["schwelle"]
    papier, karte = d.label(DOKUMENT) >= .5, d.label(KARTEN) > 0
    s_heute, s_neu = d.utility | papier, (ps > 0) | papier | karte

    wuerfel = random.Random(183)
    reihenfolge = np.array(sorted(range(len(d)), key=lambda k: hashlib.sha256(d.id[k].encode()).hexdigest()))
    wahl = []

    def nimm(maske, n):
        wahl.extend(k for k in [k for k in reihenfolge if maske[k]][:n])

    def knapp(x, n):
        for seite in (x > 0, x <= 0):
            wahl.extend(np.flatnonzero(seite)[np.argsort(np.abs(x[seite]), kind="stable")[:n]])

    reise = d.quelle == "reise"
    for a in regeln:
        nimm(heute[a] & neu[a] & reise, 5), nimm(~heute[a] & neu[a] & reise, 5), nimm(heute[a] & ~neu[a], 4), knapp(p[a], 2)
    for t in BLEIBT:
        nimm(heute[regel["alben"][t]["album"]] & reise, 3)
    for maske in (s_heute & (ps > 0), s_heute & (ps <= 0) & ~papier & ~karte, ~s_heute & (ps > 0), papier & (ps <= 0), karte):
        nimm(maske, 6)
    knapp(ps, 3)
    wahl = list(dict.fromkeys(int(k) for k in wahl))
    wuerfel.shuffle(wahl)

    def eintrag(nr, labels, utility, aesthetik, art=None):
        s = punkte_von(stoerer, labels, bool(utility), aesthetik or 0.)
        hoch = max((labels.get(n, 0.) for n in DOKUMENT), default=0.)
        alt = bool(utility) or hoch >= .5
        jung = alt if utility is None or aesthetik is None else s > stoerer["schwelle"] or hoch >= .5 or any(labels.get(n, 0.) > 0 for n in KARTEN)
        e = {"nr": nr, "labels": labels, "utility": utility, "aesthetics": aesthetik,
             "scores": {a: round(punkte_von(r, labels), 9) for a, r in regeln.items()}, "papersScore": round(s, 9),
             "today": {k: STUFE[v] for k, v in sorted(kategorien_heute(taxe, labels).items())},
             "new": {k: STUFE[v] for k, v in sorted(kategorien_neu(taxe, regeln, labels).items())}, "paperToday": alt, "paperNew": jung}
        return e | ({"case": art} if art else {})

    fotos = []
    for nr, k in enumerate(wahl, 1):
        labels = {namen[i]: round(float(d.gespeichert[k, i]), 6) for i in np.flatnonzero(d.gespeichert[k] > 0)}
        e = eintrag(nr, labels, bool(d.utility[k]), round(float(d.aesthetik[k]), 6))
        assert all((e["new"].get(a) == "likely") == bool(neu[a][k]) for a in regeln), "Runden ändert ein Album"
        assert all((e["today"].get(a) == "likely") == bool(heute[a][k]) for a in kurz), "Runden ändert ein Album von heute"
        assert e["paperToday"] == bool(s_heute[k]) and e["paperNew"] == bool(s_neu[k])
        fotos.append(e)
    echte = len(fotos)
    for art, labels, utility, aesthetik in [
            ("no labels", {}, False, .2), ("no labels, utility", {}, True, -.3), ("a label Vision does not know", {"not_a_label": .99}, False, 0.),
            ("only ocean: no longer enough", {"ocean": .95}, False, .4), ("only dog", {"dog": .95}, False, .4), ("only sunset", {"sunset_sunrise": .95}, False, .4),
            ("highest value", {"forest": 1.}, False, .4), ("lowest value stored by confidence", {"beach": .1, "ocean": .1}, False, .4),
            ("below the usual floor, kept because Vision is sure", {"beach": .04, "ocean": .03}, False, .4),
            ("utility unknown: as today", {"document": .6}, None, None), ("utility unknown: as today, photo", {"dog": .9}, None, None),
            ("score unknown: as today", {}, True, None), ("passport at the smallest value", {"passport": .1}, False, .3)]:
        fotos.append(eintrag(len(fotos) + 1, labels, utility, aesthetik, art))
    knappste = min(abs(e["scores"][a] - r["schwelle"]) for e in fotos for a, r in regeln.items())
    (HIER / "referenz.json").write_text(json.dumps({"rule": summe, "thresholds": {a: r["schwelle"] for a, r in regeln.items()} | {"papers": stoerer["schwelle"]},
                                                    "photos": fotos}, ensure_ascii=False, separators=(",", ":")).replace('{"nr"', '\n{"nr"') + "\n")

    # Eine kleine Mediathek aus den echten unter diesen Fotos
    gewicht = [4 if e["new"].get("misc.architecture") == "likely" else 1 for e in fotos[:echte]]
    bestand = [(f"p{k:03}", wuerfel.choices(range(echte), gewicht)[0], f"2026-{1 + k // 28 % 12:02}-{1 + k % 28:02}") for k in range(900)]

    def themen(feld, fertig=()):
        gruppen, tage = {}, {}
        for i, nr, tag in bestand:
            for a, stufe in fotos[nr][feld].items():
                if stufe == "likely":
                    gruppen.setdefault(a, []).append(i)
                    tage.setdefault(a, set()).add(tag)
        gut = sorted((a for a in gruppen if "." in a and a not in NEBENBEI and len(gruppen[a]) >= MIN_FOTOS and len(tage[a]) >= MIN_TAGE),
                     key=lambda a: (-len(gruppen[a]), a))
        da = [a for a in gut if a in fertig]
        gezeigt = da + [a for a in gut if a not in fertig][:max(0, HOECHSTENS - len(da))]
        return gruppen, gut, sorted(gezeigt, key=lambda a: (-len(gruppen[a]), a))

    alt, alt_gut, alt_da = themen("today")
    jung, jung_gut, jung_da = themen("new")
    hinten = [a for a in jung_gut if a not in jung_da]
    assert hinten and len(jung[jung_da[-1]]) > len(jung[hinten[0]]), "Der Schnitt nach acht muss eindeutig sein"
    letzter = hinten[-1]
    aus = {"photos": [[i, fotos[nr]["nr"], tag] for i, nr, tag in bestand],
           "today": {"enough": {a: len(alt[a]) for a in alt_gut}, "suggested": alt_da},
           "new": {"enough": {a: len(jung[a]) for a in jung_gut}, "suggested": jung_da,
                   "suggestedWithAnAlbumOf": {letzter: themen("new", {letzter})[2]}},
           "existingAlbums": {a: {"had": len(alt.get(a, [])), "suggested": len(jung.get(a, [])), "added": len(set(jung.get(a, [])) - set(alt.get(a, []))),
                                  "removed": 0, "after": len(set(jung.get(a, [])) | set(alt.get(a, [])))} for a in regeln}}
    (HIER / "bibliothek.json").write_text(json.dumps(aus, ensure_ascii=False, separators=(",", ":")).replace('],["p', '],\n["p').replace('},"', '},\n"') + "\n")
    print(f"{echte} echte Fotos, {len(fotos) - echte} erfundene; Abstand zur Schwelle mindestens {knappste:.2e}")
    print("Alben im Satz:", dict(Counter(a for e in fotos for a in regeln if e["new"].get(a) == "likely")))
    print("heute:", aus["today"], "\nneu:", aus["new"], "\nvorhanden:", aus["existingAlbums"])
    for n in ("AlbumRuleTable.swift", "referenz.json", "bibliothek.json", "vision-labels.txt"):
        print(f"{(HIER / n).stat().st_size:8} {hashlib.sha256((HIER / n).read_bytes()).hexdigest()[:16]} {n}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
