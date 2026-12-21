#!/usr/bin/env python3
"""A139 klein: Kennzahlen und Entscheidungsregel der Aufgaben 1a, 1b und 2 (PLAN.md, „So wird gemessen“ und „Wann was gilt“).

Reine Rechnung ohne Netz und ohne Bilder. Eingabe je Quelle: wahr (Bilder × Themen: 1 ja, 0 nein, -1 unklar), gruppe (Konto oder
Bild, die Einheit des Bootstraps) und je Teilnehmer treffer (Bilder × Themen, ja/nein). „Punkte“ sind Prozentpunkte
gefundener richtiger Fotos, gemittelt über die Themen, jedes Thema gleich schwer.
"""
import numpy as np

ZIEHUNGEN = 10_000
EIGENE = 3  # so viele eigene Modelle werden verglichen: 98,3-%-Intervalle statt 95 %
GEWINN, GEWINN_UNTEN, VERLUST, FALSCH_JE_1000 = 10.0, 5.0, 5.0, 1.0


def schwelle(werte, wahr, falsche_erlaubt):
    """Kleinste Schwelle, bei der auf der Entwicklung höchstens `falsche_erlaubt` falsche Fotos entstehen (Treffer: Wert > Schwelle)."""
    nein = np.sort(werte[wahr == 0])[::-1]
    return -np.inf if falsche_erlaubt >= len(nein) else nein[falsche_erlaubt]


def _summen(wahr, treffer, gruppe):
    """Je Gruppe und Thema: Zahl der Ja-Fotos, gefundene, Nein-Fotos, falsche."""
    _, g = np.unique(gruppe, return_inverse=True)
    spalten = [wahr == 1, (wahr == 1) & treffer, wahr == 0, (wahr == 0) & treffer]
    aus = np.zeros((g.max() + 1, wahr.shape[1], 4))
    for k, s in enumerate(spalten):
        np.add.at(aus[:, :, k], g, s.astype(float))
    return aus


def vergleich(wahr, gruppe, neu, alt, start=1, ziehungen=ZIEHUNGEN, niveau=1 - .05 / EIGENE):
    """Gewinn von `neu` gegen `alt` in Punkten und zusätzliche falsche Fotos je 1.000, mit gepaartem Bootstrap über Gruppen."""
    a, b = _summen(wahr, neu, gruppe), _summen(wahr, alt, gruppe)
    zufall = np.random.default_rng(start)
    n = len(a)
    flach = np.concatenate([a.reshape(n, -1), b.reshape(n, -1)], 1)
    # Gruppen mit gleichen Zahlen zusammenfassen: dieselbe Ziehung mit Zurücklegen, nur schneller
    muster, anzahl = np.unique(flach, axis=0, return_counts=True)
    proben = [flach.sum(0)[None]]  # Zeile 0: die echten Zahlen, danach die Ziehungen
    for k in range(0, ziehungen, 500):
        m = min(500, ziehungen - k)
        proben.append(zufall.multinomial(n, anzahl / n, size=m).astype(float) @ muster)
    s = np.concatenate(proben).reshape(-1, 2, wahr.shape[1], 4)
    with np.errstate(invalid="ignore", divide="ignore"):
        gefunden = 100 * s[..., 1] / s[..., 0]
        falsch = 1000 * s[..., 3] / s[..., 2]
    je_thema = gefunden[:, 0] - gefunden[:, 1]
    gewinn, falsche = np.nanmean(je_thema, 1), np.nanmean(falsch[:, 0] - falsch[:, 1], 1)
    q = [100 * (1 - niveau) / 2, 100 * (1 + niveau) / 2]
    spanne = lambda x: [float(x[0]), *map(float, np.nanpercentile(x[1:], q))]
    return {"gewinn": spanne(gewinn), "falsche_je_1000": spanne(falsche), "je_thema": [spanne(je_thema[:, t]) for t in range(wahr.shape[1])],
            "gefunden_neu": float(np.nanmean(gefunden[0, 0])), "gefunden_alt": float(np.nanmean(gefunden[0, 1]))}


def besteht(gegen_apple, richtung=None):
    """Erfüllt ein Teilnehmer gegen „Apple wie heute“ die Bedingungen für einen klaren Vorteil?"""
    g, u, _ = gegen_apple["gewinn"]
    return (g >= GEWINN and u > GEWINN_UNTEN and gegen_apple["falsche_je_1000"][2] <= FALSCH_JE_1000
            and not any(t[2] < -VERLUST for t in gegen_apple["je_thema"]) and (richtung is None or richtung > 0))


def urteil(eigene, apple_regeln, gegen_beste_regel, richtungen=None):
    """eigene, apple_regeln: Name -> Vergleich gegen A1; gegen_beste_regel: Name des eigenen Modells -> Vergleich gegen den
    besten Apple-Kopf; richtungen: Name -> Gewinn in der zweiten Quelle (muss über 0 liegen)."""
    r = richtungen or {}
    gewinner = [n for n, v in eigene.items() if besteht(v, r.get(n)) and gegen_beste_regel[n]["gewinn"][1] > 0]
    if gewinner:
        return "Eigenes Modell lohnt sich", gewinner
    regeln = [n for n, v in apple_regeln.items() if besteht(v, r.get(n))]
    if regeln:
        return "Apple mit besserer Regel", regeln
    if all(v["gewinn"][2] < GEWINN_UNTEN for v in eigene.values()):
        return "Apple reicht", []
    return "Unklar", []
