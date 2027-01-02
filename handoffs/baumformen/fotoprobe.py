"""Nur lokale, vorab freigestellte Seitenansichten, keine Bildübertragung."""
from pathlib import Path
import csv
import hashlib
import sys
import numpy as np
from PIL import Image
from baum import ARTEN,baum
from messen import bild


def masse(maske,ansatz):
    y,x = np.nonzero(maske)
    if len(y)==0 or not 0<=ansatz<1:
        raise ValueError('Maske oder Ansatz')
    h = np.ptp(y)+1
    return np.array([(np.ptp(x)+1)/h,ansatz,(y.max()-y.mean()+.5)/h])


def vergleich(datei):
    daten = [[] for _ in ARTEN]
    bekannt = set()
    with Path(datei).open(encoding='utf8') as f:
        for row in csv.DictReader(f):
            if row['lizenz'] not in {'CC0','PD','CC BY'} or not all(
                    row[k].strip() for k in ('quelle','urheber','lizenzlink','baum_id')):
                raise ValueError('Belege unvollständig')
            i = [a['art'] for a in ARTEN].index(row['art'])
            pfad = Path(datei).parent/row['maske']
            maske = np.asarray(Image.open(pfad).convert('L'))>127
            keys = {('id',row['baum_id']),('url',row['quelle']),
                    ('maske',hashlib.sha256(maske.tobytes()).hexdigest())}
            if bekannt & keys:
                raise ValueError('Doppelter Beleg')
            bekannt.update(keys)
            daten[i].append(masse(maske,float(row['ansatz'])))
    ok = 0
    for i,gruppe in enumerate(daten):
        if len(gruppe)<10:
            print(ARTEN[i]['name'],'offen',len(gruppe))
            continue
        modelle = []
        for v in range(6):
            b = baum(i,1,100+v)
            # Stamm und Holz vor den Blättern. Erste Krone nach 80 Stammpunkten.
            z = b['punkte'][80:,2] if i in (16,17) else b['punkte'][80:80+31*32,2]
            modelle.append(masse(bild(b,256),float(z.min()/b['hoehe'])))
        mitte = np.median(modelle,axis=0)
        unten,oben = np.min(gruppe,0),np.max(gruppe,0)
        passt = bool(np.all((unten<=mitte)&(mitte<=oben)))
        ok += passt
        print(ARTEN[i]['name'],len(gruppe),unten,mitte,oben,passt)
    print(ok,'von 20 belegt')


if __name__=='__main__':
    vergleich(sys.argv[1])
