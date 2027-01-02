"""Nur lokal, Python 3.10+. Eine Textzeile je Eingang. Siehe PLAN.md."""
import argparse
import json
import math
import re
from pathlib import Path

FORMAT = re.compile(r'([PT])-([A-F0-9]{12})-([XY])([012])([0-3])-([A-Z0-9]{3})-([A-Z0-9]{3})-(\d{2})', re.ASCII)


def lesen(zeile, dauer):
    code, _, warum = zeile.rstrip('\r\n').partition(' ')
    m = FORMAT.fullmatch(code.upper())
    if not m or len(warum) > 280:
        raise ValueError('Format')
    typ, nr, eins, wahl, maske, a, b, pruef = m.groups()
    if int(''.join(m.groups()[:-1]), 36) % 97 != int(pruef):
        raise ValueError('Prüfziffer')
    folge = eins + ('Y' if eins == 'X' else 'X')
    werte = [int(a, 36)/10, int(b, 36)/10]
    bits = int(maske)
    if bits == 2 or (wahl != '0' and bits != 3):
        raise ValueError('unvollständig')
    for j, sek in enumerate(werte):
        if bits & (1 << j):
            # Browsergrenze 0,25 s plus Rundung und Abweichung im Container.
            if not dauer[folge[j]]-.35 <= sek <= dauer[folge[j]]+.15:
                raise ValueError('Ansehzeit')
        elif sek != 0:
            raise ValueError('unplausible Zeit')
    return typ, nr, folge, int(wahl), warum, code.upper()


def pruefe(zeilen, x, y, ziel):
    if ziel not in ('X', 'Y') or not all(math.isfinite(d) and 1 <= d <= 3600 for d in (x,y)):
        raise ValueError('Filmlängen in Sekunden (1 bis 3600) und Ziel X oder Y prüfen')
    gueltig, gesehen, probleme, konflikte = [], {}, [], []
    abbruch = dict(X=0,Y=0)
    kopien = proben = ueberhang = 0
    for pos, zeile in enumerate(zeilen, 1):
        if not zeile.strip():
            continue
        try:
            typ, nr, folge, wahl, warum, code = lesen(zeile, dict(X=x, Y=y))
        except ValueError as exc:
            probleme.append([pos, str(exc)])
            continue
        if typ == 'P':
            proben += 1
            continue
        if nr in gesehen:
            if gesehen[nr] == code:
                kopien += 1
            else:
                konflikte.append(pos)
            continue
        gesehen[nr] = code
        if wahl == 0:
            abbruch[folge[0]] += 1
        elif len(gueltig) < 24:
            gueltig.append((folge[0] == ziel, folge[wahl-1] == ziel, warum))
        else:
            ueberhang += 1
    n = len(gueltig)
    info = dict(urteil='kein Urteil', gueltig=n, noch_noetig=24-n, kopien=kopien,
                abbruchbelege=abbruch, vorprobenzeilen=proben, ausgeschlossen=probleme,
                widerspruch_in_zeile=konflikte, weitere_stimmen=ueberhang)
    if konflikte:
        return dict(info, hinweis='Widersprüchliche Codes für dieselbe Nummer. Keine Ersetzung.')
    if n < 24:
        return info
    zuerst = sum(v[0] for v in gueltig)
    info['reihenfolge'] = [zuerst, 24-zuerst]
    if not 8 <= zuerst <= 16:
        return dict(info, hinweis='Reihenfolge außerhalb 8 bis 16. Kein Nachbesetzen.')
    ja = sum(v[1] for v in gueltig)
    info.update(urteil='bestanden' if ja >= 18 else 'nicht bestanden', automatisch=ja,
                automatisch_zuerst=[sum(x and y for x,y,_ in gueltig), zuerst],
                automatisch_zweit=[sum(not x and y for x,y,_ in gueltig), 24-zuerst],
                warum=[dict(automatisch=y,text=t) for _,y,t in gueltig])
    return info


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('datei', type=Path)
    p.add_argument('sek_x', type=float)
    p.add_argument('sek_y', type=float)
    p.add_argument('ziel', nargs='?', choices=['X','Y'])
    p.add_argument('--stand', action='store_true', help='Nur Zahl der gültigen Stimmen')
    args = p.parse_args()
    if not args.stand and not args.ziel:
        p.error('Ziel X oder Y angeben')
    with args.datei.open(encoding='utf-8-sig') as eingang:
        ergebnis = pruefe(eingang, args.sek_x, args.sek_y, args.ziel or "X")
    if args.stand:
        ergebnis = {"gueltig": ergebnis["gueltig"], "Konflikt": bool(ergebnis["widerspruch_in_zeile"])}
    print(json.dumps(ergebnis, ensure_ascii=False, indent=2))
