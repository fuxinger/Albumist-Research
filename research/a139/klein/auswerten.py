#!/usr/bin/env python3
"""A139 klein: aus den Rohwerten aller Teilnehmer die Kennzahlen und Urteile der fünf Aufgaben rechnen (PLAN.md).

Köpfe und Schwellen entstehen nur auf der Entwicklung (Vorhersagen dort fünffach überkreuz, Konten bleiben zusammen). Der Prüfteil
wird nur mit --pruefteil gelesen, und das genau einmal nach dem Einfrieren; ohne den Schalter rechnet das Skript dieselbe
Auswertung auf einer Hälfte der Entwicklung als Probelauf.

Aufruf: python3 auswerten.py <Ordner Rohwerte> <Ausgabe.json> [--pruefteil]
Ordner: apple/ (kopf.json, werte.jsonl, labels.f32, abdruck.f32), modelle/ (liste.tsv, siglip2.npz, pe.npz, dinov2.npz),
bilder.tsv (id, quelle, teil, gruppe), themen.tsv (Beschriftung des Reise-Satzes), coco.npz, stoerer.tsv, paare.tsv, wahl.tsv
"""
import csv, json, os, sys, warnings
from multiprocessing import get_context
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"  # die Köpfe laufen nebeneinander, je Prozess ein Kern
import numpy as np
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.preprocessing import StandardScaler

import regel

HIER = Path(__file__).resolve().parent
# Thema der Beschriftung: (Name in COCO, Vision-Labels des Albums in der App, ContentClassifiers.swift)
THEMEN = {
    "meer": ("meer", "ocean beach shore"), "berge": ("berge", "mountain hill cliff glacier"), "seen": (None, "lake"), "wald": (None, "forest jungle"),
    "sonne": (None, "sunset_sunrise"), "sehen": (None, "monument statue ruins"), "archi": (None, "skyscraper bridge tower castle fountain"),
    "kunst": (None, "art painting museum graffiti"), "essen": ("gerichte", "pizza pasta hamburger salad sushi steak soup sandwich cake dessert"),
    "boote": ("boote", "boat sailboat speedboat rowboat cruise_ship yacht kayak canoe"), "flug": ("flugzeuge", "airplane aircraft"),
    "zug": ("zuege", "train train_real train_station tramway railroad monorail"),
    "hund": ("hunde", "dog"), "katze": ("katzen", "cat kitten"), "pferd": ("pferde", "horse"), "vogel": ("voegel", "bird parrot gull swan hummingbird"),
    "auto": ("autos", "car automobile sportscar convertible suv"), "motorrad": ("motorraeder", "motorcycle scooter"),
    "fahrrad": ("fahrraeder", "bicycle"), "blumen": ("blumen", "flower blossom rose tulip sunflower"),
}
AUFGABE = {"1a": list(THEMEN)[:12], "1b": list(THEMEN)[12:]}
STOERER = ["beleg", "ticket", "karte", "dokument", "schild"]
DOKUMENT_LABELS = "document receipt printed_page paper envelope letter text menu ticket invoice".split()
ALBUM, SUCHE_KATEGORIE, SUCHE_LABEL = .8, .55, .5  # Schwellen der App
MIN_REISE, MIN_COCO = 40, 300
MIN_KOPF = 10  # weniger Ja-Beispiele auf der Entwicklung: kein Kopf, es bleibt bei Apple
ALLE_STOERER = "stoerer"
APPLE_REGELN, EIGENE = ["A2", "A3"], ["B", "C", "D"]


