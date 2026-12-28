"""Lokale Prüfung. Nur --geo braucht die drei Originalarchive und GIS-Module."""
from collections import defaultdict
from pathlib import Path
import hashlib
import json
import sys


def kosten(a,u):
    # Eingabeflächen sind auf 0,001 km² gerundet. Je Paket auf ganze Byte aufrunden.
    return (660*round(a*1000)+1050*round(u*1000)+999)//1000


def pruefe(d):
    p=d['pakete']
    if not 1<=len(p)<=200 or len({r['name'] for r in p})!=len(p):
        raise SystemExit('Paketanzahl oder Namen')
    rects=defaultdict(list)
    for i,r in enumerate(p,1):
        a,u=r['km2'],r['besiedelt_km2']
        if r['nr']!=i or not r['gebiete'] or not 0<=u<=a or a<=0:
            raise SystemExit('Fläche oder Schlüssel '+str(i))
        if r['byte']>1_000_000_000:
            raise SystemExit('Paket über 1 GB: '+r['name'])
        if r['byte']!=kosten(a,u):
            raise SystemExit('Kosten '+str(i))
        for c,*b in r['gebiete']:
            west,sued,ost,nord=b or [-180,-90,180,90]
            if not (-180<=west<ost<=180 and -90<=sued<nord<=90):
                raise SystemExit('Grenzen '+c)
            rects[c].append((west,sued,ost,nord))
    if len(rects)!=258 or set(rects)!=set(d['einheiten']):
        raise SystemExit('Gebiet fehlt')
    for c,boxes in rects.items():
        # Jede durch Schnittkanten definierte offene Zelle muss genau einmal vorkommen.
        xs=sorted({-180,180}|{x for b in boxes for x in b[::2]})
        ys=sorted({-90,90}|{y for b in boxes for y in b[1::2]})
        for x1,x2 in zip(xs,xs[1:]):
            for y1,y2 in zip(ys,ys[1:]):
                x,y=(x1+x2)/2,(y1+y2)/2
                if sum(l<=x<r and s<=y<t for l,s,r,t in boxes)!=1:
                    raise SystemExit('Lücke oder Überschneidung in '+c)
    if abs(sum(r['km2'] for r in p)-sum(a for _,a in d['einheiten'].values()))>.25:
        raise SystemExit('Flächensumme')
    total=sum(r['byte'] for r in p)
    if total>200_000_000_000:
        raise SystemExit('Summe über 200 GB')
    print(len(p),'Pakete,',total,'Byte, Maximum',max(r['byte'] for r in p),
          'Byte, unter 300 MB',sum(r['byte']<300_000_000 for r in p))
    print('Bei 10 % Zuschlag über 1 GB:',[r['name'] for r in p if r['byte']*11>10**10])


def geo(d,path):
    import shapefile
    import pyproj
    import numpy as np
    import shapely as sh
    from affine import Affine
    from rasterio.features import rasterize
    files=[]
    for src in d['quellen']:
        f=path/src['url'].split('/')[-1]
        if f.stat().st_size!=src['byte'] or hashlib.sha256(f.read_bytes()).hexdigest()!=src['sha256']:
            raise SystemExit('Archiv abweichend: '+f.name)
        files.append(shapefile.Reader(str(f),encodingErrors='replace'))
    proj=pyproj.Transformer.from_crs(4326,'+proj=cea +lat_ts=30 +ellps=WGS84 +units=m +type=crs',always_xy=True)
    g={v.record.ADM0_A3:sh.make_valid(sh.geometry.shape(v.shape.__geo_interface__)) for v in files[0].iterShapeRecords()}
    if set(g)!=set(d['einheiten']):
        raise SystemExit('Länderschlüssel')
    pg={c:sh.transform(v,proj.transform,interleaved=False) for c,v in g.items()}
    for c,v in pg.items():
        if abs(v.area/1e6-d['einheiten'][c][1])>.001:
            raise SystemExit('Quellfläche '+c)
    grid=dict(out_shape=(3600,7200),transform=Affine(.05,0,-180,0,-.05,90))
    idx=rasterize([(f,i+1) for i,f in enumerate(g.values())],dtype='uint16',**grid)
    mask=rasterize((s.__geo_interface__ for f in files[1:] for s in f.iterShapes()),all_touched=True,dtype='uint8',**grid)
    yy,xx=np.where((mask>0)&(idx>0))
    ys=90-(yy+.5)/20
    xs=(xx+.5)/20-180
    geod=pyproj.Geod(ellps='WGS84')
    w=np.array([abs(geod.geometry_area_perimeter(sh.box(0,89.95-i*.05,.05,90-i*.05))[0])/1e6 for i in range(3600)])
    cells={}
    for i,c in enumerate(g):
        ix=idx[yy,xx]==i+1
        cells[c]=(xs[ix],ys[ix],w[yy[ix]])
    for r in d['pakete']:
        a=u=0
        for c,*box in r['gebiete']:
            l,s,h,t=box or [-180,-90,180,90]
            part=sh.clip_by_rect(pg[c],*proj.transform(l,s),*proj.transform(h,t)).area/1e6
            x,y,z=cells[c]
            a+=part
            u+=min(part,z[(x>=l)&(x<h)&(y>=s)&(y<t)].sum())
        if abs(r['km2']-a)>.001 or abs(r['besiedelt_km2']-u)>.001:
            raise SystemExit(f"GIS {r['name']} {a:.3f} {u:.3f} vs {r['km2']} {r['besiedelt_km2']}")
    print('Alle Flächen neu berechnet.')


if __name__=='__main__':
    data=json.loads(Path(__file__).with_name('daten.json').read_text())
    if '--negativ' in sys.argv:
        data['pakete'][0]['byte']=1_000_000_001
    if '--luecke' in sys.argv:
        data['pakete'][0]['gebiete'][0][1:]=[-180,-90,179,90]
    pruefe(data)
    if '--geo' in sys.argv:
        geo(data,Path(sys.argv[sys.argv.index('--geo')+1]))
