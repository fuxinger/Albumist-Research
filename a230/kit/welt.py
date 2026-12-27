# Umland und Nahfarbe je Reise fuer Fluege durch das Buch. Gleiche Quellen und Lage wie die Seite (relief.py, daten.py).
#   <n>-wh.bin  Hoehen 1241x901 float16, Raster 6 Buchpunkte (±3720 x ±2700), Seitenmasse eingerechnet
#   <n>-wc.jpg  Farben 3720x2700 ueber dieselbe Flaeche (0,5 px je Punkt)    <n>-c3.jpg Farben der Seite 3720x2700 (3 px je Punkt)
import sys,numpy as np,math; sys.path.insert(0,'/tmp/h/kit')
import relief as R, daten as D
from PIL import Image
def metres(sh,xs,ys):
    lv=R.level(sh); across=256<<lv; px=(sh.mx+xs/sh.scale)*across-.5; py=(sh.my+ys/sh.scale)*across-.5
    left=int(math.floor(px[0]))-1; top=int(math.floor(py[0]))-1; wide=int(math.floor(px[-1]))+3-left; tall=int(math.floor(py[-1]))+3-top; land=np.zeros((tall,wide),np.float32)
    for ty in range(top>>8,((top+tall-1)>>8)+1):
        for tx in range(left>>8,((left+wide-1)>>8)+1):
            p=R.picture(lv,tx,ty)
            if p is None: continue
            r0,r1=max(ty*256,top),min((ty+1)*256,top+tall); c0,c1=max(tx*256,left),min((tx+1)*256,left+wide); v=p[r0-ty*256:r1-ty*256,c0-tx*256:c1-tx*256].astype(np.float32)/255; land[r0-top:r1-top,c0-left:c1-left]=v*v*8500
    cx,wx=R.bw(px); cy,wy=R.bw(py); cx-=left; cy-=top; a=sum(land[:,np.clip(cx+k,0,wide-1)]*wx[:,k] for k in range(4)); return sum(a[np.clip(cy+k,0,tall-1)]*wy[:,k][:,None] for k in range(4)).astype(np.float32)
def mass(sh):
    m=metres(sh,(np.arange(621)-310)*2.,(np.arange(451)-225)*2.); s=np.sort(m.ravel()[::7][m.ravel()[::7]>1]); al=m.size//7; sea=len(s)<al*97//100; ground=0 if sea else s[len(s)//50]; top=s[len(s)*98//100]
    rng=max(top-ground,1); high=54+34*min(max((rng-900)/1700,0),1); return ground,min(high/rng,17*min(1/sh.mpp(),322/14000))
class Gross:   # ein groesseres Blatt um dieselbe Mitte: so rechnet daten.farbe das Umland
    def __init__(s,sh,f): s.mx,s.my,s.f=sh.mx,sh.my,f; s.scale=sh.scale/f
    def mpp(s): return R.metres_at(s.my)/s.scale
def farbe(sh,h,m,seed,lat,herbst,E,f):
    """wie daten.farbe, aber in E Bildpunkten je Seitenpunkt und f-fach grosser Flaeche"""
    import inspect,re; q=inspect.getsource(D.farbe); W,H=round(1240*f*E),round(900*f*E)
    q=q.replace('W,H=1860,1350; E=1.5',f'W,H={W},{H}; E={E}').replace('noise(W,H,z,seed+k)',f'noise(W,H,max(2,int(round(z*{E/1.5}))),seed+k)').replace('hh,mm,licht=up(h)','hh,mm,licht=up(h)')
    ns=dict(D.__dict__); exec(q,ns); return ns['farbe'](Gross(sh,f) if f!=1 else sh,h,m,seed,lat,herbst)
def mach(n):
    r=D.REISEN[n]; sh=R.Sheet([o[1:] for o in r['orte']],D.ROOM); seed=sum(map(ord,n)); g,t=mass(sh); lat=r['orte'][0][1]
    xs,ys=(np.arange(1241)-620)*6.,(np.arange(901)-450)*6.; m=metres(sh,xs,ys); h=np.maximum(m-g,0)*t; h[m<1]=0; h.astype('<f2').tofile(f'tex/{n}-wh.bin')
    c,_=farbe(sh,h,m,seed,lat,r.get('herbst',0),.5,6); Image.fromarray((c*255).astype(np.uint8)).save(f'tex/{n}-wc.jpg',quality=90); print(n,'Umland',flush=True)
    hs=np.fromfile(f'tex/{n}-h.bin','<f4').reshape(451,621); ms=metres(sh,(np.arange(621)-310)*2.,(np.arange(451)-225)*2.)
    c,_=farbe(sh,hs,ms,seed,lat,r.get('herbst',0),3.0,1); Image.fromarray((c*255).astype(np.uint8)).save(f'tex/{n}-c3.jpg',quality=90); print(n,'nah',flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]: mach(n)
