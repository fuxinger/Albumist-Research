"""python3 pruefe_meer.py [meer-v1.json]"""
import json
import sys
from pathlib import Path

def check(rows):
    if [p['id'] for p in rows] != list(range(1,31)):
        raise ValueError("IDs 1–30 erwartet")
    seen=set()
    for p in rows:
        i=p['id']
        a,b=p['lat'],p['lon']
        if not (-90<=a<=90 and -180<=b<=180 and (a,b) not in seen and
                p['quelle'].startswith('https://www.openstreetmap.org/?mlat=')):
            raise ValueError(f"{i}: Ort oder Beleg")
        seen.add((a,b))
        special=i>=25
        if i<=10 and p['karte']!='Lücke':
            raise ValueError(f"{i}: Wasserprobe")
        karte=p['appKarte']
        if karte['umstritten']!=special or (i<=10 and (karte['land'] or karte['sicher'])):
            raise ValueError(f"{i}: Karte der App")
        # Kennt die Karte der App das Land sicher, gilt sie auch ohne Land in der Antwort (PlaceResolution.merge).
        sicher=bool(karte['land'] and karte['sicher'])
        expected={'mitLand':'unsicher' if special else 'mit',
                  'ohneLand':'ohne' if i<=10 else 'unsicher' if special else 'mit' if sicher else 'wiederholen',
                  'ausfall':'wiederholen'}
        if p['soll']!=expected:
            raise ValueError(f"{i}: erwartet {expected}, erhalten {p['soll']}")
    print('30 Punkte, 90 Lagen OK')

if __name__=='__main__':
    source=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('meer-v1.json')
    check(json.loads(source.read_text(encoding='utf8'))['punkte'])
