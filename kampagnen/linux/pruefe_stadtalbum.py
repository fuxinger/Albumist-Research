"""Aufruf ohne Argument prüft die Sollwerte, mit Pfad die Zuordnung eines Testlaufs."""
import json, sys
from pathlib import Path
from datetime import datetime
from collections import defaultdict, Counter
from zoneinfo import ZoneInfo

root = Path(__file__).parent
places = json.loads((root/'orte/orte-v1.json').read_text(encoding='utf8'))
zones = {p['id']:ZoneInfo(p['tz']) for g in places['destinations'] for p in [g['city']]+g['neighbors']}
cases = json.loads((root/'stadtalbum-v1.json').read_text())
if [c['id'] for c in cases] != list(range(1,31)):
    raise ValueError('Fallliste')

def check(case, got):
    dates, all_ids, visits = defaultdict(list), [], []
    for j,v in enumerate(case['visits'],1):
        times, names, ids = [], [], []
        for k,(place,time,named) in enumerate(v['photos'],1):
            t = datetime.fromisoformat(time)
            if type(named)!=bool or t.astimezone(zones[place]).isoformat(timespec='minutes')!=time:
                raise ValueError(time)
            times.append(t)
            ids.append(f'{j}.{k}')
            if named:
                names.append(place)
        center = v['center']
        if not times or times!=sorted(times) or (names and names.count(center)<=len(names)/2) or (not names and center is not None):
            raise ValueError(v)
        short = (times[-1].date()-times[0].date()).days < 3
        if short and center is not None:
            dates[center].append(times[0].date())
        visits.append((center,short,ids))
        all_ids.extend(ids)
    if Counter(x for group in got.values() for x in group)!=Counter(all_ids):
        raise ValueError('Foto fehlt oder doppelt')
    wanted = defaultdict(set)
    for j,(p,short,ids) in enumerate(visits,1):
        days = sorted(dates[p])
        routine = any((b-a).days<=365 for a,b in zip(days,days[2:]))
        wanted[f'city:{p}' if routine and short else f'trip:{j}'].update(ids)
    if {k:set(v) for k,v in got.items()}!=wanted:
        raise ValueError(f"Fall {case['id']}: falscher Vorschlag")

if __name__=='__main__':
    results = json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv)>1 else {str(c['id']):c['expected'] for c in cases}
    if set(results)!={str(c['id']) for c in cases}:
        raise ValueError('Fall fehlt oder fremd')
    for case in cases:
        check(case,results[str(case['id'])])
    print('30 Fälle vollständig und eindeutig')