def tsv(pfad):
    with open(pfad, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


class Daten:
    def __init__(self, ordner, pruefteil):
        o = Path(ordner)
        bilder = [b for b in tsv(o / "bilder.tsv") if pruefteil or b["teil"] == "entwicklung"]
        kopf = json.loads((o / "apple/kopf.json").read_text())
        werte = {w["id"]: (k, w) for k, w in enumerate(map(json.loads, (o / "apple/werte.jsonl").read_text().splitlines()))}
        modelle, apple = tsv(o / "modelle/liste.tsv"), tsv(o / "apple/liste.tsv")
        platz = {z["id"]: k for k, z in enumerate(modelle)}
        pixel = {z["id"]: z["pixel"] for z in apple}
        if any(z["pixel"] != pixel.get(z["id"], z["pixel"]) for z in modelle):
            raise SystemExit("Teilnehmer haben verschiedene Bildpunkte gesehen")
        fehlt = [b["id"] for b in bilder if b["id"] not in werte or "fehler" in werte[b["id"]][1] or b["id"] not in platz]
        bilder = [b for b in bilder if b["id"] not in set(fehlt)]
        self.fehlt, self.namen = fehlt, kopf["labels"]
        self.id = np.array([b["id"] for b in bilder])
        self.quelle, self.gruppe = np.array([b["quelle"] for b in bilder]), np.array([b["gruppe"] for b in bilder])
        self.wo = {i: k for k, i in enumerate(self.id)}
        if pruefteil:
            self.pruef = np.array([b["teil"] == "pruef" for b in bilder])
        else:  # Probelauf: Gruppen der Entwicklung halbieren
            g = np.unique(self.gruppe)
            haelfte = set(np.random.default_rng(1).permutation(g)[: len(g) // 2])
            self.pruef = np.array([x in haelfte for x in self.gruppe])
        a, m = np.array([werte[i][0] for i in self.id]), np.array([platz[i] for i in self.id])
        self.labels = np.fromfile(o / "apple/labels.f32", "<f4").reshape(-1, len(self.namen))[a]
        abdruck = np.fromfile(o / "apple/abdruck.f32", "<f4").reshape(-1, kopf["abdruck_laenge"])[a]
        self.utility = np.array([werte[i][1].get("utility", False) for i in self.id])
        self.aesthetik = np.array([werte[i][1].get("aesthetik", 0.0) for i in self.id])
        self.merkmal = {"A2": np.log(self.labels + 1e-4), "A3": abdruck / np.linalg.norm(abdruck, axis=1, keepdims=True)}
        self.text = {}
        for arm, datei in (("B", "siglip2"), ("C", "pe"), ("D", "dinov2")):
            z = np.load(o / f"modelle/{datei}.npz")
            self.merkmal[arm] = z["bilder"][m].astype(np.float32)
            if "texte" in z:
                self.text[arm] = z["texte"]
        texte = json.loads((HIER / "texte.json").read_text())
        self.textplatz, k = {}, 0
        for name, saetze in texte.items():
            self.textplatz[name] = list(range(k, k + len(saetze)))
            k += len(saetze)
        # Wahrheit: Themen (1 ja, 0 nein, -1 unklar oder unbekannt), dazu alle Beschriftungen des Reise-Satzes
        self.wahr = {t: np.full(len(self.id), -1, np.int8) for t in [*THEMEN, *STOERER, "mensch"]}
        for z in tsv(o / "themen.tsv"):
            k = self.wo.get(z["id"])
            if k is not None:
                b = dict(x.split("=") for x in z["themen"].split() if x != "-")
                for t in self.wahr:
                    self.wahr[t][k] = {"j": 1, "u": -1}.get(b.get(t), 0)
        c = dict(np.load(o / "coco.npz"))
        spalte = {str(n): k for k, n in enumerate(c["themen"])}
        zeilen = np.array([(self.wo.get(f"c{int(i):012}", -1), r) for r, i in enumerate(c["ids"])])
        zeilen = zeilen[zeilen[:, 0] >= 0]
        for t, (n, _) in THEMEN.items():
            if n:
                self.wahr[t][zeilen[:, 0]] = c["wahr"][zeilen[:, 1], spalte[n]]
        # Störer: Art je Bild. Gutes Foto: Reisefoto sicher ohne Störer, COCO-Bild ohne Klassen, die Text tragen, oder ein Bild der
        # Störer-Sammlung ohne Text-Label („kein“), damit kein Kopf die Sammlung statt des Belegs lernt
        self.art = np.full(len(self.id), "", "U8")
        for z in tsv(o / "stoerer.tsv"):
            if z["id"] in self.wo:
                self.art[self.wo[z["id"]]] = z["art"]
        reise = self.quelle == "reise"
        for t in STOERER:
            self.art[reise & (self.wahr[t] == 1)] = t
        self.gut = reise & np.all([self.wahr[t] == 0 for t in STOERER], 0)
        self.gut[zeilen[:, 0]] = c["textfrei"][zeilen[:, 1]]
        self.gut |= self.art == "kein"
        self.art[self.art == "kein"] = ""

    def label(self, namen):
        return self.labels[:, [self.namen.index(n) for n in namen if n in self.namen]].max(1, initial=0)


def lerne(x, y, wo, c):
    s = StandardScaler().fit(x[wo])
    m = LogisticRegression(C=c, max_iter=300).fit(s.transform(x[wo]), y[wo])
    return lambda z: m.decision_function(s.transform(z))


def kopf(x, y, gruppe, lernen):
    """Logistischer Kopf: Werte für alle Bilder; für die Lernbilder überkreuz (Gruppen bleiben zusammen), damit Schwellen nicht zu
    gut aussehen. Die Dämpfung wird bei jedem Teilnehmer gleich aus drei Stufen nach den Überkreuz-Werten gewählt."""
    g, nr = np.unique(gruppe[lernen], return_inverse=True)
    teil = np.random.default_rng(0).permutation(len(g))[nr] % 5
    beste = None
    for c in (.001, .01, .1):
        kreuz = np.zeros(len(lernen))
        for f in range(5):
            rein = lernen[teil != f]
            if len(np.unique(y[rein])) == 2:
                kreuz[teil == f] = lerne(x, y, rein, c)(x[lernen[teil == f]])
        guete = average_precision_score(y[lernen], kreuz)
        if beste is None or guete > beste[0]:
            beste = (guete, c, kreuz)
    werte = lerne(x, y, lernen, beste[1])(x)
    werte[lernen] = beste[2]
    return werte


def ein_kopf(auftrag):
    warnings.filterwarnings("ignore", category=FutureWarning)
    d, (arm, was) = ein_kopf.daten, auftrag
    if was == ALLE_STOERER:
        y, klar = d.art != "", (d.art != "") | d.gut
    else:
        y, klar = d.wahr[was] == 1, (d.wahr[was] != -1) & np.isin(d.quelle, ["reise", "coco"])
    lernen = np.flatnonzero(klar & ~d.pruef)
    return kopf(d.merkmal[arm], y.astype(int), d.gruppe, lernen) if y[lernen].sum() >= MIN_KOPF else None


def alle_koepfe(d):
    auftraege = [(arm, was) for arm in EIGENE + APPLE_REGELN for was in [*THEMEN, ALLE_STOERER]] + [("A2", "mensch"), ("A2", "schild")]
    ein_kopf.daten = d
    with get_context("fork").Pool(int(os.environ.get("KERNE", os.cpu_count()))) as pool:
        return dict(zip(auftraege, pool.map(ein_kopf, auftraege, chunksize=1)))


def themen_werte(d, t, arm, variante):
    if variante == "kopf":
        return d.kopf[arm, t]
    v = d.text[arm][d.textplatz[t]].mean(0)
    return d.merkmal[arm] @ (v / np.linalg.norm(v))


def treffer(d, werte, nein, alt):
    """Schwelle auf der Entwicklung: höchstens so viele falsche Fotos wie Apple heute im selben Thema."""
    e = ~d.pruef
    wahr = np.where(nein, 0, 1)
    return werte > regel.schwelle(werte[e], wahr[e], int((alt & nein & e).sum()))


def zusatz(d, themen, W, gewaehlt):
    """Nur beschreibend: gefundene richtige Reisefotos je Thema, wenn jeder Teilnehmer, auch Apples rohes Label, 5 falsche Fotos je
    1.000 zeigen darf (Grenze auf den Nein-Bildern des Prüfteils). Zeigt, was hinter der strengen Schwelle der App liegt."""
    aus = {}
    for n in ["A1", *APPLE_REGELN, *EIGENE]:
        zeile = {}
        for k, t in enumerate(themen):
            werte = d.label(THEMEN[t][1].split()) if n == "A1" else themen_werte(d, t, n, gewaehlt[n])
            ja, nein = d.pruef & (d.quelle == "reise") & (W[:, k] == 1), d.pruef & (W[:, k] == 0)
            if werte is not None and ja.sum() >= MIN_KOPF:
                zeile[t] = round(100 * float((werte[ja] > np.sort(werte[nein])[::-1][int(.005 * nein.sum())]).mean()), 1)
        aus[n] = zeile | {"Mittel": round(float(np.mean(list(zeile.values()))), 1)} if zeile else {}
    return aus


def aufgabe1(d, name):
    themen = AUFGABE[name]
    W = np.stack([d.wahr[t] for t in themen], 1)
    alt = np.stack([d.label(THEMEN[t][1].split()) >= ALBUM for t in themen], 1)
    arme, gewaehlt = {}, {}
    e = ~d.pruef
    for arm in APPLE_REGELN + EIGENE:
        beste = None
        for variante in ["kopf", "text"] if arm in d.text else ["kopf"]:
            h = np.zeros_like(alt)
            for k, t in enumerate(themen):
                werte = themen_werte(d, t, arm, variante)
                h[:, k] = alt[:, k] if werte is None else treffer(d, werte, W[:, k] == 0, alt[:, k])
            guete = np.mean([h[e & (W[:, k] == 1), k].mean() for k in range(len(themen)) if (e & (W[:, k] == 1)).sum() >= MIN_KOPF])
            if beste is None or guete > beste[0]:
                beste = (guete, variante, h)
        arme[arm], gewaehlt[arm] = beste[2], beste[1]
    ergebnis, quellen = {"variante": gewaehlt}, {}
    for quelle, mindest in (("reise", MIN_REISE), ("coco", MIN_COCO)):
        zeilen = d.pruef & (d.quelle == quelle)
        spalten = [k for k in range(len(themen)) if (W[zeilen, k] == 1).sum() >= (mindest if d.voll else mindest // 4)]
        if not spalten:
            continue
        w, g = W[np.ix_(zeilen, spalten)], d.gruppe[zeilen]
        v = lambda x, y: regel.vergleich(w, g, x[np.ix_(zeilen, spalten)], y[np.ix_(zeilen, spalten)])
        gegen_a1 = {n: v(h, alt) for n, h in arme.items()}
        quellen[quelle] = gegen_a1
        beste = max(APPLE_REGELN, key=lambda n: gegen_a1[n]["gewinn"][0])
        ergebnis[quelle] = {"themen": [themen[k] for k in spalten], "ja": [int((W[zeilen, k] == 1).sum()) for k in spalten],
                            "gegen_A1": gegen_a1, "bester_apple_kopf": beste, "gegen_besten_kopf": {n: v(arme[n], arme[beste]) for n in EIGENE}}
    ergebnis["selten"] = {q: {t: int((W[d.pruef & (d.quelle == q), k] == 1).sum()) for k, t in enumerate(themen)} for q in ("reise", "coco")}
    ergebnis["zusatz_gefunden_bei_5_falschen_je_1000"] = zusatz(d, themen, W, gewaehlt)
    # 1a: Gewinn aus dem Reise-Satz, Richtung aus COCO; 1b: umgekehrt. Falsche Fotos und Verluste je Thema immer aus COCO.
    haupt, zweit = ("reise", "coco") if name == "1a" else ("coco", "reise")
    if haupt in quellen and "coco" in quellen:
        zusammen = {n: {**quellen["coco"][n], "gewinn": quellen[haupt][n]["gewinn"]} for n in arme}
        richtung = {n: quellen[zweit][n]["gewinn"][0] for n in arme} if zweit in quellen else {}
        ergebnis["urteil"] = regel.urteil({n: zusammen[n] for n in EIGENE}, {n: zusammen[n] for n in APPLE_REGELN},
                                          ergebnis[haupt]["gegen_besten_kopf"], richtung)
    return ergebnis


def bei_gleichen_verlusten(ja_arten, ja_gruppe, nein_gruppe, alt_ja, alt_nein, werte_ja, werte_nein, ziehungen=regel.ZIEHUNGEN):
    """Aufgabe 2: gefundene Störer je Art, wenn jeder Teilnehmer genau so viele gute Reisefotos verlieren darf wie die App heute.

    Je Bootstrap-Ziehung wird die Grenze jedes Teilnehmers neu gesetzt; so steckt ihre Unsicherheit im Intervall. Gezogen wird
    getrennt über Konten (gute Reisefotos) und über die Gruppen der Störer. Rückgabe: Name -> Ziehungen × Arten in Prozent,
    Zeile 0 ohne Ziehung.
    """
    z = np.random.default_rng(1)
    def gewichte(gruppe):
        n, nr = len(np.unique(gruppe)), np.unique(gruppe, return_inverse=True)[1]
        return np.concatenate([np.ones((1, n)), z.multinomial(n, np.full(n, 1 / n), ziehungen)]).astype(np.float32)[:, nr]
    gj, gn = gewichte(ja_gruppe), gewichte(nein_gruppe)
    je_art = np.stack([gj @ m.astype(np.float32) for m in ja_arten.T], 1)
    erlaubt = gn @ alt_nein.astype(np.float32)
    aus = {"A1": 100 * np.stack([gj @ (m & alt_ja).astype(np.float32) for m in ja_arten.T], 1) / je_art}
    for name in werte_ja:
        o = np.argsort(-werte_nein[name], kind="stable")
        verloren = np.cumsum(gn[:, o], 1)
        k = (verloren <= erlaubt[:, None]).sum(1)  # so viele der höchsten guten Fotos passen noch hinein
        grenze = np.append(werte_nein[name][o], -np.inf)[k]
        treffer = (werte_ja[name][None] > grenze[:, None]) * gj
        aus[name] = 100 * np.stack([treffer @ m.astype(np.float32) for m in ja_arten.T], 1) / je_art
    return aus


def aufgabe2(d):
    alt = d.utility | (d.label(DOKUMENT_LABELS) >= .5)
    ja, nein = d.pruef & (d.art != ""), d.pruef & d.gut & (d.quelle == "reise")
    mindest = MIN_REISE if d.voll else 10
    arten = [t for t in STOERER if (ja & (d.art == t)).sum() >= mindest]
    namen = APPLE_REGELN + EIGENE
    q = bei_gleichen_verlusten(np.stack([d.art[ja] == t for t in arten], 1), d.gruppe[ja], d.gruppe[nein], alt[ja], alt[nein],
                               {n: d.kopf[n, ALLE_STOERER][ja] for n in namen}, {n: d.kopf[n, ALLE_STOERER][nein] for n in namen})
    niveau = [100 * .05 / regel.EIGENE / 2, 100 * (1 - .05 / regel.EIGENE / 2)]
    spanne = lambda x: [float(x[0]), *map(float, np.nanpercentile(x[1:], niveau))]
    def v(a, b):
        r = q[a] - q[b]
        return {"gewinn": spanne(r.mean(1)), "falsche_je_1000": [0.0, 0.0, 0.0], "je_thema": [spanne(r[:, k]) for k in range(len(arten))],
                "gefunden_neu": float(q[a][0].mean()), "gefunden_alt": float(q[b][0].mean())}
    gegen = {n: v(n, "A1") for n in namen}
    beste = max(APPLE_REGELN, key=lambda n: gegen[n]["gewinn"][0])
    kopfvergleich = {n: v(n, beste) for n in EIGENE}
    fremd = {"kein": d.pruef & d.gut & (d.quelle == "stoerer"), "coco": d.pruef & d.gut & (d.quelle == "coco")}
    return {"arten": arten, "ja": [int((ja & (d.art == t)).sum()) for t in arten], "gute_reisefotos": int(nein.sum()),
            "davon_verliert_A1": int((alt & nein).sum()), "A1_haelt_fuer_stoerer_je_1000": {k: round(1000 * float(alt[m].mean()), 1) for k, m in fremd.items() if m.any()},
            "gegen_A1": gegen, "bester_apple_kopf": beste, "gegen_besten_kopf": kopfvergleich,
            "urteil": regel.urteil({n: gegen[n] for n in EIGENE}, {n: gegen[n] for n in APPLE_REGELN}, kopfvergleich)}


def schoen(d):
    aus = {"A1": d.aesthetik}
    for arm, t in d.text.items():
        gut, schlecht = (t[d.textplatz[n]].mean(0) for n in ("schoen", "misslungen"))
        aus[arm] = d.merkmal[arm] @ (gut - schlecht)
    return aus


def aufgabe3(d, wahl):
    """Fuchs' Wahl je Paar gegen die Reihenfolge jedes Teilnehmers. Bei rund 60 Paaren nur ein Hinweis, nie ein Urteil."""
    paare = [(d.wo[z["links"]], d.wo[z["rechts"]], z["wahl"]) for z in wahl if z["wahl"] in ("links", "rechts") and z["links"] in d.wo and z["rechts"] in d.wo]
    if not paare:
        return {"paare": 0}
    aus = {"paare": len(paare)}
    for n, s in schoen(d).items():
        r = [float((s[a] > s[b]) == (w == "links")) for a, b, w in paare]
        z = np.random.default_rng(1).choice(r, (10_000, len(r))).mean(1)
        aus[n] = [round(100 * x, 1) for x in (np.mean(r), *np.percentile(z, [2.5, 97.5]))]
    return aus


def aufgabe4(d, paare):
    p = [(d.wo[z["a"]], d.wo[z["b"]], z["gleich"] == "j", z["gruppe"]) for z in paare if z["gleich"] in ("j", "n") and z["a"] in d.wo and z["b"] in d.wo]
    a, b, ja, gruppe = (np.array(x) for x in zip(*p))
    e = ~d.pruef[a]
    _, g = np.unique(gruppe, return_inverse=True)
    aus, gefunden = {"paare_pruef": int((~e).sum()), "davon_gleich": int((ja & ~e).sum())}, {}
    for arm in ["A3", *EIGENE]:
        m = d.merkmal[arm] / np.linalg.norm(d.merkmal[arm], axis=1, keepdims=True)
        s = (m[a] * m[b]).sum(1)
        kandidaten = [x for x in np.unique(s[e]) if ja[e][s[e] >= x].mean() >= .95]
        grenze = min(kandidaten) if kandidaten else np.inf
        gefunden[arm] = s >= grenze
    z = np.random.default_rng(1)
    pruefgruppen = np.unique(g[~e])
    summe = lambda h: np.array([[(h & ja & ~e & (g == k)).sum(), (ja & ~e & (g == k)).sum(), (h & ~e & (g == k)).sum()] for k in pruefgruppen], float)
    s = {n: summe(h) for n, h in gefunden.items()}
    w = np.concatenate([np.ones((1, len(pruefgruppen))), z.multinomial(len(pruefgruppen), np.full(len(pruefgruppen), 1 / len(pruefgruppen)), 10_000)])
    zahl = {n: w @ x for n, x in s.items()}
    rate = {n: 100 * x[:, 0] / x[:, 1] for n, x in zahl.items()}
    niveau = [.05 / len(EIGENE) / 2 * 100, 100 - .05 / len(EIGENE) / 2 * 100]
    spanne = lambda x: [round(float(v), 2) for v in (x[0], *np.nanpercentile(x[1:], niveau))]
    for n in gefunden:
        aus[n] = {"gefunden": spanne(rate[n]), "davon_richtig": round(100 * float(zahl[n][0, 0] / max(zahl[n][0, 2], 1)), 1)}
        if n != "A3":
            aus[n]["mehr_als_A3"] = spanne(rate[n] - rate["A3"])
    besser = [n for n in EIGENE if aus[n]["mehr_als_A3"][0] >= 10 and aus[n]["mehr_als_A3"][1] > 5 and aus[n]["davon_richtig"] >= 90]
    aus["urteil"] = (["Eigenes Modell lohnt sich", besser] if besser else ["Apple reicht", ["A3"]] if aus["A3"]["gefunden"][0] >= 80 and aus["A3"]["davon_richtig"] >= 90
                     else ["Unklar", []])
    return aus


def suche_der_app(d, themen, begriffe, z, richtig):
    """Richtige unter den ersten zehn, wie die App heute sucht (Search.swift): Treffer müssen alle Begriffe erfüllen; findet das
    nichts, bleibt der Begriff mit den meisten Treffern. Zuerst kommen Fotos mit sicheren Kategorien, innerhalb gleicher
    Sicherheit zählt der erwartete Anteil (die App sortiert dort nach Datum)."""
    alle, sicher = [], []
    for t in begriffe:
        k = d.label([x for c in themen[t]["kategorien"] for x in KATEGORIEN[c]])[z]
        alle.append((k >= SUCHE_KATEGORIE) | (d.label(themen[t]["labels"])[z] >= SUCHE_LABEL))
        sicher.append(k >= ALBUM)
    drin = np.all(alle, 0)
    if not drin.any():
        k = int(np.argmax([x.sum() for x in alle]))
        drin, sicher = alle[k], [sicher[k]]
    punkte, frei, gut = np.sum(sicher, 0), 10, 0.0
    for p in sorted(set(punkte[drin]), reverse=True):
        stufe = drin & (punkte == p)
        nimm = min(frei, int(stufe.sum()))
        gut += richtig[stufe].mean() * nimm
        frei -= nimm
    return gut


def aufgabe5(d):
    f = json.loads((HIER / "anfragen.json").read_text())
    zeilen = np.flatnonzero(d.pruef & (d.quelle == "reise") & np.array([i in d.beschriftet for i in d.id]))
    aus, je = {"anfragen": []}, {n: [] for n in ("A1", "A2", "B", "C")}
    for nr, q in enumerate(f["anfragen"]):
        klar = np.all([d.wahr[t][zeilen] != -1 for t in q["ja"] + q["nein"]], 0)
        z = zeilen[klar]
        richtig = np.all([d.wahr[t][z] == 1 for t in q["ja"]] + [d.wahr[t][z] == 0 for t in q["nein"]], 0)
        if richtig.sum() < 5:
            continue  # vorher festgelegt: unter fünf richtigen Fotos sagt „unter den ersten zehn“ nichts
        n = min(10, int(richtig.sum()))
        je["A1"] += [suche_der_app(d, f["app_themen"], q["app"], z, richtig) / n] * 2
        punkte = np.zeros(len(z))
        for t, vorzeichen in [(t, 1) for t in q["ja"]] + [(t, -1) for t in q["nein"]]:
            s = d.kopf["A2", t]
            if s is not None:
                punkte = punkte - np.logaddexp(0, -vorzeichen * s[z])
        je["A2"] += [richtig[np.argsort(-punkte, kind="stable")[:10]].sum() / n] * 2
        for arm in ("B", "C"):
            for s in range(2):
                v = d.text[arm][d.textplatz[f"suche{nr:02}"][s]]
                je[arm].append(richtig[np.argsort(-(d.merkmal[arm][z] @ v), kind="stable")[:10]].sum() / n)
        aus["anfragen"].append({"de": q["de"], "richtige_fotos": int(richtig.sum())} | {n: [round(float(x), 2) for x in v[-2:]] for n, v in je.items()})
    k = len(aus["anfragen"])
    if not k:
        return aus
    x = {n: 100 * np.array(v).reshape(k, 2).mean(1) for n, v in je.items()}
    w = np.concatenate([np.full((1, k), 1 / k), np.random.default_rng(1).multinomial(k, np.full(k, 1 / k), 10_000) / k])
    q = [.05 / len(EIGENE) / 2 * 100, 100 - .05 / len(EIGENE) / 2 * 100]
    def verglichen(a, b):
        r = w @ (x[a] - x[b])
        return {"gewinn": [float(r[0]), *map(float, np.percentile(r[1:], q))], "falsche_je_1000": [0, 0, 0], "je_thema": []}
    gegen = {n: verglichen(n, "A1") for n in ("A2", "B", "C")}
    aus |= {"unter_den_ersten_zehn": {n: round(float(v.mean()), 1) for n, v in x.items()}, "gegen_A1": gegen,
            "gegen_A2": {n: verglichen(n, "A2") for n in ("B", "C")}}
    aus["urteil"] = regel.urteil({n: gegen[n] for n in ("B", "C")}, {"A2": gegen["A2"]}, aus["gegen_A2"])
    return aus


KATEGORIEN = {"nature.sea": THEMEN["meer"][1], "nature.mountain": THEMEN["berge"][1], "nature.lake": "lake", "nature.forest": THEMEN["wald"][1],
              "nature.sunset": "sunset_sunrise", "misc.landmark": THEMEN["sehen"][1], "misc.architecture": THEMEN["archi"][1], "misc.art": THEMEN["kunst"][1],
              "food.dish": THEMEN["essen"][1], "food.restaurant": "restaurant dining_room", "vehicle.boat": THEMEN["boote"][1],
              "vehicle.airplane": THEMEN["flug"][1], "vehicle.train": THEMEN["zug"][1], "animal.dog": "dog", "animal.bird": THEMEN["vogel"][1],
              "vehicle.car": THEMEN["auto"][1], "vehicle.bicycle": "bicycle", "nature.flower": THEMEN["blumen"][1]}
KATEGORIEN = {k: v.split() for k, v in KATEGORIEN.items()}


def main():
    ordner, ziel, voll = Path(sys.argv[1]), Path(sys.argv[2]), "--pruefteil" in sys.argv
    d = Daten(ordner, voll)
    d.voll, d.beschriftet = voll, {z["id"] for z in tsv(ordner / "themen.tsv")}
    d.kopf = alle_koepfe(d)
    aus = {"pruefteil": voll, "fassungen": {"numpy": np.__version__, "sklearn": sklearn.__version__}, "bilder": {q: [int((~d.pruef & (d.quelle == q)).sum()), int((d.pruef & (d.quelle == q)).sum())] for q in np.unique(d.quelle)},
           "fehlende_bilder": len(d.fehlt), "1a": aufgabe1(d, "1a"), "1b": aufgabe1(d, "1b"), "2": aufgabe2(d)}
    if (ordner / "wahl.tsv").exists():
        aus["3"] = aufgabe3(d, tsv(ordner / "wahl.tsv"))
    aus["4"], aus["5"] = aufgabe4(d, tsv(ordner / "paare.tsv")), aufgabe5(d)
    ziel.write_text(json.dumps(aus, ensure_ascii=False, indent=1))
    for k in ("1a", "1b", "2", "4", "5"):
        print(k, aus[k].get("urteil"))


if __name__ == "__main__":
    main()
