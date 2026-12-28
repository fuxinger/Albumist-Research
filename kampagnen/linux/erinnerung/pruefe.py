"""Jahrestage und Ausschluss entlang der Bearbeitungsschritte prüfen."""
from collections import Counter, defaultdict
from datetime import date, datetime, time
from pathlib import Path
import json
import sys
from zoneinfo import ZoneInfo


def plan(case):
    trips={k:list(map(datetime.fromisoformat,v)) for k,v in case['aufnahmen'].items()}
    muted=set()
    for op,*args in case['aktionen']:
        if op=='planen':
            continue  # Vollständige Neuberechnung, keine Anfügung.
        a=args[0]
        if a not in trips:
            raise ValueError(a)
        if op in ('aus','spaeter'):
            muted.add(a)
        elif op=='teilen':
            b,i=args[1],int(args[2])
            if b in trips or not 0<i<len(trips[a]):
                raise ValueError(args)
            trips[b]=trips[a][i:]
            trips[a]=trips[a][:i]
            if a in muted:
                muted.add(b)
        elif op=='verbinden':
            b=args[1]
            trips[a]=sorted(trips[a]+trips.pop(b))
            if b in muted:
                muted.add(a)
        elif op=='erstesWeg':
            trips[a].pop(0)
        else:
            raise ValueError(op)
    weeks=defaultdict(list)
    for k,v in trips.items():
        if k in muted or not v:
            continue
        first=min(v).date()
        for year in case['jahre']:
            try:
                day=first.replace(year=year)
            except ValueError:
                day=date(year,2,28)
            weeks[day.isocalendar()[:2]].append((day,first,k))
    sent=Counter()
    events=[]
    for week,items in sorted(weeks.items()):
        day,_,k=min(items,key=lambda x:(sent[x[2]],x[0],x[1],x[2]))
        sent[k]+=1
        event=datetime.combine(day,time(9),ZoneInfo(case['telefonzone']))
        events.append(dict(reise=k,datum=str(event.date()),uhr=event.strftime('%H:%M'),anzahl=1))
    return events


def verify(case):
    events=case['soll']
    if case['jahre']!=[2027,2028,2029] or len(events)!=case['gesamt'] or plan(case)!=events:
        return False
    weeks=set()
    yearly=set()
    for row in events:
        day=date.fromisoformat(row['datum'])
        week=day.isocalendar()[:2]
        key=(day.year,row['reise'])
        if week in weeks or key in yearly or row['anzahl']!=1:
            return False
        weeks.add(week)
        yearly.add(key)
    return True


if __name__=='__main__':
    args=[x for x in sys.argv[1:] if x!='--negativ']
    folder=Path(args[0]) if args else Path(__file__).parent
    total=0
    for i in range(1,21):
        key=f'E{i:02}'
        case=json.loads((folder/(key+'.json')).read_text(encoding="utf-8"))
        if i==10 and '--negativ' in sys.argv:
            case['soll'][0]['anzahl']=2
        if key!=case['id'] or not verify(case):
            raise SystemExit(key+': Sollabweichung')
        total+=len(case['soll'])
    print(f'20 Fälle, {total} Mitteilungen OK')
