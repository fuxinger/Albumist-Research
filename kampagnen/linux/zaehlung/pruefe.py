"""Z598/Z599. python3 pruefe.py [Ordner] [--negativ]"""
import json
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path


def span(days):
    if not days:
        return dict(von=None, bis=None, tage=0)
    return dict(von=str(min(days)), bis=str(max(days)), tage=(max(days)-min(days)).days+1)


def report(trips, photos, home):
    passport = defaultdict(list)
    ranges = defaultdict(set)
    result = {}
    for trip, ids in sorted(trips.items()):
        members = [photos[k] for k in sorted(ids)]
        dates = [date.fromisoformat(x['tag']) for x in members]
        valid = [x for x in members if not x['umstieg'] and x['land'] != home and x['land']]
        countries = sorted({x['land'] for x in valid})
        places = Counter(x['ort'] for x in members if x['ort'] and not x['umstieg'])
        result[trip] = dict(fotos=len(ids), ids=sorted(ids), **span(dates),
                            orte=sorted(k for k,n in places.items() if n>=3), laender=countries)
        for cc in countries:
            days = {date.fromisoformat(x['tag']) for x in valid if x['land']==cc}
            passport[cc].extend(x for x in valid if x['land']==cc)
            ranges[cc].update(days)
            for a,b in zip(sorted(days),sorted(days)[1:]):
                if not any(a<d<b for d in dates):
                    ranges[cc].update(a+timedelta(days=i) for i in range(1,(b-a).days))
    book = {}
    for cc, group in passport.items():
        days = {x['tag'] for x in group}
        book[cc] = dict(fotos=len(group), von=min(days), bis=max(days),
                        tageMitFoto=len(days), tageMitLuecke=len(ranges[cc]))
    return dict(reisen=result, reisepass=book)


def replay(case):
    photos = {x['id']:x for x in case['fotos']}
    if len(photos)!=len(case['fotos']):
        raise ValueError('Doppelte Foto-ID')
    owners = {k:x['reise'] for k,x in photos.items()}
    active = set(photos)
    trips = set(owners.values())
    states = []
    for op in case['aktionen']:
        action, *args = op
        if action in ('entfernen','zurueck'):
            keys = set(args)
            if not keys or not keys <= (active if action=='entfernen' else photos.keys()-active):
                raise ValueError(op)
            active ^= keys
        elif action=='teilen':
            old, new, first = args
            if old not in trips or new in trips or owners[first]!=old:
                raise ValueError(op)
            trips.add(new)
            for k in owners:
                if owners[k]==old and k>=first:
                    owners[k]=new
        elif action=='vereinen':
            left,right=args
            if left==right or not {left,right}<=trips:
                raise ValueError(op)
            trips.remove(right)
            owners={k:left if v==right else v for k,v in owners.items()}
        else:
            raise ValueError(op)
        states.append(report({t:{k for k in active if owners[k]==t} for t in trips},
                             photos, case['heimatland']))
    return states


if __name__=='__main__':
    args=[x for x in sys.argv[1:] if x!='--negativ']
    folder=Path(args[0]) if args else Path(__file__).parent
    count=0
    for i in range(1,25):
        key=f'Z{i:02}'
        case=json.loads((folder/(key+'.json')).read_text(encoding='utf8'))
        if i==3 and '--negativ' in sys.argv:
            case['soll'][-1]['reisen']['A']['tage']-=1
        if case['id']!=key or not case['aktionen'] or case['soll']!=replay(case):
            raise SystemExit(key+': Sollabweichung')
        count+=len(case['soll'])
    print(f'24 Fälle, {count} Zustände OK')
