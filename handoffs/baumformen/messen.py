"""Nur JSON-Eingaben. Keine Bilder und kein Netz erforderlich."""
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
H = np.linspace(0, 1, 32)
SEED = 6002
KENN = ('breite_hoehe', 'kronenbeginn', 'schwerpunkt')


def lesen(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8'))


def speichern(name, daten):
    with (ROOT / name).open('w', encoding='utf-8') as datei:
        datei.write('[\n' + ',\n'.join(json.dumps(a, ensure_ascii=False, allow_nan=False)
                                        for a in daten) + '\n]\n')


def vektor(beginn, breiten, verh):
    # Zehn Mitten, Null am Ansatz und an der Spitze. Keine Stammfläche.
    y = beginn + (1-beginn)*(np.arange(10)+.5)/10
    r = np.interp(H, np.r_[beginn,y,1], np.r_[0,breiten,0], left=0)
    r /= r.max()
    return np.r_[r,verh,beginn,np.average(H,weights=r)]


def foto(d):
    hoehe = d['boden']-d['oben']
    start = (d['boden']-d['ansatz'])/hoehe
    return vektor(start, d['breiten'][::-1], max(d['breiten'])/hoehe)


def schaetzung(a):
    s = np.array(list(map(int,a['profil'])))
    return vektor(a['ansatz']/100, np.interp((np.arange(10)+.5)/10,
                  np.linspace(0,1,len(s)),s), np.mean(a['breite'])/np.mean(a['hoehe']))


def teilen(ds, nr, stand):
    ds = sorted(ds, key=lambda x:x['id'])
    rng = np.random.default_rng([SEED,nr,int(stand=='wald')])
    rng.shuffle(ds)
    k = (len(ds)+1)//2
    return ds[:k],ds[k:]


def gruppe(a, ds, stand):
    ds = [x for x in ds if x['art']==a['art'] and x['stand']==stand]
    lern,test = teilen(ds,a['nummer'],stand)
    daten = dict(n=len(ds),lernen=[x['id'] for x in lern],pruefen=[x['id'] for x in test],
                 quelle='messungen.json' if ds else a['quelle'],
                 lizenz=sorted({d['lizenz'] for d in ds}) or ['eigene Schätzung'],
                 status='gemessen' if len(ds)>=10 else 'geschätzt')
    if lern:
        p,m,q = np.quantile([foto(x) for x in lern],[.1,.5,.9],axis=0)
        daten['fotomedian'] = m.round(6).tolist()
    v = m if len(ds)>=10 else schaetzung(a)
    daten['median' if len(ds)>=10 else 'schaetzung'] = v[:32].round(6).tolist()
    daten.update(zip(KENN, v[32:].round(6).tolist()))
    for key in ['p10','p90']:
        daten[key] = None
    if len(ds)>=10:
        daten['p10'],daten['p90'] = (x[:32].round(6).tolist() for x in (p,q))
        daten['kennspanne'] = np.stack([p[32:],q[32:]]).round(6).tolist()
    return daten


def radius(g):
    return np.array(g.get('median',g.get('schaetzung')))


def auswerten(arten, ds):
    ds = {x['id']:x for x in ds}
    ergebnis = []
    for stand in ['frei','wald']:
        modelle = np.array([radius(a[stand]) for a in arten])
        for a in arten:
            g = a[stand]
            if not g['pruefen']:
                continue
            v = np.stack([foto(ds[i]) for i in g['pruefen']])
            abstand = np.abs(v[:,None,:32]-modelle).mean(axis=-1)
            prognose = [arten[i]['nummer'] for i in abstand.argmin(axis=1)]
            lo,hi = np.quantile(v[:,32:],[.1,.9],axis=0)
            wert = np.array([g[k] for k in KENN])
            mae = float(np.abs(v[:,:32]-radius(g)).mean())
            ergebnis.append(dict(name=a['name'],stand=stand,n=len(v),status=g['status'],
                       mae=round(mae,6),profil_ok=mae<=.08,
                       pruefspanne=[lo.round(6).tolist(),hi.round(6).tolist()],
                       innerhalb=((lo<=wert)&(wert<=hi)).tolist(),prognosen=prognose,
                       treffer=prognose.count(a['nummer'])))
    return ergebnis


def tafel(arten):
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="1310" viewBox="0 0 1160 1310">',
         '<rect width="1160" height="1310" fill="#f7f5ef"/>',
         '<g font-family="sans-serif" fill="#142f33">',
         '<text x="32" y="52" font-size="32" font-weight="bold">Kronen im Freistand</text>',
         '<text x="32" y="85" font-size="18">Grün · Fotomedian und P10–P90 der Lernhälfte     /     Ocker gestrichelt · Schätzung     /     n · alle Fotos</text>']
    for i,a in enumerate(arten):
        g = a['frei']
        x,y = 38+i%5*222,125+i//5*285
        scale = min(188,178/g['breite_hoehe'])
        r = scale*g['breite_hoehe']/2
        def punkte(v,zeichen):
            return [f'{95+zeichen*r*b:.2f},{205-scale*h:.2f}' for h,b in zip(H,v)]
        s.append(f'<g transform="translate({x} {y})"><text font-size="19" font-weight="bold">{a["name"]}</text>')
        s.append('<path d="M0 205H190" stroke="#adbbb4"/>')
        s.append(f'<path d="M95 205v{-scale*g["kronenbeginn"]:.2f}" stroke="#937858" stroke-width="2"/>')
        for seite in [-1,1]:
            if g['p10'] is not None:
                band = punkte(g['p90'],seite)+punkte(g['p10'],seite)[::-1]
                s.append('<polygon fill="#82c7b1" points="'+' '.join(band)+'"/>')
        linie = punkte(radius(g),1)+punkte(radius(g),-1)[::-1]
        stil = 'stroke="#085850"' if 'median' in g else 'stroke="#985321" stroke-dasharray="5 3"'
        s.append(f'<polyline fill="none" stroke-width="2.1" {stil} points="{" ".join(linie)}"/>')
        s.append(f'<text y="230" font-size="16">{g["status"]} · n = {g["n"]}</text>')
        s.append(f'<text y="251" font-size="15">Breite/Höhe {g["breite_hoehe"]:.2f}</text></g>')
    s.append('<text x="32" y="1280" font-size="16">Je Baum eigener Maßstab. Ansicht symmetrisiert. Wald separat in profile.json, bislang nur Einzelbelege.</text></g></svg>')
    return '\n'.join(s)+'\n'


def bauen():
    ds = lesen('messungen.json')
    arten = []
    for a in lesen('baeume.json')['arten']:
        d = {k:a[k] for k in ('nummer','form','art','name','quelle')}
        for stand in ['frei','wald']:
            d[stand] = gruppe(a,ds,stand)
        arten.append(d)
    speichern('profile.json',arten)
    speichern('werte.json',auswerten(arten,ds))
    (ROOT / 'umrisse.svg').write_text(tafel(arten),encoding='utf-8')


if __name__ == '__main__':
    bauen()
