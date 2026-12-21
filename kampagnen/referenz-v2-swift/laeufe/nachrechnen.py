#!/usr/bin/env python3
"""Rechnet die gespeicherten Vergleiche der drei Läufe vom 16.12.2026 aus belege.tar.xz neu (Teile 7, 8 und 9).

Je Lauf: entpacken, jeden Bericht mit dem gepinnten Vergleichsprogramm aus 2026-12-16-vergleich/ neu schreiben und Byte für
Byte mit dem gespeicherten vergleichen. Ohne Swift und ohne Netz, rund eine halbe Minute auf 4 Kernen. Kein Tor.

Aufruf: python3 nachrechnen.py [inhalte] [lebenszyklus] [spaetfotos]      Ende 0 nur, wenn alles gleich ist.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha1
from pathlib import Path
import json
import os
import subprocess
import sys
import tarfile
import tempfile

HIER = Path(__file__).resolve().parent
VERGLEICH = HIER / '2026-12-16-vergleich'
# Lauf: Programm, Eingaben in der Reihenfolge des Aufrufs, Zahl der Berichte
LAEUFE = {
    'inhalte': ('outcome_compare.py', ('plan', 'left', 'right', 'context'), 2466),
    'lebenszyklus': ('lifecycle_compare.py', ('plan', 'trace', 'context'), 154),
    'spaetfotos': ('late_photos_compare.py', ('plan', 'trace', 'context'), 84),
}
BLOBS = {
    'lifecycle_compare.py': 'be1b72d8cf619af7f9e6e3c47c6156f0e86d7d39',
    'late_photos_compare.py': '80e1ba0ac819f301f3e7746bd22613fe11bbcac0',
    'outcome_compare.py': '7e8b404562a03517a59ab8df67ea4a808378e8ab',
}


def blob(pfad: Path) -> str:
    inhalt = pfad.read_bytes()
    return sha1(b'blob %d\0' % len(inhalt) + inhalt).hexdigest()


def bericht_gleich(ordner: Path, neu: Path, programm: str, eingaben: tuple, commit: str, name: str) -> tuple:
    alt = (ordner / 'report' / name).read_bytes()
    ziel = neu / name
    plan = json.loads((ordner / 'context' / name).read_text())['plan_sha256']
    lauf = subprocess.run([sys.executable, str(VERGLEICH / programm), *(str(ordner / e / name) for e in eingaben), str(ziel),
                           '--plan-sha256', plan, '--comparison-commit', commit], capture_output=True, text=True)
    gleich = ziel.exists() and ziel.read_bytes() == alt
    return name, gleich, json.loads(alt)['status'], '' if gleich else lauf.stderr[-200:]


def nachrechnen(lauf: str) -> bool:
    programm, eingaben, soll = LAEUFE[lauf]
    quelle = HIER / f'2026-12-16-{lauf}'
    commit = json.loads((quelle / 'lauf.json').read_text())['comparison_commit']
    with tempfile.TemporaryDirectory() as tmp:
        ordner, neu = Path(tmp) / 'belege', Path(tmp) / 'neu'
        neu.mkdir()
        with tarfile.open(quelle / 'belege.tar.xz') as archiv:
            archiv.extractall(ordner, filter='data')
        namen = sorted(p.name for p in (ordner / 'report').iterdir())
        with ThreadPoolExecutor(os.cpu_count()) as pool:
            zeilen = list(pool.map(lambda n: bericht_gleich(ordner, neu, programm, eingaben, commit, n), namen))
    anders = [z for z in zeilen if not z[1]]
    print(f'{lauf}: {len(zeilen)} Berichte (erwartet {soll}), {len(zeilen) - len(anders)} bytegleich, '
          f'Ergebnis {dict(Counter(z[2] for z in zeilen))}')
    for name, _, _, grund in anders[:5]:
        print(f'  ANDERS {name} {grund}')
    return len(zeilen) == soll and not anders


if __name__ == '__main__':
    for datei, erwartet in BLOBS.items():
        if blob(VERGLEICH / datei) != erwartet:
            sys.exit(f'{datei}: nicht der gepinnte Stand {erwartet[:8]}')
    wahl = sys.argv[1:] or list(LAEUFE)
    if unbekannt := [w for w in wahl if w not in LAEUFE]:
        sys.exit(f'unbekannter Lauf: {", ".join(unbekannt)}')
    ergebnisse = [nachrechnen(w) for w in wahl]
    sys.exit(0 if all(ergebnisse) else 1)
