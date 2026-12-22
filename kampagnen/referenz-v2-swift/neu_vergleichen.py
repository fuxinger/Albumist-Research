#!/usr/bin/env python3
"""A177: einen fertigen Lauf von `inhalte.py` ohne Swift neu vergleichen, wenn sich nur `outcome_compare.py` geändert hat.

Beobachtungen, Pins und Belege kommen unverändert aus dem fertigen Lauf; geprüft wird, dass beide Seiten noch genau die sind,
die sein Kontext gebunden hat. Neu entstehen nur Kontext, Berichte und `lauf.json`. Ein Lauf, dessen Swift-Teil nicht ganz
durchlief, wird nicht angenommen. Rund eine Minute für 2.466 Wege. Kein Tor.

Aufruf: python3 neu_vergleichen.py --lauf <fertig> --out <neu> --vergleich ../referenz-v2 --comparison-commit <SHA>
"""
import argparse
import json
import os
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import inhalte
import lebenszyklus as lz

FERTIG = ('fixture', 'ways', 'plan', 'pins', 'left', 'right', 'evidence')


def seiten_wie_gebunden(export: Path, name: str) -> bool:
    kontext = json.loads((export / 'context' / (name + '.json')).read_bytes())
    return all(lz.sha256((export / k / (name + '.json')).read_bytes()) == kontext[k + '_sha256'] for k in ('left', 'right'))


def neu_vergleichen(alt: Path, out: Path, vergleich: Path, commit: str) -> dict:
    lauf = json.loads((alt / 'lauf.json').read_bytes())
    if lauf['swift_ok'] is not True or lauf['app'] != lauf['app_nachher']:
        raise lz.Abbruch('LAUF_UNVOLLSTAENDIG')
    export = out / 'export'
    export.mkdir(parents=True)  # neu, nie überschreiben
    for ordner in FERTIG:
        (export / ordner).symlink_to((alt / 'export' / ordner).resolve(), target_is_directory=True)
    for ordner in ('context', 'report'):
        (export / ordner).mkdir()

    def einer(paar):
        name, eintrag = paar
        if 'pins' not in eintrag:
            return name, eintrag
        if not seiten_wie_gebunden(alt / 'export', name):
            return name, dict(eintrag, status='FEHLER', grund=['Beobachtung nicht mehr die gebundene'])
        kern = {k: eintrag[k] for k in ('mediathek', 'grund', 'pins')}
        return name, inhalte.vergleichen(export, name, kern, lauf['app'], True, lauf['welt_belegt'], lauf['pause_stunde'],
                                         vergleich, commit)

    with ThreadPoolExecutor(os.cpu_count()) as pool:
        wege = dict(pool.map(einer, lauf['wege'].items()))
    return dict(lauf, wege=wege, zaehlung=dict(Counter(e['status'] for e in wege.values())), comparison_commit=commit,
                vergleich_blobs=inhalte.VERGLEICH_BLOBS, neu_verglichen=lauf['comparison_commit'])


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--lauf', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--vergleich', type=Path, required=True)
    p.add_argument('--comparison-commit', required=True)
    a = p.parse_args(argv)
    vergleich = a.vergleich.resolve()
    if not lz.SHA_RE.match(a.comparison_commit):
        raise lz.Abbruch('COMMIT_FORM')
    for datei, blob in inhalte.VERGLEICH_BLOBS.items():
        if lz.git(vergleich, 'hash-object', datei) != blob:
            raise lz.Abbruch('VERGLEICH_BLOB:%s' % datei)
    lauf = neu_vergleichen(a.lauf.resolve(), a.out.resolve(), vergleich, a.comparison_commit)
    (a.out / 'lauf.json').write_bytes(lz.kanonisch(lauf) + b'\n')
    print(json.dumps({'zaehlung': lauf['zaehlung']}, ensure_ascii=False))
    return 0 if lz.bestanden(True, lauf['zaehlung']) else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except lz.Abbruch as fehler:
        print('A177-Neuvergleich: Abbruch %s' % fehler, file=sys.stderr)
        sys.exit(2)
