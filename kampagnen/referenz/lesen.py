"""Liest und prüft Exporte für die unabhängige Python-Referenz (A137, Format albumist-referenz/1, siehe FORMAT.md).

Aufruf: python3 -I kampagnen/referenz/lesen.py <datei-oder-verzeichnis> ...
Prüft je Datei das Format und dass alle Foto-Kennungen auf Fotos der Eingabe zeigen, und druckt eine Zeile je Seed.
Endet mit 1, wenn eine Datei nicht passt. Prüft keine App-Regeln: das ist die Aufgabe der Referenz.
"""
import json
import sys
from pathlib import Path

SCHEMA = "albumist-referenz/1"
FOTO_FELDER = ("id", "zeit", "ort", "genauigkeitMeter", "art", "bildschirmfoto")
VORSCHLAG_FELDER = ("id", "art", "titel", "ordner", "fotos", "optionaleFotos", "von", "bis", "orte", "ausReisen")
STELLVERTRETER_FELDER = ("bereich", "vorschlag", "ersetzt", "grund", "fotos")
APP_LISTEN = ("vorschlaege", "zurueckgehalten", "abgelehnt", "stellvertreter", "heimatOrte")


def lade(pfad):
    with open(pfad, encoding="utf-8") as f:
        return json.load(f)


def _felder(eintrag, felder, wo):
    if not isinstance(eintrag, dict):
        return [f"{wo}: kein Objekt"]
    return [f"{wo}: Feld {name} fehlt" for name in felder if name not in eintrag]


def _fremde(ids, bekannt, wo):
    fremd = sorted(set(ids) - bekannt)
    return [f"{wo}: {len(fremd)} unbekannte Foto-Kennung(en), z. B. {fremd[0]}"] if fremd else []


def pruefe(d):
    """Liste der Fehler; leer heißt: Format passt."""
    if not isinstance(d, dict) or d.get("schema") != SCHEMA:
        return [f"schema ist nicht {SCHEMA}"]
    fehler = _felder(d, ("seed", "appCommit", "zeitzone", "einstellungen", "eingabe", "generator", "app"), "Datei")
    if fehler:
        return fehler
    fotos = d["eingabe"].get("fotos", [])
    for i, foto in enumerate(fotos):
        fehler += _felder(foto, FOTO_FELDER, f"eingabe.fotos[{i}]")
    if fehler:
        return fehler
    ids = [foto["id"] for foto in fotos]
    bekannt = set(ids)
    if len(bekannt) != len(ids):
        fehler.append("eingabe.fotos: Kennungen doppelt")
    for i, album in enumerate(d["eingabe"].get("alben", [])):
        fehler += _felder(album, ("id", "titel", "fotos"), f"eingabe.alben[{i}]")
        fehler += _fremde(album.get("fotos", []), bekannt, f"eingabe.alben[{i}]")
    gen = d["generator"]
    fehler += _felder(gen, ("heimat", "reisen", "beschreibung"), "generator")
    for i, reise in enumerate(gen.get("reisen", [])):
        fehler += _felder(reise, ("start", "tage", "ziel", "fotos"), f"generator.reisen[{i}]")
        fehler += _fremde(reise.get("fotos", []), bekannt, f"generator.reisen[{i}]")
    app = d["app"]
    fehler += _felder(app, APP_LISTEN, "app")
    for liste in ("vorschlaege", "zurueckgehalten", "abgelehnt"):
        for i, v in enumerate(app.get(liste, [])):
            fehler += _felder(v, VORSCHLAG_FELDER, f"app.{liste}[{i}]")
            fehler += _fremde(v.get("fotos", []) + v.get("optionaleFotos", []), bekannt, f"app.{liste}[{i}]")
    for i, s in enumerate(app.get("stellvertreter", [])):
        fehler += _felder(s, STELLVERTRETER_FELDER, f"app.stellvertreter[{i}]")
        fehler += _fremde(s.get("fotos", []), bekannt, f"app.stellvertreter[{i}]")
    return fehler


def art(vorschlag):
    """Die Art eines Vorschlags als kurzer Text: „trip“, „placeCollection:3“, „chronology:month“ …"""
    a = vorschlag["art"]
    name = next(iter(a))
    werte = list(a[name].values())
    return f"{name}:{werte[0]}" if werte else name


def zusammenfassung(d):
    app = d["app"]
    arten = {}
    for v in app["vorschlaege"]:
        arten[art(v)] = arten.get(art(v), 0) + 1
    teile = ", ".join(f"{k} {n}" for k, n in sorted(arten.items())) or "keine"
    return (f"seed {d['seed']}: {len(d['eingabe']['fotos'])} Fotos, {len(d['generator']['reisen'])} Reisen laut Generator, "
            f"Vorschläge: {teile}; Stellvertreter {len(app['stellvertreter'])}")


def dateien(pfade):
    for p in map(Path, pfade):
        yield from (sorted(p.glob("seed-*.json")) if p.is_dir() else [p])


def main(argv):
    if not argv:
        print(__doc__.strip())
        return 2
    schlecht = 0
    for pfad in dateien(argv):
        try:
            d = lade(pfad)
        except (OSError, ValueError) as e:
            print(f"{pfad}: nicht lesbar ({e})")
            schlecht += 1
            continue
        fehler = pruefe(d)
        if fehler:
            schlecht += 1
            print(f"{pfad}: {len(fehler)} Fehler: " + "; ".join(fehler[:5]))
        else:
            print(zusammenfassung(d))
    return 1 if schlecht else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
