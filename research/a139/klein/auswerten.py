#!/usr/bin/env python3
"""A139 klein: aus den Rohwerten aller Teilnehmer die Kennzahlen und Urteile der fünf Aufgaben rechnen (PLAN.md).

Köpfe und die Wahl zwischen Text und Kopf entstehen nur auf der Entwicklung (überkreuz, Konten bleiben zusammen). Der Prüfteil wird nur mit
--pruefteil gelesen, und das genau einmal nach dem Einfrieren; ohne den Schalter rechnet dasselbe auf einer Hälfte der Entwicklung.

Aufruf: python3 auswerten.py <Ordner Rohwerte> <Ausgabe.json> [--pruefteil]
Ordner: apple/ (kopf.json, liste.tsv, werte.jsonl, labels.f32, abdruck.f32), modelle/ (liste.tsv, siglip2.npz, pe.npz, dinov2.npz),
bilder.tsv (hauptliste.py), themen.tsv, paare.tsv und kappa.json (beschriftung.py), coco.npz, später wahl.tsv (Fuchs' Paare).
Neben der Ausgabe entsteht <Ausgabe>.npz mit den Werten je Bild und Teilnehmer, damit sich alles unabhängig nachrechnen lässt.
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
HAUPTQUELLE = {"1a": "reise", "1b": "coco"}
KATEGORIEN = {"nature.sea": "meer", "nature.mountain": "berge", "nature.lake": "seen", "nature.forest": "wald", "nature.sunset": "sonne", "misc.landmark": "sehen",
              "misc.architecture": "archi", "misc.art": "kunst", "food.dish": "essen", "vehicle.boat": "boote", "vehicle.airplane": "flug", "vehicle.train": "zug",
              "animal.dog": "hund", "animal.bird": "vogel", "vehicle.car": "auto", "vehicle.bicycle": "fahrrad", "nature.flower": "blumen"}
KATEGORIEN = {k: THEMEN[t][1].split() for k, t in KATEGORIEN.items()} | {"food.restaurant": ["restaurant", "dining_room"], "sport.hiking": ["hiking", "trail", "backpack"]}
STOERER = ["beleg", "ticket", "karte", "dokument", "schild"]
ALLE_STOERER = "stoerer"
DOKUMENT_LABELS = "document receipt printed_page paper envelope letter text menu ticket invoice".split()
ALBUM, DOKUMENT, SUCHE_KATEGORIE, SUCHE_LABEL = .8, .5, .55, .5  # Schwellen der App
OBEN_AB, OBEN = 12, 6  # Search.swift: ab mehr als 12 Treffern stehen die 6 sichersten oben
MIN_REISE, MIN_COCO, MIN_KOPF, MIN_KAPPA = 40, 300, 10, .7
MENSCHEN_JA, MENSCHEN_NEIN = .6, .2  # Menschenprobe: mindestens 9 von 14 bestätigten gesehen, höchstens 1 von 6 verneinten als ja
APPLE, EIGENE = ["A1s", "A2", "A3", "A4"], ["B", "C", "D"]
MIT_KOPF = ["A2", "A3", "A4", *EIGENE]
QUELLEN = ("reise", "coco", "stoerer")


def tsv(pfad):
    with open(pfad, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


class Daten:
    def __init__(self, ordner, voll):
        o = Path(ordner)
        self.voll = voll
        bilder = [b for b in tsv(o / "bilder.tsv") if voll or b["teil"] == "entwicklung"]
        kopf = json.loads((o / "apple/kopf.json").read_text())
        werte = {w["id"]: (k, w) for k, w in enumerate(map(json.loads, (o / "apple/werte.jsonl").read_text().splitlines()))}
        modelle, apple = tsv(o / "modelle/liste.tsv"), tsv(o / "apple/liste.tsv")
        platz = {z["id"]: k for k, z in enumerate(modelle)}
        pixel = {z["id"]: z["pixel"] for z in apple}
        if any(z["pixel"] != pixel.get(z["id"], z["pixel"]) for z in modelle):
            raise SystemExit("Teilnehmer haben verschiedene Bildpunkte gesehen")
        fehlt = {b["id"] for b in bilder if b["id"] not in werte or "fehler" in werte[b["id"]][1] or b["id"] not in platz}
        bilder = [b for b in bilder if b["id"] not in fehlt]
        self.fehlt, self.namen = sorted(fehlt), kopf["labels"]
        self.id = np.array([b["id"] for b in bilder])
        self.quelle, self.gruppe = np.array([b["quelle"] for b in bilder]), np.array([b["gruppe"] for b in bilder])
        self.wo = {i: k for k, i in enumerate(self.id)}
        if voll:
            self.pruef = np.array([b["teil"] == "pruef" for b in bilder])
        else:  # Probelauf: Gruppen der Entwicklung halbieren
            g = np.unique(self.gruppe)
            haelfte = set(np.random.default_rng(1).permutation(g)[: len(g) // 2])
            self.pruef = np.array([x in haelfte for x in self.gruppe])
        a, m = np.array([werte[i][0] for i in self.id]), np.array([platz[i] for i in self.id])
        self.labels = np.fromfile(o / "apple/labels.f32", "<f4").reshape(-1, len(self.namen))[a]
        abdruck = np.fromfile(o / "apple/abdruck.f32", "<f4").reshape(-1, kopf["abdruck_laenge"])[a]
        self.utility = np.array([bool(werte[i][1].get("utility", False)) for i in self.id])
        self.aesthetik = np.array([werte[i][1].get("aesthetik", 0.0) for i in self.id])
        self.merkmal = {"A2": np.log(self.labels + 1e-4), "A3": abdruck / np.linalg.norm(abdruck, axis=1, keepdims=True)}
        self.merkmal["A4"] = np.concatenate([self.merkmal["A2"], self.merkmal["A3"]], 1)
        self.text = {}
        for arm, datei in (("B", "siglip2"), ("C", "pe"), ("D", "dinov2")):
            z = np.load(o / f"modelle/{datei}.npz")
            self.merkmal[arm] = z["bilder"][m].astype(np.float32)
            if "texte" in z:
                self.text[arm] = z["texte"]
        self.textplatz, k = {}, 0
        for name, saetze in json.loads((HIER / "texte.json").read_text()).items():
            self.textplatz[name] = list(range(k, k + len(saetze)))
            k += len(saetze)
        self.wahrheit(o)

    def wahrheit(self, o):
        """Je Thema 1 ja, 0 nein, -1 unklar oder unbekannt: Reisefotos und Störer-Bilder aus der Beschriftung, COCO aus seinen Flächen."""
        self.wahr = {t: np.full(len(self.id), -1, np.int8) for t in [*THEMEN, *STOERER, "mensch"]}
        self.beschriftet = np.zeros(len(self.id), bool)
        for z in tsv(o / "themen.tsv"):
            if (k := self.wo.get(z["id"])) is not None:
                self.beschriftet[k] = True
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
        s = np.stack([self.wahr[t] for t in STOERER])
        self.stoerer = self.beschriftet & (s == 1).any(0)
        self.gut = self.beschriftet & (s == 0).all(0)  # sicher kein Störer
        # Themen, bei denen sich zwei Beschrifter zu selten einig sind oder die Menschenprobe widerspricht, tragen im Reise-Satz kein Urteil
        self.kappa = json.loads((o / "kappa.json").read_text())
        menschen = self.kappa["menschen"]  # Thema -> [bestätigt und auch gesehen, bestätigt, verneint und doch ja, verneint]
        self.unsicher = [t for t in self.wahr if (self.kappa.get(t) or 0) < MIN_KAPPA
                         or t in menschen and (menschen[t][0] < MENSCHEN_JA * menschen[t][1] or menschen[t][2] > MENSCHEN_NEIN * menschen[t][3])]

    def label(self, namen):
        return self.labels[:, [self.namen.index(n) for n in namen if n in self.namen]].max(1, initial=0)


# ---- Werte der Teilnehmer ----

def lerne(x, y, wo, c, gewicht):
    s = StandardScaler().fit(x[wo])
    m = LogisticRegression(C=c, max_iter=300).fit(s.transform(x[wo]), y[wo], gewicht[wo])
    return lambda z: m.decision_function(s.transform(z))


def kopf(x, y, gruppe, lernen, gewicht):
    """Logistischer Kopf: Werte für alle Bilder; für die Lernbilder überkreuz (Gruppen bleiben zusammen), damit die Wahl zwischen
    Text und Kopf ehrlich ist. Die Dämpfung wird bei jedem Teilnehmer gleich aus drei Stufen nach den Überkreuz-Werten gewählt."""
    g, nr = np.unique(gruppe[lernen], return_inverse=True)
    teil = np.random.default_rng(0).permutation(len(g))[nr] % 5
    beste = None
    for c in (.001, .01, .1):
        kreuz = np.zeros(len(lernen))
        for f in range(5):
            rein = lernen[teil != f]
            if len(np.unique(y[rein])) == 2:
                kreuz[teil == f] = lerne(x, y, rein, c, gewicht)(x[lernen[teil == f]])
        guete = average_precision_score(y[lernen], kreuz, sample_weight=gewicht[lernen])
        if beste is None or guete > beste[0]:
            beste = (guete, c, kreuz)
    werte = lerne(x, y, lernen, beste[1], gewicht)(x)
    werte[lernen] = beste[2]
    return werte


def ein_kopf(auftrag):
    warnings.filterwarnings("ignore", category=FutureWarning)
    d, (arm, was) = ein_kopf.daten, auftrag
    if was == ALLE_STOERER:
        y, klar = d.stoerer, d.stoerer | d.gut
    else:
        y, klar = d.wahr[was] == 1, (d.wahr[was] != -1) & np.isin(d.quelle, ["reise", "coco"])
    klar = klar & ~d.pruef
    gewicht = klar.astype(float)
    if was == ALLE_STOERER:  # In jeder Quelle wiegen Störer und gute Fotos gleich viel; so lernt niemand die Herkunft statt des Inhalts
        for q in ("reise", "stoerer"):
            hier = klar & (d.quelle == q)
            for art in (y, ~y):
                gewicht[hier & art] = hier.sum() / 2 / max((hier & art).sum(), 1)
    lernen = np.flatnonzero(klar)
    return kopf(d.merkmal[arm], y.astype(int), d.gruppe, lernen, gewicht) if y[lernen].sum() >= MIN_KOPF else None


def alle_koepfe(d):
    auftraege = [(arm, was) for arm in MIT_KOPF for was in [*THEMEN, ALLE_STOERER]] + [("A2", "mensch"), ("A2", "schild")]
    ein_kopf.daten = d
    with get_context("fork").Pool(int(os.environ.get("KERNE", os.cpu_count()))) as pool:
        return dict(zip(auftraege, pool.map(ein_kopf, auftraege, chunksize=1)))


def textwert(d, arm, name):
    """C hat nur Englisch gelernt und bekommt nur den englischen Satz, B beide."""
    v = d.text[arm][d.textplatz[name][1:] if arm == "C" else d.textplatz[name]].mean(0)
    return d.merkmal[arm] @ (v / np.linalg.norm(v))


def werte(d, arm, was, variante="kopf"):
    """Rangwert je Bild. A1s: Apples Labels wie in der App, nur mit gelernter statt fester Schwelle. Fehlt ein Kopf (zu wenige
    Beispiele), rechnet ein eigenes Modell mit seinem Text und jeder andere mit A1s."""
    apple = d.label(DOKUMENT_LABELS) + .5 * d.utility if was == ALLE_STOERER else d.label(THEMEN[was][1].split())
    if arm == "A1s":
        return apple
    if variante == "text" or (d.kopf[arm, was] is None and arm in d.text):
        return np.max([textwert(d, arm, t) for t in STOERER], 0) if was == ALLE_STOERER else textwert(d, arm, was)
    return apple if d.kopf[arm, was] is None else d.kopf[arm, was]


def variante(d, arm, themen, quelle):
    """Text oder Kopf, gewählt nach der mittleren Präzision auf der Entwicklung, in der Quelle, aus der die Hauptzahl kommt."""
    if arm not in d.text:
        return "kopf"
    guete = {}
    for v in ("kopf", "text"):
        g = []
        for t in themen:
            ja = d.stoerer if t == ALLE_STOERER else d.wahr[t] == 1
            klar = (d.stoerer | d.gut) if t == ALLE_STOERER else d.wahr[t] != -1
            z = klar & (d.quelle == quelle) & ~d.pruef
            if ja[z].sum() >= MIN_KOPF:
                g.append(average_precision_score(ja[z], werte(d, arm, t, v)[z]))
        guete[v] = np.mean(g) if g else 0
    return max(guete, key=guete.get)


# ---- Aufgaben 1 und 2 ----

def ziehungen(d):
    """Gemeinsame Bootstrap-Gewichte aller Bilder des Prüfteils, je Quelle getrennt gezogen: Reisefotos über Konten, sonst über Bilder."""
    d.zeile = np.full(len(d.id), -1)
    teile, n = [], 0
    for k, q in enumerate(QUELLEN):
        wo = np.flatnonzero(d.pruef & (d.quelle == q))
        d.zeile[wo] = np.arange(n, n + len(wo))
        n += len(wo)
        teile.append(regel.gewichte(d.gruppe[wo], 1 + k))
    d.g = np.concatenate(teile, 1)


def gefunden(d, was, ja, nein, heute, varianten):
    """Je Teilnehmer und Ziehung der Anteil gefundener Ja-Bilder, wenn alle so viele Nein-Bilder treffen wie die App heute.
    ja: Name -> Maske, für jede ein eigener Anteil. Dazu die falschen Reisefotos je 1.000 in der Stichprobe."""
    n = np.flatnonzero(nein & d.pruef)
    gn = d.g[:, d.zeile[n]]
    erlaubt = gn[:, heute[n]].sum(1, dtype=np.int32)
    masken = {k: np.flatnonzero(m & d.pruef) for k, m in ja.items()}
    reise = n[d.quelle[n] == "reise"]
    aus, falsch = {k: {} for k in ja}, {}
    for arm in ["A1", *APPLE, *EIGENE]:
        if arm == "A1":
            w, grenze = heute.astype(float), np.full(len(d.g), .5)
        else:
            w = werte(d, arm, was, varianten[arm])
            grenze = regel.grenzen(w[n], erlaubt, gn)
        for k, m in masken.items():
            aus[k][arm] = regel.anteil(w[m], grenze, d.g[:, d.zeile[m]])
        falsch[arm] = round(1000 * float((w[reise] > grenze[0]).mean()), 2) if len(reise) else None
    return aus, falsch


def vergleiche(q, beste=None):
    """q: Teilnehmer -> Ziehungen × Themen. Alle gegen A1, die eigenen Modelle auch gegen die beste Apple-Regel."""
    gegen = {n: regel.vergleich(q[n], q["A1"]) for n in APPLE + EIGENE}
    beste = beste or max(APPLE, key=lambda n: gegen[n]["gewinn"][0])  # in der zweiten Quelle dieselbe Regel wie in der ersten
    return {"gegen_A1": gegen, "beste_apple_regel": beste, "gegen_beste": {n: regel.vergleich(q[n], q[beste]) for n in EIGENE}}


def faelle_urteil(haupt, zweit):
    gegen = haupt["gegen_A1"]
    return regel.urteil({n: gegen[n] for n in EIGENE}, {n: gegen[n] for n in APPLE}, haupt["gegen_beste"],
                        zweit and zweit["gegen_A1"], zweit and zweit["gegen_beste"])


def aufgabe1(d, name):
    haupt = HAUPTQUELLE[name]
    zweit = "coco" if haupt == "reise" else "reise"
    varianten = {arm: variante(d, arm, AUFGABE[name], haupt) for arm in APPLE + EIGENE}
    mindest = {"reise": MIN_REISE if d.voll else 10, "coco": MIN_COCO if d.voll else MIN_COCO // 4}
    sammlung, themen, falsche, zahl = {q: {} for q in mindest}, {q: [] for q in mindest}, {}, {q: {} for q in mindest}
    for t in AUFGABE[name]:
        # Im Reise-Satz zählt ein Thema nur, wenn sich die Beschrifter einig sind; COCO bringt seine eigene Wahrheit mit
        erlaubt = np.isin(d.quelle, ["coco"] if t in d.unsicher else ["reise", "coco"])
        ja = {q: (d.wahr[t] == 1) & erlaubt & (d.quelle == q) for q in mindest}
        for q in mindest:
            zahl[q][t] = int(((d.wahr[t] == 1) & (d.quelle == q) & d.pruef).sum())
        ja = {q: m for q, m in ja.items() if (m & d.pruef).sum() >= mindest[q]}
        if not ja:
            continue
        heute = d.label(THEMEN[t][1].split()) >= ALBUM
        r, falsche[t] = gefunden(d, t, ja, (d.wahr[t] == 0) & erlaubt, heute, varianten)
        for q in ja:
            themen[q].append(t)
            for arm, x in r[q].items():
                sammlung[q].setdefault(arm, []).append(x)
    aus = {"variante": varianten, "ja_im_pruefteil": zahl, "zu_uneinig_beschriftet": [t for t in AUFGABE[name] if t in d.unsicher], "falsche_reisefotos_je_1000": falsche}
    for q in (haupt, zweit):
        if themen[q]:
            aus[q] = {"themen": themen[q]} | vergleiche({arm: np.stack(x, 1) for arm, x in sammlung[q].items()}, aus.get(haupt, {}).get("beste_apple_regel"))
    aus["gegenprobe"] = zweit if zweit in aus else "keine"
    aus["urteil"] = faelle_urteil(aus[haupt], aus.get(zweit)) if haupt in aus else ("Unklar", ["zu wenige Fotos in der Hauptquelle"])
    aus["zusatz_gefunden_bei_5_falschen_je_1000"] = zusatz(d, themen["reise"], varianten)
    return aus


def zusatz(d, themen, varianten):
    """Nur beschreibend: gefundene Reisefotos, wenn jeder 5 falsche je 1.000 zeigen darf. Zeigt, was hinter der strengen Schwelle liegt."""
    aus = {}
    for arm in APPLE + EIGENE:
        zeile = {}
        for t in themen:
            w, z = werte(d, arm, t, varianten[arm]), d.pruef & (d.quelle == "reise")
            nein = np.sort(w[z & (d.wahr[t] == 0)])[::-1]
            zeile[t] = round(100 * float((w[z & (d.wahr[t] == 1)] > nein[int(.005 * len(nein))]).mean()), 1)
        aus[arm] = zeile | ({"Mittel": round(float(np.mean(list(zeile.values()))), 1)} if zeile else {})
    return aus


def aufgabe2(d):
    """Hauptvergleich nur in der Störer-Sammlung: Störer gegen gute Bilder derselben Herkunft, so gewinnt niemand, der bloß die Herkunft
    erkennt. Gegenprobe: dieselben Störer gegen gute Reisefotos, von denen nicht mehr verloren gehen dürfen als heute."""
    heute = d.utility | (d.label(DOKUMENT_LABELS) >= DOKUMENT)
    varianten = {arm: variante(d, arm, [ALLE_STOERER], "stoerer") for arm in APPLE + EIGENE}
    mindest = MIN_REISE if d.voll else 5
    arten = [t for t in STOERER if t not in d.unsicher and ((d.wahr[t] == 1) & d.beschriftet & d.pruef).sum() >= mindest]
    aus = {"variante": varianten, "arten": arten, "zu_uneinig_beschriftet": [t for t in STOERER if t in d.unsicher],
           "ja_im_pruefteil": {t: int(((d.wahr[t] == 1) & d.beschriftet & d.pruef).sum()) for t in STOERER}}
    if not arten:
        return aus | {"urteil": ("Unklar", ["zu wenige Störer"])}
    for name, quelle in (("sammlung", "stoerer"), ("reise", "reise")):
        nein = d.gut & (d.quelle == quelle)
        ja = {t: (d.wahr[t] == 1) & d.beschriftet & (np.isin(d.quelle, ["stoerer", quelle])) for t in arten}
        r, _ = gefunden(d, ALLE_STOERER, ja, nein, heute, varianten)
        q = {arm: np.stack([r[t][arm] for t in arten], 1) for arm in r[arten[0]]}
        aus[name] = {"gute_fotos": int((nein & d.pruef).sum()), "davon_verliert_die_app_heute": int((nein & heute & d.pruef).sum())} | vergleiche(q, aus.get("sammlung", {}).get("beste_apple_regel"))
    aus["urteil"] = faelle_urteil(aus["sammlung"], aus["reise"])
    return aus


# ---- Aufgaben 3 bis 5 ----

def aufgabe3(d, wahl):
    """Fuchs' Wahl je Paar gegen die Reihenfolge jedes Teilnehmers. Bei rund 60 Paaren nur ein Hinweis, nie ein Urteil."""
    punkte = {"A1": d.aesthetik} | {arm: textwert(d, arm, "schoen") - textwert(d, arm, "misslungen") for arm in d.text}
    paare = [(d.wo[z["links"]], d.wo[z["rechts"]], z["wahl"]) for z in wahl if z["wahl"] in ("links", "rechts") and z["links"] in d.wo and z["rechts"] in d.wo]
    aus = {"paare": len(paare)}
    for n, s in punkte.items() if paare else ():
        r = [float((s[a] > s[b]) == (w == "links")) for a, b, w in paare]
        z = np.random.default_rng(1).choice(r, (regel.ZIEHUNGEN, len(r))).mean(1)
        aus[n] = [round(100 * x, 1) for x in (np.mean(r), *np.percentile(z, [2.5, 97.5]))]
    return aus


