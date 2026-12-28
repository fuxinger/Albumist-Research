import json,sys
from pathlib import Path
d=json.loads(Path(__file__).with_name('daten.json').read_text())
rows=d['laender']
codes=d['google_liste']
if len(set(codes))!=113 or len(rows)!=40 or len({r['iso'] for r in rows})!=40:
    raise SystemExit('Umfang')
if '--negativ' in sys.argv:
    next(r for r in rows if r['iso']=='MAR')['google']=True
for n,r in enumerate(rows):
    if n+1!=r['rang'] or (n and r['ankuenfte_tsd']>rows[n-1]['ankuenfte_tsd']):
        raise SystemExit('Rangfolge')
    if r['google']!=(r['iso'] in codes) or r['google']!=(r['wahl']=='G'):
        raise SystemExit('Google-Länderliste '+r['iso'])
    s=d['quellen'][r['wahl']]
    if not all(s.values()) or not s['download'].startswith('https://') or any(x in s['lizenzzitat'] for x in ('-NC','-ND')):
        raise SystemExit('Quellenfehler')
    if r['geeignet']!=(r['wahl'] not in ['U','H']):
        raise SystemExit('Einzelhaus')
print(len(rows),'Ziele,',sum(r['google'] for r in rows),'Google,',sum(r['geeignet'] for r in rows),'bedingt geeignet')
