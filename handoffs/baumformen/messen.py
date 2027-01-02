"""Schwarze Projektionen, getrennte Saaten, keine Klassen aus Metadaten."""
import json
from pathlib import Path
import cv2
import numpy as np
from baum import ARTEN,baum

cv2.setNumThreads(1)


def bild(net,h,richtung=0):
    p = net['punkte']
    bild = np.zeros((h,4*h),np.uint8)
    if 'maske' in net:
        breite = round((h-1)*np.ptp(p[:,0])/net['hoehe'])+1
        x = round(2*h+(h-1)*p[:,0].min()/net['hoehe'])
        bild[:,x:x+breite] = cv2.resize(net['maske'].astype('uint8'),(breite,h),
                                         interpolation=cv2.INTER_NEAREST)
    else:
        xy = np.rint(p[:,[richtung,2]]*[(h-1)/net['hoehe'],-(h-1)/net['hoehe']]
                     +[2*h,h-1]).astype('int32')
        if xy[:,0].min()<0 or xy[:,0].max()>=4*h:
            raise ValueError('Bildrand')
        for tri in xy[net['flaechen']]:
            cv2.fillConvexPoly(bild,tri,1)
    return bild


def rand(b):
    return b-cv2.erode(b,np.ones((3,3),np.uint8),borderType=cv2.BORDER_CONSTANT,borderValue=0)


def sprung(a,b):
    a,b = rand(a),rand(b)
    def dist(x,y):
        return float(cv2.distanceTransform(1-x,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)[y>0].max())
    return max(dist(a,b),dist(b,a))


def kontur(net,richtung=0):
    b = bild(net,64,richtung)
    return b.ravel()


def nachbar(lernen,test):
    a,b = np.array(lernen,'f4'),np.array(test,'f4')
    dist = b.sum(1)[:,None]+a.sum(1)-2*(b@a.T)
    return np.argmin(dist,axis=1)//18


def vergleich():
    lernen,vorne,seite,wechsel,formen = [],[],[],[],[]
    speicher = 0
    for i,art in enumerate(ARTEN):
        for alter in range(3):
            for seed in range(6):
                lernen.append(kontur(baum(i,alter,seed)))
                nets = [baum(i,alter,seed+100,stufe) for stufe in range(4)]
                vorne.append(kontur(nets[0]))
                seite.append(kontur(nets[0],1))
                formen.append([len(net['flaechen']) for net in nets])
                speicher += sum(v.nbytes for net in nets for v in net.values()
                                if isinstance(v,np.ndarray))+4*4*4
                for richtung in (0,1):
                    wechsel.append([sprung(bild(nets[k],h,richtung),bild(nets[k+1],h,richtung))
                                    for k,h in enumerate((160,48,16))])
    erwartet = np.arange(360)//18
    w = np.array(wechsel)
    budget = [100,1000,20000,28900]
    counts = np.array(formen)
    dreiecke = sum(int(counts[np.arange(n)%360,k].sum()) for k,n in enumerate(budget))
    def wert(daten):
        treffer = nachbar(lernen,daten)==erwartet
        return dict(richtig=int(treffer.sum()),je_art=treffer.reshape(20,18).sum(1).tolist())
    return dict(front=wert(vorne),seite=wert(seite),wechsel_max_px=w.max(0).tolist(),
                wechsel_bis_1px=(w<=1).sum(0).tolist(),wechsel_pro_grenze=len(w),
                maximum=counts.max(0).tolist(),dreiecke=dreiecke,modelle_byte=speicher,
                gesamt_byte=speicher+50000*32,budget=budget)


def umrisse():
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000">',
           '<rect width="1000" height="1000" fill="#faf8ef"/>',
           '<g fill="#183933" font-family="sans-serif" text-anchor="middle">',
           '<text x="500" y="46" font-size="26">Zwanzig Baumformen · Sommer</text>']
    for i,b in enumerate(ARTEN):
        a = bild(baum(i,1,100),220)
        contours,_ = cv2.findContours(a,cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
        x,y,w,h = cv2.boundingRect(a)
        scale = min(170/w,159/h)
        cx,cy = 100+i%5*200,232+i//5*229
        lines = []
        for c in contours:
            pts = cv2.approxPolyDP(c,.72,True).reshape(-1,2)
            if len(pts)>=3:
                lines.append('M'+' '.join(f'{u},{v}' for u,v in pts)+'Z')
        svg.append(f'<path fill="none" stroke="#183933" stroke-width="1.7" '
                   f'transform="translate({cx} {cy}) scale({scale:.4f}) translate({-x-w/2} {-h})" '
                   f'd="{"".join(lines)}"/>')
        svg.append(f'<text x="{cx}" y="{cy+28}" font-size="16">{b["name"]}</text>')
    Path('umrisse.svg').write_text('\n'.join(svg+['</g></svg>']),encoding='utf8')


if __name__=='__main__':
    umrisse()
    messung = vergleich()
    print(messung)
    Path('werte.json').write_text(json.dumps(messung,indent=2)+'\n')
