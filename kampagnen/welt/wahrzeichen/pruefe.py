"""Feste Stichprobe. Kein erneuter Abruf des veränderlichen OSM-Bestands."""
import json,re,sys
from pathlib import Path
from collections import Counter

d=json.loads(Path(__file__).with_name('daten.json').read_text())
rows=d['orte']
if '--negativ' in sys.argv:
    rows[-1]['id']=rows[0]['id']
ids={r['id'] for r in rows}
if len(rows)!=100 or len(ids)!=100 or ids!=set(d['osm']):
    raise SystemExit('Doppelte oder fehlende Referenz')
formen=Counter(r['form'] for r in rows)
if set(formen)!=set('Kuppel Turm Bogen Pyramide Brücke Ruine Sonstiges'.split()):
    raise SystemExit('Grundform')
for r in rows:
    q=r['id']
    if not (re.fullmatch(r'Q[1-9]\d*',q) and 0<r['hoehe_m']<2000 and r['name']
            and r['hoehenquelle'].startswith('https://') and q+'.json?revision=' in r['quelle']
            and r['hinweis'] and r['panorama'].endswith('#Freedom_of_panorama')):
        raise SystemExit(q+' Stammdaten')
    o=d['osm'][q]
    l,b,h,t=map(float,o['abfrage'].split('bbox=')[1].split(','))
    if not (-180<l<r['lon']<h<180 and -90<b<r['lat']<t<90):
        raise SystemExit(q+' Lage')
    if not re.fullmatch('[a-f0-9]{64}',o['sha256']) or o['byte']<=0:
        raise SystemExit(q+' Nachweis')
    if o['teil_mit_hoehe'] and not (o['treffer_im_radius'] and o['naechstes_teil'] and o['teilhoehe'] and 0<=o['abstand_m']<=130):
        raise SystemExit(q+' OSM')
print(len(rows),'Orte, davon',sum(o['teil_mit_hoehe'] for o in d['osm'].values()),'mit zugeordnetem Gebäudeteil',dict(formen))
