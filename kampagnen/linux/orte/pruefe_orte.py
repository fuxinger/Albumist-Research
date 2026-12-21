"""python3 pruefe_orte.py · Python >=3.9 mit IANA-Zeitzonen."""
import json
from pathlib import Path
from math import radians, sin, cos, asin, sqrt
from collections import defaultdict
from zoneinfo import ZoneInfo

def km(a,b):
    x,y,u,v = map(radians,(a['lat'],a['lon'],b['lat'],b['lon']))
    return 12742*asin(sqrt(sin((x-u)/2)**2+cos(x)*cos(u)*sin((y-v)/2)**2))

def check(data):
    groups = data['destinations']
    names, ids, border = defaultdict(set), {}, set()
    if len(groups)!=40 or len({g['city']['id'] for g in groups})!=40:
        raise ValueError('40 verschiedene Städte erforderlich')
    for g in groups+[data['antarcticSettlement']]:
        a, ns = g['city'], g['neighbors']
        if not 3<=len(ns)<=5 or len({b['id'] for b in ns})!=len(ns):
            raise ValueError(a)
        for b in [a]+ns:
            if not all(isinstance(b[k],str) and b[k].strip() for k in ('de','en','region','country','code','tz')):
                raise ValueError(b)
            if not (-90<=b['lat']<=90 and -180<=b['lon']<=180 and len(b['code'])==2 and b['code'].isupper()):
                raise ValueError(b)
            ZoneInfo(b['tz'])
            if type(b['id'])!=int or b['id']<=0 or ids.setdefault(b['id'],b)!=b:
                raise ValueError(b)
        for b in ns:
            if not 3<=km(a,b)<=30:
                raise ValueError((a,b))
            if b['code']!=a['code']:
                border.add(a['id'])
        if a['code']!='AQ':
            names[a['de']].add(a['code'])
    duplicates = sorted(k for k,v in names.items() if len(v)>1)
    if len(duplicates)<5 or len(border)<5:
        raise ValueError((duplicates,border))
    print(len(groups),'Städte + Antarktis,',len(border),'grenznah, Namenspaare:',duplicates)

if __name__=='__main__':
    check(json.loads(Path(__file__).with_name('orte-v1.json').read_text(encoding='utf8')))
