"""Kompakte Instanz- und Geometriedaten, genau eine Jahreszeit."""
import numpy as np
from baum import baum, stufen

SATZ = np.dtype([('ort','<f4',3),('winkel','<f4'),('faktor','<f4',2),
                 ('modell','<u4'),('phase','<f4')])
FELDER = ('punkte','flaechen','farben','wind','maske')


def wald(saat=1,monat=7,anzahl=(100,1000,20000,28900)):
    """Beispielbestand. Instanzmodell = 4*(18*Art + 6*Alter + Variante) + Stufe."""
    rng = np.random.default_rng(saat)
    bank = []
    for i in range(360):
        for stufe in range(4):
            b = baum(i//18,i%18//6,100+i%6,stufe,monat)
            daten = {k:b[k] for k in FELDER if k in b}
            daten['licht_mass'] = np.array([b['innen_dunkel'],b['sonne'],b['hoehe'],b['radius']],'f4')
            bank.append(daten)
    instanz = np.empty(sum(anzahl),dtype=SATZ)
    n = len(instanz)
    instanz['ort'] = np.column_stack((rng.uniform(0,2000,(n,2)),np.zeros(n)))
    instanz['winkel'] = rng.uniform(0,2*np.pi,n)
    instanz['phase'] = rng.uniform(0,2*np.pi,n)
    instanz['faktor'] = rng.uniform(.96,1.04,(n,2))
    instanz['modell'] = np.concatenate([4*(np.arange(zahl)%360)+s for s,zahl in enumerate(anzahl)])
    return bank,instanz


def bilanz(bank,instanz):
    groesse = sum(v.nbytes for b in bank for v in b.values())+instanz.nbytes
    tris = np.array([len(b['flaechen']) for b in bank])
    return int(tris[instanz['modell']].sum()),groesse


def blende(pixel,masken):
    """Referenz für deckungsgleiche, bereits projizierte Alpha-Bilder [0,1]."""
    return sum(masken[i]*gewicht for i,gewicht in stufen(pixel))


if __name__=='__main__':
    print(bilanz(*wald()))
