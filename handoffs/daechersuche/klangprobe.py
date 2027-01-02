#!/usr/bin/env python3
"""Kleine lokale Hörprobe technisch prüfen. Aufruf: python3 klangprobe.py DATEI [...]
Erfordert ffmpeg und ffprobe. Meldet Dateigröße, Format, Dauer und Pegel.
Ein Hörtest auf Stimmen oder Musik bleibt notwendig. Keine Dateien werden geschrieben.
"""
import json
from pathlib import Path
import re
import subprocess
import sys


def pruefen(pfad):
    datei = Path(pfad).resolve(strict=True)
    if not datei.is_file() or datei.stat().st_size > 20_000_000:
        raise ValueError("Keine zulässige lokale Probe")
    optionen = ["-protocol_whitelist", "file", "-format_whitelist", "ogg,wav,mp3,flac"]
    daten = subprocess.run(
        ["ffprobe", "-v", "error", *optionen, "-select_streams", "a:0", "-show_entries",
         "format=duration,size:stream=codec_name,sample_rate,channels", "-of", "json", str(datei)],
        check=True, capture_output=True, timeout=30, text=True)
    werte = json.loads(daten.stdout)
    messung = subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-xerror", *optionen, "-i", str(datei),
         "-map", "0:a:0", "-af", "volumedetect", "-f", "null", "-"],
        check=True, capture_output=True, timeout=60, text=True)
    pegel = dict(re.findall(r"(max_volume|mean_volume): ([-.0-9]+) dB", messung.stderr))
    if len(pegel) != 2:
        raise ValueError("Pegel nicht auswertbar")
    return {"datei": datei.name, **werte["format"], **werte["streams"][0], "dBFS": pegel}


if __name__ == "__main__":
    for pfad in sys.argv[1:]:
        print(json.dumps(pruefen(pfad), ensure_ascii=False))
