#!/usr/bin/env python3
"""A139 klein: Kennzahlen und Entscheidungsregel (PLAN.md, „So wird gemessen“ und „Wann was gilt“). Reine Rechnung ohne Netz und Bilder.

Grundsatz: Jeder Teilnehmer bekommt gleich viele falsche Fotos. Seine Grenze wird im Prüfteil gesetzt, und zwar in jeder Ziehung des
Bootstraps neu; so steckt auch das Glück beim Setzen der Grenze im Intervall. „Punkte“ sind Prozentpunkte gefundener richtiger
Fotos, jedes Thema gleich schwer.
"""
import numpy as np

ZIEHUNGEN = 10_000
EIGENE = 3  # so viele eigene Modelle werden verglichen: 98,3-%-Intervalle statt 95 %
GEWINN, GEWINN_UNTEN, VERLUST = 10.0, 5.0, 5.0  # gegen Apple wie heute
ABSTAND = 5.0  # so viel besser als die beste Apple-Regel muss ein eigenes Modell mindestens sein, darunter lohnen sich seine Megabytes nicht
SICHER = .95  # Aufgabe 4: so viele der gemeldeten Paare müssen stimmen
MIN_THEMEN = 3
NIVEAU = [100 * .05 / EIGENE / 2, 100 - 100 * .05 / EIGENE / 2]


def gewichte(gruppe, start, ziehungen=ZIEHUNGEN):
    """Ziehungen × Zeilen: wie oft jede Zeile vorkommt, wenn ganze Gruppen gezogen werden. Zeile 0 ist die Stichprobe selbst."""
    _, nr = np.unique(gruppe, return_inverse=True)
    n, z = nr.max() + 1, np.random.default_rng(start)
    aus = np.ones((ziehungen + 1, n), np.uint8)
    for k in range(1, ziehungen + 1, 500):
        m = min(500, ziehungen + 1 - k)
        # viele kleine Gruppen: Poisson-Ziehung, bei tausenden Gruppen gleichwertig und viel schneller
        aus[k:k + m] = z.multinomial(n, np.full(n, 1 / n), m) if n <= 1000 else z.poisson(1, (m, n))
    return aus[:, nr]


def grenzen(werte, erlaubt, g):
    """Je Ziehung die Grenze (Treffer: Wert > Grenze), bei der höchstens `erlaubt` der Nein-Fotos durchkommen."""
    for tiefe in (min(len(werte), 1000), len(werte)):  # meist reichen die höchsten 1.000
        o = np.argsort(-werte, kind="stable")[:tiefe]
        k = (np.cumsum(g[:, o], 1, dtype=np.int32) <= erlaubt[:, None]).sum(1)
        if k.max() < tiefe or tiefe == len(werte):
            return np.append(werte[o], -np.inf)[k]


def anteil(werte, grenze, g):
    """Je Ziehung: Prozent der Ja-Fotos über der Grenze. Ziehungen ohne Ja-Foto werden nan."""
    with np.errstate(invalid="ignore", divide="ignore"):
        return 100 * ((werte[None] > grenze[:, None]) * g).sum(1) / g.sum(1, dtype=np.int64)


def anteil_sicher(werte, gleich, g):
    """Aufgabe 4, je Ziehung: Prozent der gleichen Paare, die gefunden sind, wenn mindestens 95 % der gemeldeten Paare stimmen."""
    o = np.argsort(-werte, kind="stable")
    w = g[:, o].astype(np.int32)
    richtig, alle = np.cumsum(w * gleich[o], 1), np.cumsum(w, 1)
    gut = (richtig >= SICHER * alle) & (alle > 0)
    letzte = np.where(gut.any(1), gut.shape[1] - 1 - gut[:, ::-1].argmax(1), 0)
    return np.where(gut.any(1), 100 * richtig[np.arange(len(w)), letzte] / np.maximum(richtig[:, -1], 1), 0)


def spanne(x):
    return [float(x[0]), *map(float, np.nanpercentile(x[1:], NIVEAU))]


def vergleich(neu, alt):
    """neu, alt: Ziehungen × Themen (Prozent gefunden). Gewinn über alle Themen und noch einmal ohne das Thema mit dem größten Gewinn,
    damit nicht ein einziges Thema das Urteil trägt."""
    d = neu - alt
    aus = {"gewinn": spanne(np.nanmean(d, 1)), "je_thema": [spanne(d[:, t]) for t in range(d.shape[1])],
           "gefunden_neu": float(np.nanmean(neu[0])), "gefunden_alt": float(np.nanmean(alt[0]))}
    if d.shape[1] > 1:
        aus["ohne_groesstes"] = spanne(np.nanmean(np.delete(d, int(np.nanargmax(d[0])), 1), 1))
    return aus


def besteht(gegen_a1, zweite=None):
    """Klar besser als „Apple wie heute“? zweite: derselbe Vergleich in der zweiten Quelle (gleiche Richtung, kein Verlust)."""
    klar = all(v[0] >= GEWINN and v[1] > GEWINN_UNTEN for v in (gegen_a1["gewinn"], gegen_a1["ohne_groesstes"]))
    verlust = any(t[2] < -VERLUST for v in (gegen_a1, zweite or {"je_thema": []}) for t in v["je_thema"])
    return klar and not verlust and (zweite is None or zweite["gewinn"][0] > 0)


def schlaegt(gegen_regel, zweite=None):
    """zweite: derselbe Vergleich gegen dieselbe Apple-Regel in der zweiten Quelle (gleiche Richtung)."""
    klar = all(v[0] >= ABSTAND and v[1] > 0 for v in (gegen_regel["gewinn"], gegen_regel["ohne_groesstes"]))
    return klar and (zweite is None or zweite["gewinn"][0] > 0)


def urteil(eigene, apple, gegen_beste, zweite=None, zweite_beste=None):
    """eigene, apple: Name -> Vergleich gegen A1; gegen_beste: eigenes Modell -> Vergleich gegen die beste Apple-Regel;
    zweite: Name -> Vergleich gegen A1 in der zweiten Quelle, falls es eine gibt."""
    z, zb = zweite or {}, zweite_beste or {}
    if len(next(iter(eigene.values()))["je_thema"]) < MIN_THEMEN:
        return "Unklar", ["zu wenige Themen mit genug Fotos"]
    gewinner = [n for n, v in eigene.items() if besteht(v, z.get(n)) and schlaegt(gegen_beste[n], zb.get(n))]
    if gewinner:
        return "Eigenes Modell lohnt sich", gewinner
    regeln = [n for n, v in apple.items() if besteht(v, z.get(n))]
    if regeln:
        return "Apple mit besserer Regel", regeln
    if all(v["gewinn"][2] < GEWINN for v in eigene.values()):  # ein lohnender Gewinn ist bei jedem eigenen Modell ausgeschlossen
        return "Apple reicht", []
    return "Unklar", []
