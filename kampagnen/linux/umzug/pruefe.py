"""python3 pruefe.py [Ordner mit den 24 Eingaben]"""
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent
DATA = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT
validator = Draft202012Validator(json.loads(
    (ROOT.parent/'referenz-v1/library.schema.json').read_text()),format_checker=FormatChecker())


def require(ok, label):
    if not ok:
        raise ValueError(f"{key}: {label}")


expected = [f'{letter}{i+1:02}' for letter,n in zip('ABCD',[10,4,6,4]) for i in range(n)]
cases = json.loads((DATA/'soll-v1.json').read_text(encoding="utf-8"))
if [r['id'] for r in cases] != expected:
    raise ValueError('Fallliste')
total = 0
for case in cases:
    key = case['id']
    obj = json.loads((DATA/(key+'.json')).read_text())
    validator.validate(obj)
    total += len(obj['assets'])
    ids = {x['id']:x for x in obj['assets']}
    require(len(ids)==len(obj['assets']), 'doppelte ID')
    periods = case['zeiten']
    trips = [p for p in periods if p['biografie']=='Reise']
    home = [p for p in periods if p['biografie']=='Alltag']
    truth = obj['truth']
    require(not truth['confirmed_home_assets'], 'vorweggenommene Antwort')
    require(len(trips)==len(truth['episodes']), 'Anzahl Reisen')
    cursor = 0
    keys = list(ids)
    homeids = []
    end = None
    for p in periods:
        first,last = map(date.fromisoformat,[p['von'],p['bis']])
        require(end is None or first>end, 'Überlappung')
        if key[0] in 'AB' and end:
            require(first-end==timedelta(days=1), 'Lücke')
        end = last
        members = keys[cursor:keys.index(p['letztes'])+1]
        require(members and members[0]==p['erstes'], 'Mitgliedschaft')
        cursor += len(members)
        days = [(datetime.fromisoformat(ids[k]['captured_at'].replace('Z','+00:00'))+
                 timedelta(minutes=ids[k]['offset_minutes'])).date() for k in members]
        require(days[0]==first and max(days)<=last and days==sorted(days), 'Datum')
        if p in trips:
            e = truth['episodes'][trips.index(p)]
            require((e['start'],e['end'],e['members'])==(p['von'],p['bis'],members)
                    and days[-1]==last and len(days)>=5, 'Reisegrenzen')
            require(all(ids[k]['location']==e['destination'] for k in members),'Ziel')
        else:
            homeids.extend(members)
            if key.startswith('A') and first>=date(2023,7,1):
                step = case['takt']
                require(step in (3,5,7,10) and days==[first+timedelta(days=i)
                        for i in range(0,(last-first).days+1,step)],'Takt')
    require(cursor==len(ids) and homeids==truth['home_assets'],'Abdeckung')
    if key[0]=='A':
        visits=[p for p in trips if p['ort']==case['vorher']]
        require(visits and len(trips)-len(visits)==2 and all(3 <=
            (date.fromisoformat(p['bis'])-date.fromisoformat(p['von'])).days+1 <= 21
            for p in visits),'Besuche und Urlaube')
    if key[0]=='B':
        require(len(trips)==(2 if key=='B01' else 1),'Rückkehr')
    if key[0]=='C':
        i=int(key[1:])-1
        require(len(homeids)==[0,1,2,3,0,0][i] and len(trips)==[6,6,6,6,1,2][i],'Sparszenario')
        require(len({e['destination']['country'] for e in truth['episodes']})==len(trips),'Länder')
        require([p['r10'] for p in trips]==['Reise']*(len(trips)-1)+['Alltag']
                and all(p['immerReise']=='Reise' for p in trips),'Z609 Varianten')
    if key[0]=='D':
        require(len(home)<len(trips) and all(p['ort']==case['automatisch']
                and p['r10']=='Alltag' and p['korrigiert']=='Reise' for p in trips),'R10')
print(f'24 Fälle, {total} Fotos OK')