def aufgabe4(d, paare):
    """Hier wird nichts gelernt, darum zählen alle Serien. Die Grenze steht in jeder Ziehung dort, wo 95 % der gemeldeten Paare stimmen."""
    p = [(d.wo[z["a"]], d.wo[z["b"]], z["gleich"] == "j", z["gruppe"]) for z in paare if z["gleich"] in ("j", "n") and z["a"] in d.wo and z["b"] in d.wo]
    a, b, ja, gruppe = (np.array(x) for x in zip(*p))
    g = regel.gewichte(gruppe, 9)
    q = {}
    for arm in ["A3", *EIGENE]:
        m = d.merkmal[arm] / np.linalg.norm(d.merkmal[arm], axis=1, keepdims=True)
        q[arm] = regel.anteil_sicher((m[a] * m[b]).sum(1), ja, g)
    aus = {"paare": len(ja), "davon_gleich": int(ja.sum()), "kappa": d.kappa.get("serien"), "gefunden": {n: regel.spanne(x) for n, x in q.items()},
           "mehr_als_A3": {n: regel.spanne(q[n] - q["A3"]) for n in EIGENE}}
    besser = [n for n, v in aus["mehr_als_A3"].items() if v[0] >= regel.GEWINN and v[1] > regel.GEWINN_UNTEN]
    if ja.sum() < MIN_REISE or (d.kappa.get("serien") or 0) < MIN_KAPPA:
        aus["urteil"] = ("Unklar", ["zu wenige oder zu uneinig beschriftete Paare"])
    elif aus["gefunden"]["A3"][0] >= 80:
        aus["urteil"] = ("Apple reicht", ["A3"])
    else:
        aus["urteil"] = ("Eigenes Modell lohnt sich", besser) if besser else ("Unklar", [])
    return aus


