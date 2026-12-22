"""Die fünf Vergleiche der App mit der unabhängigen Referenz (A177), jede Nacht: Umfang und Urteil.

  umfang --tag JJJJ-MM-TT    Startwerte der drei großen Vergleiche: nachts 120 neue, sonntags die 411 festen aus LAUF-A177.md
  urteil ORDNER --bekannt D  liest, was vergleiche.sh in ORDNER schrieb, und sagt „OK“ (Ende 0) oder „BEFUND“ (Ende 1)

Der Exitcode von vergleiche.sh reicht nicht: „Inhalte“ endet immer mit 1, weil Stellvertreter in 7 von 10 Mediatheken
ungemessen bleiben, und maß vom 18. bis 22.12.2026 still gar nichts. Ein Befund ist darum:
  - ein Vergleich ohne Bericht, ein Swift-Lauf ohne Erfolg, ein Fehler des Vergleichers,
  - keine einzige bestandene Mediathek (nichts gemessen),
  - eine Art von Fund, die nicht in der Liste der bekannten steht, oder ein bekannter nach seinem Datum,
  - mehr Ungemessenes als HOECHSTENS_UNGEMESSEN.
Nie ein Tor (E30-49); nur ausgedachte Daten.
"""
import argparse
import collections
import datetime as dt
import json
import os
import sys

FEST = '1-411'  # die Startwerte von LAUF-A177.md; Lebenszyklus und späte Fotos passen auf einen Teil davon
JE_NACHT, ERSTER, ERSTER_TAG = 120, 1001, dt.date(2026, 12, 23)
GROSS = ('lebenszyklus', 'spaetfotos', 'inhalte')
# Anteil der Mediatheken (Inhalte: der Wege) ohne Messung. Grenzfälle am 22.12.: 7 von 31, Inhalte 1.157 von 2.466.
HOECHSTENS_UNGEMESSEN = {'grenzfaelle': 0.3, 'alben': 0.0, 'lebenszyklus': 0.0, 'spaetfotos': 0.0, 'inhalte': 0.6}


def umfang(tag: dt.date) -> str:
    if tag.isoweekday() == 7:
        return FEST
    erster = ERSTER + max((tag - ERSTER_TAG).days, 0) * JE_NACHT
    return f'{erster}-{erster + JE_NACHT - 1}'


def lesen(ordner: str, *teile: str):
    with open(os.path.join(ordner, *teile), encoding='utf-8') as datei:
        return json.load(datei)


def arten(funde) -> collections.Counter:
    """Die Funde eines Berichts: eine Liste von Arten oder {Art: Anzahl}."""
    return collections.Counter(funde)


def gelesen(ordner: str, name: str) -> dict:
    """Ein Vergleich in einer Form: ob alles lief, Anzahl je Urteil, Anzahl der Mediatheken je Art von Fund."""
    funde = collections.Counter()
    if name == 'grenzfaelle':
        lauf, bericht = lesen(ordner, name, 'lauf.json'), lesen(ordner, name, 'bericht.json')
        gut = lauf['vergleich_rc'] == 0 and all(teil['rc'] == 0 for teil in lauf['swift'].values())
        zeilen = [(zeile['status'], zeile['findings']) for zeile in bericht['records']]
    elif name == 'alben':
        bericht = lesen(ordner, name, 'bericht.json')
        gut = all(teil['rc'] == 0 for teil in bericht['lauf'].values())
        zeilen = [(zeile['status'], zeile.get('gruende') or []) for zeile in bericht['ergebnisse']]
        zeilen = [(urteil, funde_ if urteil != 'PASS' else []) for urteil, funde_ in zeilen]
    else:
        lauf = lesen(ordner, name, 'lauf.json')
        gut = lauf['swift_ok'] is True
        eintraege = lauf['wege' if name == 'inhalte' else 'seeds'].values()
        zeilen = [(eintrag['status'], eintrag.get('funde') or []) for eintrag in eintraege]
    zaehlung = collections.Counter(urteil for urteil, _ in zeilen)
    for _, je_zeile in zeilen:
        funde.update(set(arten(je_zeile)))
    return {'gut': gut, 'zaehlung': zaehlung, 'funde': funde}


