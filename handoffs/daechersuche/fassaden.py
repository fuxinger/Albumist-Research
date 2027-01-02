"""JPEG-Proben aus B2. python fassaden.py FUNDE.json Ordner
Im lokalen Ordner liegen die JPEGs als BILD-ID.jpg (z.B. FRONT-01.jpg)
und die zugehörigen Commons-Dateiseiten als BILD-ID.html. Benötigt Pillow.
"""
import json
from html import unescape
from pathlib import Path
import re
import sys
from PIL import Image


def pruefen(f, ordner):
    path = ordner / f["id"]
    pic, page = path.with_suffix(".jpg"), path.with_suffix(".html")
    if max(p.stat().st_size for p in (pic, page)) > 20_000_000:
        raise ValueError("Größenlimit")
    text = " ".join(unescape(re.sub("<[^>]+>", "", page.read_text(encoding="utf-8"))).split())
    if f["lizenz_original"] not in text:
        raise ValueError(f"{path} Lizenztext prüfen, englische Seite verwenden")
    with Image.open(pic) as img:
        size = f"{img.width} × {img.height} px"
        if size != f["aufloesung"] or img.format != "JPEG" or f"{pic.stat().st_size} Byte" != f["groesse"]:
            raise ValueError(f"{path} Bilddaten geändert")
        img.load()
    print(path, size, "Dateiumfang und Lizenztext bestätigt")


if __name__ == "__main__":
    for fund in json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["funde"]:
        if fund["teil"] == "B2" and fund["format"] == "JPEG":
            pruefen(fund, Path(sys.argv[2]))