def suche_der_app(d, themen, begriffe, z, richtig):
    """Richtige unter den ersten zehn, wie die App heute sucht (Search.swift): Treffer müssen alle Begriffe erfüllen; findet das nichts,
    bleibt der Begriff mit den meisten Treffern. Ab 13 Treffern stehen die sechs sichersten oben, alles andere ist nach Datum
    sortiert; dort zählt der erwartete Anteil."""
    alle, sicher = [], []
    for name in begriffe:
        ohne = name.startswith("ohne ")
        t = themen[name.removeprefix("ohne ")]
        k = d.label([x for c in t["kategorien"] for x in KATEGORIEN[c]])[z]
        treffer = (k >= SUCHE_KATEGORIE) | (d.label(t["labels"])[z] >= SUCHE_LABEL)
        alle.append(~treffer if ohne else treffer)
        sicher.append(np.zeros(len(z), bool) if ohne else k >= ALBUM)
    drin = np.all(alle, 0)
    if not drin.any():
        k = int(np.argmax([x.sum() for x in alle]))
        drin, sicher = alle[k], [sicher[k]]
    punkte, frei, gut, rest = np.sum(sicher, 0), 10, 0.0, drin.copy()
    if drin.sum() > OBEN_AB and len(np.unique(punkte[drin])) > 1:
        oben = OBEN
        for p in sorted(set(punkte[drin]), reverse=True):
            stufe = drin & (punkte == p)
            nimm = min(oben, int(stufe.sum()))
            gut += richtig[stufe].mean() * nimm
            oben -= nimm
        frei -= OBEN
        gut += (richtig[drin].sum() - gut) / (drin.sum() - OBEN) * min(frei, drin.sum() - OBEN)
        return gut
    return richtig[rest].mean() * min(frei, int(rest.sum())) if rest.any() else 0.0