def beurteilt(name: str, stand: dict, bekannt: dict, heute: dt.date) -> list:
    """Die Gründe, aus denen dieser Vergleich ein Befund ist; leer: in Ordnung."""
    gruende, zaehlung = [], stand['zaehlung']
    if not stand['gut']:
        gruende.append('der Swift-Lauf oder der Vergleicher endete nicht mit Erfolg')
    if not zaehlung['PASS']:
        gruende.append('keine Mediathek bestand: nichts gemessen')
    for urteil in sorted(set(zaehlung) - {'PASS', 'FINDING', 'FAIL', 'UNMEASURED', 'NICHT_IM_VERTRAG'}):
        gruende.append(f'{zaehlung[urteil]} mit „{urteil}“')
    gemessen = sum(zaehlung[urteil] for urteil in ('PASS', 'FINDING', 'FAIL', 'UNMEASURED'))
    if gemessen and zaehlung['UNMEASURED'] / gemessen > HOECHSTENS_UNGEMESSEN[name]:
        gruende.append(f"{zaehlung['UNMEASURED']} von {gemessen} ungemessen, erlaubt sind {HOECHSTENS_UNGEMESSEN[name]:.0%}")
    if zaehlung['FINDING'] + zaehlung['FAIL'] and not stand['funde']:
        gruende.append('Abweichungen ohne Art')
    for art, zahl in sorted(stand['funde'].items()):
        eintrag = bekannt.get(art)
        if eintrag is None:
            gruende.append(f'neue Art von Fund: {art} ({zahl})')
        elif heute > dt.date.fromisoformat(eintrag['bis']):
            gruende.append(f"{art} ({zahl}) war als {eintrag['befund']} nur bis {eintrag['bis']} bekannt")
    return gruende


def urteil(ordner: str, bekannt: dict, heute: dt.date) -> tuple:
    """(alles in Ordnung, Zeilen des Berichts)"""
    zeilen = ['| Vergleich | bestanden | Abweichung | ungemessen | bekannte Funde | Urteil |', '|---|---|---|---|---|---|']
    alles = []
    for name in ('grenzfaelle', 'alben', *GROSS):
        try:
            stand = gelesen(ordner, name)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as fehler:
            alles.append(f'{name}: kein Bericht ({type(fehler).__name__})')
            zeilen.append(f'| {name} | – | – | – | – | **kein Bericht** |')
            continue
        gruende = beurteilt(name, stand, bekannt, heute)
        alles += [f'{name}: {grund}' for grund in gruende]
        z = stand['zaehlung']
        alte = ', '.join(f"{bekannt[art]['befund']} {zahl}" for art, zahl in sorted(stand['funde'].items()) if art in bekannt)
        zeilen.append(f"| {name} | {z['PASS']} | {z['FINDING'] + z['FAIL']} | {z['UNMEASURED']} | {alte or '–'} "
                      f"| {'**Befund**' if gruende else 'in Ordnung'} |")
    return not alles, zeilen + [''] + [f'- {grund}' for grund in alles]


def bekannte(pfad: str) -> dict:
    with open(pfad, encoding='utf-8') as datei:
        return {art: eintrag for eintrag in json.load(datei)['bekannt'] for art in eintrag['arten']}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('befehl', choices=['umfang', 'urteil'])
    p.add_argument('ordner', nargs='?')
    p.add_argument('--tag', type=dt.date.fromisoformat, default=None)
    p.add_argument('--bekannt')
    a = p.parse_args(argv)
    heute = a.tag or dt.datetime.now(dt.timezone.utc).date()
    if a.befehl == 'umfang':
        print(umfang(heute))
        return 0
    gut, zeilen = urteil(a.ordner, bekannte(a.bekannt), heute)
    print('\n'.join([f"## Vergleiche mit der Referenz: {'OK' if gut else 'BEFUND'}", '', *zeilen]))
    if not gut:
        for zeile in zeilen:
            if zeile.startswith('- '):
                print(f'::error title=Vergleich mit der Referenz (A177)::{zeile[2:]}', file=sys.stderr)
    return 0 if gut else 1


if __name__ == '__main__':
    sys.exit(main())
