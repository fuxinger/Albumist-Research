"""Abstände und Aufenthalte getrennt prüfen. Standardbibliothek."""
from datetime import datetime
import json
import math
from pathlib import Path
import sys


def distance(a,b):
    # Sehnenlänge auf der Einheitskugel, in Bogenlänge umgerechnet.
    def xyz(point):
        lat,lon=map(math.radians,point)
        return math.cos(lat)*math.cos(lon), math.cos(lat)*math.sin(lon), math.sin(lat)
    return round(12742000*math.asin(math.dist(xyz(a),xyz(b))/2),3)


def visit(airport,pics):
    land=[x for x in pics if not x['see']]
    if not land:
        return False
    times=[datetime.fromisoformat(x['zeit']) for x in land]
    return (max(times)-min(times)).total_seconds()>21600 or any(
        distance(airport,x['punkt'])>1500 for x in land)


if __name__=='__main__':
    args=[x for x in sys.argv[1:] if x!='--negativ']
    folder=Path(args[0]) if args else Path(__file__).parent
    for i in range(1,21):
        key=f'U{i:02}'
        r=json.loads((folder/(key+'.json')).read_text(encoding='utf8'))
        airport=r['mitte']
        expected=r['soll']
        if i==16 and '--negativ' in sys.argv:
            expected['landGezaehlt']=True
        groups=r['aufenthalte']
        results=[visit(airport,group) for group in groups]
        if (key!=r['id'] or not expected['regel'] or not groups or not all(groups)
            or round(distance(airport,r['hafen']))!=r['hafenMeter']
            or results!=expected['jeAufenthalt'] or any(results)!=expected['landGezaehlt']
            or (i==9 and expected['eigeneReise']!=(len(groups[0])>=5))):
            raise SystemExit(key+': Sollabweichung')
        if 15<=i<=17 and max(distance(airport,x['punkt']) for x in groups[0])!=1500+i-16:
            raise SystemExit(key+': falscher Randpunkt')
        if 18<=i<=20:
            times=[datetime.fromisoformat(x['zeit']) for x in groups[0]]
            if (max(times)-min(times)).total_seconds()!=(360+i-19)*60:
                raise SystemExit(key+': falsche Zeitgrenze')
    print('20 Prüfungen OK')
