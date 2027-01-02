"""Nur lokal. Python 3.10+. Aufruf siehe PLAN.md."""
import argparse
import json
import math
import secrets
from pathlib import Path


def vorbereiten(x, y, automatisch):
    if not all(math.isfinite(v) and 0 < v < 3600 for v in (x, y)):
        raise ValueError("Dauern in Sekunden prüfen")
    rng = secrets.SystemRandom()
    plan = {}
    for typ, n in [('probe', 3), ('test', 24)]:
        folge = list("XY" * (n // 2)) + [rng.choice("XY")] * (n % 2)
        rng.shuffle(folge)
        for start in folge:
            # Frische Losnummer pro Platz. Letztes Bit legt die Reihenfolge fest.
            while True:
                code = secrets.token_hex(4)
                if code not in plan and "XY"[int(code, 16) % 2] == start:
                    break
            plan[code] = typ
    return dict(dauer=dict(X=x, Y=y), ziel=automatisch, plan=plan)


def pruefe(plan, antworten):
    if plan['ziel'] not in ('X', 'Y') or list(plan['plan'].values()).count('test') != 24:
        raise ValueError('Schlüssel prüfen')
    gesehen, fertig, fehler, stimmen, probe = {}, set(), [], [], []
    abbruch = dict(X=0, Y=0)
    for i, a in enumerate(antworten, 1):
        try:
            code = a['los']
            if code not in plan['plan']:
                raise ValueError('unbekanntes Los')
            if a['id'] in gesehen:
                if gesehen[a['id']] != a:
                    raise ValueError('widersprüchliche Kopien')
                continue
            if not isinstance(a['id'], str) or not a['id']:
                raise ValueError('ID fehlt')
            gesehen[a['id']] = a
            erste = "XY"[int(code, 16) % 2]
            reihe = erste + ('Y' if erste == 'X' else 'X')
            if a['folge'] != reihe:
                raise ValueError('Reihenfolge passt nicht zum Los')
            haupt = plan['plan'][code] == 'test'
            if a['wahl'] is None:
                if haupt:
                    abbruch[erste] += 1
                else:
                    probe.append('Abbruch')
                continue
            if code in fertig:
                raise ValueError('zweite Stimme für dasselbe Los')
            if type(a['wahl']) is not int or a['wahl'] not in (1, 2):
                raise ValueError('Wahl prüfen')
            if not isinstance(a['warum'], str) or len(a['warum']) > 280:
                raise ValueError('Begründung prüfen')
            if len(a['filme']) != 2:
                raise ValueError('beide Filme nötig')
            for f, buchstabe in zip(a['filme'], reihe):
                d = plan['dauer'][buchstabe]
                if not all(type(f[k]) in (float, int) and math.isfinite(f[k])
                           for k in ('dauer', 'gesehen', 'zeit')):
                    raise ValueError('Messwert fehlt')
                if (f['ende'] is not True or abs(f['dauer']-d) > .15
                        or not d-.25 <= f['gesehen'] <= d+.25 or f['zeit'] < d-.25):
                    raise ValueError('zu kurz oder falscher Film')
            fertig.add(code)
            if haupt:
                stimmen.append((erste == plan['ziel'], reihe[a['wahl']-1] == plan['ziel'], a['warum']))
            else:
                probe.append(a['warum'])
        except (KeyError, TypeError, ValueError, IndexError) as e:
            fehler.append(f'Datensatz {i} ungültig ({e})')
    n = len(stimmen)
    zuerst = sum(v[0] for v in stimmen)
    ja = sum(v[1] for v in stimmen)
    komplett = n == 24 and zuerst == 12 and not fehler
    return dict(urteil=('bestanden' if ja >= 18 else 'nicht bestanden') if komplett
                else 'kein Urteil', gueltig=n, automatisch=ja,
                automatisch_zuerst=[sum(x and y for x, y, _ in stimmen), zuerst],
                automatisch_zweit=[sum(not x and y for x, y, _ in stimmen), n-zuerst],
                abbrueche_nach_erstem_filmtyp=abbruch,
                kopien=len(antworten)-len(gesehen) if not fehler else None,
                fehler=fehler, vorprobe=probe,
                warum=[dict(automatisch=y, text=t) for _, y, t in stimmen])


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--neu', nargs=3, metavar=('SEK_X', 'SEK_Y', 'ZIEL'))
    p.add_argument('dateien', nargs='*', type=Path)
    args = p.parse_args()
    if args.neu:
        x, y, ziel = args.neu
        if ziel not in ('X', 'Y'):
            p.error('Ziel X oder Y')
        key = vorbereiten(float(x), float(y), ziel)
        with open('privat.json', 'x', encoding='utf8') as out:
            json.dump(key, out)
        for los, gruppe in key['plan'].items():
            print(gruppe, los)
    else:
        if not args.dateien:
            p.error('Antwortdateien angeben')
        key = json.loads(Path('privat.json').read_text(encoding='utf8'))
        rows = [json.loads(line) for path in args.dateien
                for line in path.read_text(encoding='utf8').splitlines() if line.strip()]
        print(json.dumps(pruefe(key, rows), ensure_ascii=False, indent=2, allow_nan=False))
