#!/usr/bin/env python3
"""A139 klein: Bilder einer Liste von der Originalquelle laden und für alle Teilnehmer gleich vorbereiten.

Eingabe: TSV mit den Spalten id, adresse und optional sha256 (Originaldatei) und pixel (SHA-256 der fertigen Bildpunkte).
Ausgabe: <Ordner>/<id>.png (RGB, lange Seite höchstens 500, nie vergrößert: so groß
sind die YFCC-Bilder, die Vorschau der App hat 512; gleiche Größe überall, damit niemand die Herkunft erkennt) und <Ordner>/liste.tsv
mit beiden Prüfsummen. Stimmt eine angegebene Prüfsumme nicht, fehlt das Bild und steht unter „fehler“.
Dieselbe Pillow-Fassung auf Mac, Kaggle und Linux: Die Prüfsumme der Bildpunkte belegt, dass alle dieselbe Datei sehen.

Aufruf: python3 bilder_holen.py <liste.tsv> <Ordner> [Verbindungen]
"""
import csv, hashlib, http.client, io, json, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import PIL
from PIL import Image

PILLOW, KANTE = "12.3.0", 500


def lade(adresse):
    for versuch in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(adresse, headers={"User-Agent": "a139-klein"}), timeout=60) as a:
                return a.read()
        except urllib.error.HTTPError as f:
            if f.code in (403, 404, 410):
                raise
        except (OSError, http.client.HTTPException):  # auch mitten im Laden abgebrochen
            pass
        time.sleep(2 ** versuch)
    raise OSError("nicht ladbar")


def vorbereiten(roh):
    with Image.open(io.BytesIO(roh)) as bild:
        bild = bild.convert("RGB")
    if max(bild.size) > KANTE:
        bild.thumbnail((KANTE, KANTE), Image.Resampling.LANCZOS, reducing_gap=None)
    return bild


def pixelsumme(bild):
    return hashlib.sha256(f"{bild.width}x{bild.height}|".encode() + bild.tobytes()).hexdigest()


def eins(zeile, ordner):
    try:
        roh = lade(zeile["adresse"])
        summe = hashlib.sha256(roh).hexdigest()
        if zeile.get("sha256") and zeile["sha256"] != summe:
            return zeile["id"], None, "Prüfsumme der Quelle passt nicht"
        bild = vorbereiten(roh)
        pixel = pixelsumme(bild)
        if zeile.get("pixel") and zeile["pixel"] != pixel:
            return zeile["id"], None, "Prüfsumme der Bildpunkte passt nicht"
        bild.save(ordner / f"{zeile['id']}.png", compress_level=1)
        return zeile["id"], (summe, pixel, bild.width, bild.height), None
    except Exception as f:  # ein fehlendes Bild hält die anderen nicht auf, wird aber gezählt
        return zeile["id"], None, f"{type(f).__name__}: {f}"


def main():
    if PIL.__version__ != PILLOW:
        raise SystemExit(f"Pillow {PILLOW} nötig, gefunden {PIL.__version__}")
    liste, ordner = Path(sys.argv[1]), Path(sys.argv[2])
    ordner.mkdir(parents=True, exist_ok=True)
    with open(liste, newline="") as f:
        zeilen = list(csv.DictReader(f, delimiter="\t"))
    start = time.time()
    with ThreadPoolExecutor(int(sys.argv[3]) if len(sys.argv) > 3 else 16) as pool:
        ergebnisse = list(pool.map(lambda z: eins(z, ordner), zeilen))
    fehler = {i: f for i, _, f in ergebnisse if f}
    with open(ordner / "liste.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "sha256", "pixel", "breite", "hoehe"])
        for i, wert, _ in ergebnisse:
            if wert:
                w.writerow([i, *wert])
    print("A139_BILDER", json.dumps({"soll": len(zeilen), "da": len(zeilen) - len(fehler), "sekunden": round(time.time() - start),
                                     "fehler": dict(list(fehler.items())[:20])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
