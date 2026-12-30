"""Vergleicht referenz.py mit den gespeicherten Sollwerten. `--negativ` zählt jede Kopie einzeln und muss mit Fehler enden."""
import json
import re
import sys
from pathlib import Path

from referenz import soll

FELDER = {"id", "fall", "heimatland", "ja", "nein", "fotos", "soll"}
FOTO = {"id", "reise", "ort", "land", "zeit", "breite", "laenge", "px", "art", "herausgenommen"}
ZEIT = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}[+-]\d\d:\d\d")

negativ = "--negativ" in sys.argv[1:]
dateien = sorted(Path(__file__).parent.glob("K*.json"))
falsch = 0
if [d.stem for d in dateien] != [f"K{i:02}" for i in range(1, 31)]:
    sys.exit("Es fehlen Fälle, oder es sind zu viele: erwartet K01 bis K30")
for datei in dateien:
    fall = json.loads(datei.read_text(encoding="utf-8"))
    ids = [f["id"] for f in fall["fotos"]]
    if (set(fall) != FELDER or fall["id"] != datei.stem or len(set(ids)) != len(ids) or set(fall["ja"]) & set(fall["nein"])
            or any(set(f) != FOTO or not ZEIT.fullmatch(f["zeit"]) or f["art"] not in ("bild", "video") for f in fall["fotos"])):
        sys.exit(f"{datei.name}: Format verletzt")
    ist = soll(fall, einzeln=negativ)
    if ist != fall["soll"]:
        falsch += 1
        for teil in ("laender", "staedte", "gefragt"):
            if ist[teil] != fall["soll"][teil]:
                print(f"{fall['id']} {teil}: Soll {fall['soll'][teil]}, Referenz {ist[teil]}")
print(f"{len(dateien)} Fälle, {falsch} Abweichungen" + (" (jede Kopie einzeln gezählt)" if negativ else ""))
sys.exit(1 if falsch else 0)
