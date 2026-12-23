"""A183: die neue Album-Regel, so wie die App sie rechnen würde. Braucht nur die Labels, die Albumist je Foto schon speichert.

Je Album: Punkte = achse + Summe(gewicht[Label] * m(Label)) + hoechstes_gewicht * m(höchstes der heutigen Labels des Albums),
m(p) = ln((p + 0,01) / 0,01) / ln(101) für gespeicherte Labels, sonst 0. Ein Foto gehört ins Album, wenn die Punkte über der Schwelle liegen.
regel.json ist die einzige Quelle; lernen.py schreibt sie, pruefen.py und später die App lesen sie.
"""
import math

import numpy as np


def mass(p):
    return np.log((p + .01) / .01) / math.log(101)


def punkte(regel, d):
    """Punkte aller Fotos der Tabelle d (daten.Tabelle) für ein Album oder die Störer-Regel."""
    p = np.full(len(d), regel["achse"], float)
    for name, g in regel["gewichte"].items():
        p += g * mass(d.gespeichert[:, d.namen.index(name)].astype(float))
    if "hoechstes_gewicht" in regel:
        p += regel["hoechstes_gewicht"] * mass(d.label(regel["hoechstes_von"]).astype(float))
    if "utility" in regel:
        p += regel["utility"] * d.utility + regel["aesthetik"] * d.aesthetik.astype(float)
    return p


def punkte_einzeln(regel, labels, utility=False, aesthetik=0.):
    """Dasselbe für ein Foto mit {Label: gespeicherte Sicherheit}, Schritt für Schritt wie in der App; Gegenprobe in test_albumregel.py."""
    m = lambda name: math.log((labels[name] + .01) / .01) / math.log(101) if labels.get(name, 0) > 0 else 0.
    p = regel["achse"] + sum(g * m(name) for name, g in regel["gewichte"].items())
    if "hoechstes_gewicht" in regel:
        p += regel["hoechstes_gewicht"] * max((m(n) for n in regel["hoechstes_von"]), default=0.)
    if "utility" in regel:
        p += regel["utility"] * utility + regel["aesthetik"] * aesthetik
    return p
