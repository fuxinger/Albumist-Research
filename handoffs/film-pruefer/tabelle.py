"""Zählt die Messdatei unabhängig von gegenprobe.auswerten nach."""

from pathlib import Path
import json
from collections import Counter

ROOT = Path(__file__).parent


def lesen(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def verteilung():
    protokoll = lesen("messung.json")
    ergebnis = lesen("ergebnis.json")
    profil = lesen("kalibrierung.json")["grenzen"]
    sekunden = sum(o["sekunden"] for o in protokoll["unveraendert"])
    saetze = protokoll["faelle"]
    assert (
        len(saetze)
        == len({(a["klasse"], a["stufe"], a["versuch"]) for a in saetze})
        == 240
    )
    assert {a["id"] for a in saetze} == {str(i) for i in range(201, 208)}
    aktiv = ergebnis["aktiv"]
    stufen = ("roh", "1", "3", "10", "gesamt", "Meldungen")
    werte = {}
    for name in stufen:
        grenze = profil.get(
            name, profil["gesamt"] if name == "Meldungen" else [1.0] * 8
        )
        zahlen = Counter()
        for a in saetze:
            k = a["klasse"]
            if name == "Meldungen" and k not in aktiv:
                continue

            def vorhanden(signal):
                return any(m == signal and v >= grenze[k - 1] for m, v, t in a["alt"])

            for m, v, t in a["neu"]:
                assert -1e-8 <= t <= 0.5
                if v >= grenze[k - 1] and not vorhanden(m):
                    zahlen[k, a["stufe"]] += 1
                    break
        for film in protokoll["unveraendert"]:
            for k, m, v, t in film["hinweise"]:
                if v >= grenze[k - 1] and (name != "Meldungen" or k in aktiv):
                    zahlen[k, 3] += 1
        for i in range(1, 9):
            zeile = [zahlen[i, j] for j in range(4)]
            if name in profil:
                q = ergebnis["profile"][name][i - 1]
                assert zeile == q["treffer"] + [q["alarme"]]
            werte[i, name] = zeile
        werte[9, name] = [sum(werte[i, name][j] for i in range(1, 9)) for j in range(4)]
    return sekunden, werte, aktiv


def tabelle():
    dauer, werte, aktiv = verteilung()
    print("# Zweite Blindprobe · Treffer und Fehlalarme\n")
    print(
        f"{dauer:.2f} Sekunden unveränderte Filme. In jeder Zelle stehen die Treffer für schwach / deutlich / grob und hinter dem Trennpunkt die tatsächlich gemessenen Fehlalarme pro Minute. Pro Stärke und Zeile gab es zehn Eingriffe, in der Summe je 80.\n"
    )
    print(
        "| Fehlerklasse | Roh | Ziel 1 | Ziel 3 | Ziel 10 | Gemeinsames Budget | Meldungen |"
    )
    print("|---|---:|---:|---:|---:|---:|---:|")
    namen = [
        "Bildlauf",
        "Sprung",
        "Auftauchen",
        "Flimmern",
        "Loch oder Wand",
        "Unschärfe oder Muster",
        "Licht oder Farbe",
        "Horizont",
        "Summe",
    ]
    for i, art in enumerate(namen, 1):
        row = []
        for p in ("roh", "1", "3", "10", "gesamt", "Meldungen"):
            a, b, c, d = werte[i, p]
            row.append(
                f"{a}/{b}/{c} · {d*60/dauer:.2f}".replace(".", ",")
                if p != "Meldungen" or i in aktiv or i == 9
                else "unsicher"
            )
        print("| " + " | ".join([art] + row) + " |")
    print(
        "\nDie Ziele 1, 3 und 10 gelten je Klasse auf dem Lernmaterial. Das gemeinsame Budget verteilt eine Meldung pro Minute gleich auf acht Klassen. Ganze Kandidatengruppen werden anhand ihres Spitzenwerts ausgewählt. Die Grenzwerte bleiben auf der Blindprobe gleich. Werte auf dem Prüfmaterial können daher von den Zielen abweichen. Bei Gleichstand wird die Grenzgruppe ausgeschlossen. „Roh“ zählt alle Kandidaten ab der Grundschwelle. Die letzte Spalte zählt nur die Klassen, die beim gemeinsamen Budget mindestens 19 von 20 stärkeren Eingriffen finden und die Fehlalarmgrenze halten. Die Klassenauswahl beruht auf dieser Stichprobe und wurde noch nicht an einer dritten geprüft."
    )
    print("\n## Je Film vor der Rückstufung\n")
    print(
        "| Quelle | Sekunden | Kandidaten | erkannte harte Schnitte | erkannte Blenden |"
    )
    print("|---|---:|---:|---:|---:|")
    for f in lesen("messung.json")["unveraendert"]:
        w = f["wechsel"]
        print(
            f"| {f['id']} | {f['sekunden']:.2f} | {len(f['hinweise'])} | {w.get('Schnitt',0)} | {w.get('Blende',0)} |"
        )
    print(
        "\nSchnitt- und Blendenzahlen sind Vermutungen des Prüfers. Sie sind nicht von Hand bestätigt. Alle übrigen Hinweise auf unveränderten Bildern zählen konservativ als Fehlalarme. Es gab keine manuell markierten Titelfenster in der Blindprobe."
    )


if __name__ == "__main__":
    tabelle()
