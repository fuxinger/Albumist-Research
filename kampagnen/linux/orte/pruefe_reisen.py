"""python3 pruefe_reisen.py · rechnet die 60 Sollreisen aus Orten und Fotozahlen nach, ohne App-Code.

Regeln: Ordner = Land mit den meisten Fotos, bei Gleichstand das erste (E30-91 R2); Stadtname ab 60 % der Fotos;
Titel nennt einen Ort, eine Region oder ein Land der Reise. Fälle 41–50 paarweise umgekehrt.
"""
import json
from collections import Counter
from pathlib import Path


def orte(daten):
    gruppen = daten['destinations'] + [daten['antarcticSettlement']]
    return {o['id']: o for g in gruppen for o in [g['city']] + g['neighbors']}


def soll(reise, ort):
    laender, staedte, namen = Counter(), Counter(), set()
    for tag in reise['days']:
        o, n = ort[tag['place']], len(tag['photos'])
        laender[o['country']] += n          # Counter behält die Reihenfolge: das erste Land gewinnt den Gleichstand
        staedte[o['id']] += n
        namen |= {o['de'], o['region'], o['country']}
    stadt, n = staedte.most_common(1)[0]
    return {'folder': max(laender, key=laender.get), 'titleContainsAny': sorted(namen),
            'cityAt60Percent': ort[stadt]['de'] if 10 * n >= 6 * sum(staedte.values()) else None}


def pruefe(reisen, ort):
    fehler = []
    for r in reisen:
        fotos = [f for t in r['days'] for f in t['photos']]
        tage = [t['day'] for t in r['days']]
        if len(set(fotos)) != len(fotos) or tage != sorted(set(tage)):
            fehler.append((r['id'], 'Fotos doppelt oder Tage nicht der Reihe nach'))
        fehler += [(r['id'], k, r.get(k), v) for k, v in soll(r, ort).items() if r.get(k) != v]
    for a, b in zip(reisen[40:50:2], reisen[41:50:2]):
        folge = [[(t['place'], len(t['photos'])) for t in r['days']] for r in (a, b)]
        if folge[0] != folge[1][::-1] or a['folder'] == b['folder']:
            fehler.append((a['id'], b['id'], 'kein umgekehrtes Paar'))
    if [r['id'] for r in reisen] != list(range(1, 61)):
        fehler.append('60 Reisen mit den Nummern 1 bis 60 erforderlich')
    return fehler


if __name__ == '__main__':
    hier = Path(__file__).parent
    ort = orte(json.loads((hier / 'orte-v1.json').read_text(encoding='utf8')))
    fehler = pruefe(json.loads((hier / 'reisen-v1.json').read_text(encoding='utf8')), ort)
    if fehler:
        raise SystemExit('\n'.join(map(str, fehler)))
    print('60 Reisen nachgerechnet, 0 Abweichungen')
