"""Liegt jeder Punkt der Fotos wirklich am sichtbaren Horizont? Gerechnet mit Copernicus GLO-30 (nicht mit Mapzen). Braucht rasterio und Netz, rund eine Minute."""
import json, math, numpy as np, rasterio, os, concurrent.futures as cf
from pathlib import Path
from rasterio.windows import Window
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_MAX_RETRY='4',GDAL_HTTP_RETRY_DELAY='1',GDAL_CACHEMAX='512')
R=6371000.0
D=lambda x:(x+180)%360-180
d=json.load(open(Path(__file__).parents[1]/'blick'/'daten.json'))
def dest(lat,lon,az,s):
    la=math.radians(lat);a=math.radians(az);q=s/R
    l2=np.arcsin(np.sin(la)*np.cos(q)+np.cos(la)*np.sin(q)*math.cos(a))
    o2=math.radians(lon)+np.arctan2(math.sin(a)*np.sin(q)*np.cos(la),np.cos(q)-np.sin(la)*np.sin(l2))
    return np.degrees(l2),np.degrees(o2)
cache={}
def tile(la,lo):
    k=(la,lo)
    if k in cache: return cache[k]
    ns=('N%02d'%la) if la>=0 else 'S%02d'%-la; ew=('E%03d'%lo) if lo>=0 else 'W%03d'%-lo
    n=f'Copernicus_DSM_COG_10_{ns}_00_{ew}_00_DEM'
    try:
        with rasterio.open(f'/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/{n}/{n}.tif') as r: a=r.read(1); t=r.transform
        cache[k]=(a,t)
    except Exception as e: cache[k]=None
    return cache[k]
def height(la,lo):
    out=np.zeros(la.shape,'f4')
    I=np.floor(la).astype(int);J=np.floor(lo).astype(int)
    for k in set(zip(I.tolist(),J.tolist())):
        m=(I==k[0])&(J==k[1]); t=tile(*k)
        if t is None: continue
        a,tr=t; c=(lo[m]-tr.c)/tr.a-.5; r=(la[m]-tr.f)/tr.e-.5
        c0=np.clip(np.floor(c).astype(int),0,a.shape[1]-2); r0=np.clip(np.floor(r).astype(int),0,a.shape[0]-2); fc=np.clip(c-c0,0,1); fr=np.clip(r-r0,0,1)
        out[m]=(a[r0,c0]*(1-fc)+a[r0,c0+1]*fc)*(1-fr)+(a[r0+1,c0]*(1-fc)+a[r0+1,c0+1]*fc)*fr
    return out
def bear(a,b):
    la,lo,lb,lp=map(math.radians,(*a,*b)); return math.degrees(math.atan2(math.sin(lp-lo)*math.cos(lb),math.cos(la)*math.sin(lb)-math.sin(la)*math.cos(lb)*math.cos(lp-lo)))%360
def km(a,b):
    la,lo,lb,lp=map(math.radians,(*a,*b)); return 2*R*math.asin(math.sqrt(math.sin((lb-la)/2)**2+math.cos(la)*math.cos(lb)*math.sin((lp-lo)/2)**2))/1000
def one(f):
    cam=f['kamera']; ground=float(height(np.array([cam[0]]),np.array([cam[1]]))[0]); hc=f['hoehe_m'] if isinstance(f['hoehe_m'],(int,float)) else ground
    s=np.concatenate([np.arange(60,20000,25),np.arange(20000,160000,60)]).astype('f8')
    rows=[]
    eye=max(hc,ground+1.6) if abs(hc-ground)<60 else hc
    def prof(az):
        la,lo=dest(cam[0],cam[1],az,s); h=height(la,lo); e=(h-eye-s*s/(2*R)*.87)/s; return e,h
    for p in f['punkte']:
        az=bear(cam,p['lat_lon']); dist=km(cam,p['lat_lon'])*1000
        best=None
        for o in (-.15,0,.15):
            e,h=prof(az+o); i=int(np.argmax(e)); j=np.abs(s-dist)<=max(150,dist*.012); ep=float(e[j].max()) if j.any() else float('nan')
            c=(math.degrees(math.atan(e[i])-math.atan(ep)),s[i]/1000,ep,float(h[j].max()) if j.any() else 0)
            if best is None or c[0]<best[0]: best=c
        rows.append((p['merkmal'],dist/1000,best))
    # vertical: tan(el) against y, roll 0, one free pitch: spread of residual in degrees
    w,h=f['pixel']; bf=f['breite_durch_f']; v=[math.degrees(math.atan(r[2][2])+math.atan((p['xy_prozent'][1]/100-.5)*bf*h/w)) for r,p in zip(rows,f['punkte'])]
    return f,ground,eye,rows,max(v)-min(v)
# seitlich oder oben beschnittene Bilder: Breite durch Brennweite aus dem vollen Sensorbild
BF={12:.9227,25:1.3313,27:2.6625,63:1.1133}
def lauf(f):
    f=dict(f); f['breite_durch_f']=BF.get(f['id'],f['breite_durch_f']); r=one(f)
    az=[D(bear(f['kamera'],p['lat_lon'])-math.degrees(math.atan((p['xy_prozent'][0]/100-.5)*f['breite_durch_f']))-f['heading']) for p in f['punkte']]
    return f['id'],f['motiv'],sorted(az)[1],max(az)-min(az),max(x[2][0] for x in r[3]),r[4]
if __name__=='__main__':
    print('Foto|Motiv|Richtung gegen Angabe|Streuung|verdeckt|Rest der Höhen im Bild, alles in Grad')
    with cf.ThreadPoolExecutor(4) as ex:
        for x in ex.map(lauf,d['fotos']): print('%d|%s|%+.1f|%.1f|%.2f|%.1f'%x,flush=True)
