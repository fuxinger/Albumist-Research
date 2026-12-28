"""Python 3.10+, keine Netzabfragen."""
import json, math, sys, statistics
from pathlib import Path


def azimut(kamera, punkt):
    a,b,c,d = map(math.radians, kamera+punkt)
    return math.degrees(math.atan2(math.sin(d-b)*math.cos(c),
        math.cos(a)*math.sin(c)-math.sin(a)*math.cos(c)*math.cos(d-b))) % 360


def delta(x):
    return (x+180)%360-180


def test(f):
    az = []
    for p in f['punkte']:
        x,y = p['xy_prozent']
        if not (0 <= x <= 100 and 0 <= y <= 100):
            raise ValueError('Bildgrenze')
        winkel = math.degrees(math.atan((x/100-.5)*f['breite_durch_f']))
        az.append(azimut(f['kamera'],p['lat_lon'])-winkel)
    mitte = (az[0]+statistics.median(delta(a-az[0]) for a in az))%360
    return mitte,abs(delta(mitte-f['heading'])),max(abs(delta(a-mitte)) for a in az)


if __name__ == '__main__':
    data=json.loads(Path(__file__).with_name('daten.json').read_text())
    fotos=data['fotos']
    if '--negativ' in sys.argv:
        fotos[0]['heading']=(test(fotos[0])[0]+6)%360
    ok=0
    if len(set(f['seite'] for f in fotos))!=len(fotos):
        raise SystemExit('Doppeltes Foto')
    for f in fotos:
        if len(f['punkte'])!=3 or f['pixel'][0]<2000 or f['lizenz']!='CC0 1.0':
            raise SystemExit('Unvollständig')
        h,d,s=test(f)
        print(f"{f['id']:3} {h:6.1f}° Δ {d:5.1f}° Streuung max {s:4.1f}°", 'Angabe falsch' if d>5 else 'innerhalb 5°')
        ok+=d<=5
        if (d>5)!=f['fehler_erwartet']:
            raise SystemExit('Unerwartete Klasse')
    print(ok,'innerhalb von 5° aus',len(fotos))
    if ok<20: raise SystemExit('Weniger als 20 Treffer')
