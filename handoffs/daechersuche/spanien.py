#!/usr/bin/env python3
"""python3 spanien.py <GetMap.jpg> <GetFeatureInfo.json>
Prüft lokal die in FUNDE.json verknüpften spanischen WMS-Proben.
GetFeatureInfo ist eine Punktabfrage für die Mitte des Ausgabebildes.
Benötigt Pillow. Das Ergebnis ist keine Neigungs- oder Höhenmessung.
"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageStat

def messen(jpg, info):
    if max(jpg.stat().st_size, info.stat().st_size) > 20_000_000:
        raise ValueError("Probe zu groß")
    record = json.loads(info.read_text(encoding="utf-8"))["features"][0]["properties"]
    with Image.open(jpg) as img:
        if img.size != (512, 530) or img.mode != "RGB":
            raise ValueError("Erwartet wird die RGB-Probe 512 × 530")
        med = ImageStat.Stat(img.crop((248, 257, 265, 274))).median
    return record["Fecha"], record["Resolucion"], med, jpg.stat().st_size

if __name__ == "__main__":
    print(messen(Path(sys.argv[1]), Path(sys.argv[2])))