def aufgabe5(d):
    """Nur ein Hinweis, kein Urteil: 30 Anfragen, von denen viele dieselben Themen teilen, trennen zu schwach. Gezogen wird über Leitthemen."""
    f = json.loads((HIER / "anfragen.json").read_text())
    zeilen = np.flatnonzero(d.pruef & (d.quelle == "reise") & d.beschriftet)
    anfragen, leit, je = [], [], {}
    for nr, q in enumerate(f["anfragen"]):
        z = zeilen[np.all([d.wahr[t][zeilen] != -1 for t in q["ja"] + q["nein"]], 0)]
        richtig = np.all([d.wahr[t][z] == 1 for t in q["ja"]] + [d.wahr[t][z] == 0 for t in q["nein"]], 0)
        if richtig.sum() < 5:
            continue  # vorher festgelegt: unter fünf richtigen Fotos sagt „unter den ersten zehn“ nichts
        n = min(10, int(richtig.sum()))
        erste = lambda w: float(richtig[np.argsort(-w, kind="stable")[:10]].sum() / n)
        zeile = {}
        for s, sprache in enumerate(("de", "en")):
            begriffe = q["app"][sprache]
            zeile[f"A1 {sprache}"] = suche_der_app(d, f["app_themen"], begriffe, z, richtig) / n
            rang = np.zeros(len(z))
            for name in begriffe:
                t = f["app_themen"][name.removeprefix("ohne ")]
                w = d.label(t["labels"] + [x for c in t["kategorien"] for x in KATEGORIEN[c]])[z]
                rang += np.log(1 - w + 1e-3 if name.startswith("ohne ") else w + 1e-3)
            zeile[f"A1s {sprache}"] = erste(rang)
            for arm in ("B", "C"):
                zeile[f"{arm} {sprache}"] = erste(d.merkmal[arm][z] @ d.text[arm][d.textplatz[f"suche{nr:02}"][s]])
        rang = np.zeros(len(z))
        for t, vorzeichen in [(t, 1) for t in q["ja"]] + [(t, -1) for t in q["nein"]]:
            if d.kopf["A2", t] is not None:
                rang -= np.logaddexp(0, -vorzeichen * d.kopf["A2", t][z])
        zeile["A2"] = erste(rang)
        anfragen.append({"de": q["de"], "richtige_fotos": int(richtig.sum())} | {k: round(v, 2) for k, v in zeile.items()})
        leit.append(q["ja"][0])
        for k, v in zeile.items():
            je.setdefault(k, []).append(100 * v)
    if not anfragen:
        return {"anfragen": []}
    g = regel.gewichte(np.array(leit), 5).astype(float)
    mittel = lambda k: g @ np.array(je[k]) / g.sum(1)
    return {"unter_den_ersten_zehn": {k: regel.spanne(mittel(k)) for k in je},
            "gegen_A1": {k: regel.spanne(mittel(k) - mittel("A1 " + k[-2:] if k[-2:] in ("de", "en") else "A1 de")) for k in je if not k.startswith("A1 ")},
            "urteil": ("Hinweis, kein Urteil", []), "anfragen": anfragen}


def main():
    ordner, ziel, voll = Path(sys.argv[1]), Path(sys.argv[2]), "--pruefteil" in sys.argv
    d = Daten(ordner, voll)
    d.kopf = alle_koepfe(d)
    ziehungen(d)
    aus = {"pruefteil": voll, "fassungen": {"numpy": np.__version__, "sklearn": sklearn.__version__},
           "bilder": {q: [int((~d.pruef & (d.quelle == q)).sum()), int((d.pruef & (d.quelle == q)).sum())] for q in np.unique(d.quelle)},
           "fehlende_bilder": d.fehlt, "kappa": d.kappa, "1a": aufgabe1(d, "1a"), "1b": aufgabe1(d, "1b"), "2": aufgabe2(d)}
    if (ordner / "wahl.tsv").exists():
        aus["3"] = aufgabe3(d, tsv(ordner / "wahl.tsv"))
    aus["4"], aus["5"] = aufgabe4(d, tsv(ordner / "paare.tsv")), aufgabe5(d)
    ziel.write_text(json.dumps(aus, ensure_ascii=False, indent=1))
    was = [*THEMEN, ALLE_STOERER]
    spalten = {arm: np.stack([werte(d, arm, t) for t in was], 1) for arm in APPLE + EIGENE} | {f"{arm}_text": np.stack([werte(d, arm, t, "text") for t in was], 1) for arm in d.text}
    np.savez_compressed(ziel.with_suffix(".npz"), id=d.id[d.pruef], quelle=d.quelle[d.pruef], gruppe=d.gruppe[d.pruef], themen=was, utility=d.utility[d.pruef],
                        dokument=d.label(DOKUMENT_LABELS)[d.pruef], wahr=np.stack([d.wahr[t] for t in d.wahr], 1)[d.pruef],
                        wahr_themen=list(d.wahr), **{k: v[d.pruef].astype(np.float32) for k, v in spalten.items()})
    for k in ("1a", "1b", "2", "4", "5"):
        print(k, *aus[k].get("urteil", ["–"]))


if __name__ == "__main__":
    main()
