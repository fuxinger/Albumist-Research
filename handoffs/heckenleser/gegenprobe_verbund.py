"""Gegenprobe (Claude): Hecken, die um ganze Gaerten laufen und zusammenhaengen. Aufruf in diesem Ordner: python gegenprobe_verbund.py"""
import numpy as np, cv2 as cv
from shapely.geometry import Polygon
from lesen import lesen
N=300; S=N*.2
def szene(art,seed):
    r=np.random.default_rng(seed); U=r.uniform; w=U(0,2*np.pi); R=np.array([[np.cos(w),-np.sin(w)],[np.sin(w),np.cos(w)]]); m=np.array([S/2,S/2])
    xx=(np.arange(N)+.5)*.2; X,Y=np.meshgrid(xx,S-xx); uv=(np.stack([X,Y],-1)-m)@R; u,v=uv[...,0],uv[...,1]
    z=np.zeros((N,N)); rgb=np.zeros((N,N,3),'f')+[104,138,63]; B=U(.8,1.4); H=U(1.2,2.2); haus=[]; wahr=[]
    def strecke(a,b):
        a,b=np.array(a,float),np.array(b,float); L=np.hypot(*(b-a)); d=(b-a)/L; t=(u-a[0])*d[0]+(v-a[1])*d[1]; q=-(u-a[0])*d[1]+(v-a[1])*d[0]
        k=(np.abs(q)<B/2)&(t>-B/2)&(t<L+B/2); z[k]=np.maximum(z[k],H+.06*np.cos(2*t[k])); rgb[k]=(65,100,52); wahr.append(dict(P=np.array([a@R.T+m,b@R.T+m]),b=B,h=H))
    def hausbau(a,b,c,d):
        k=(u>a)&(u<b)&(v>c)&(v<d); z[k]=6.5; rgb[k]=(144,88,60); haus.append(Polygon([np.array(p)@R.T+m for p in ((a,c),(b,c),(b,d),(a,d))]))
    def ring(x,y,b,h,tor=True):
        if tor: strecke((x,y),(x+b*.4,y)); strecke((x+b*.4+2,y),(x+b,y))
        else: strecke((x,y),(x+b,y))
        strecke((x+b,y),(x+b,y+h)); strecke((x+b,y+h),(x,y+h)); strecke((x,y+h),(x,y))
    if art=='U-Form': strecke((-9,8),(-9,-8)); strecke((-9,-8),(9,-8)); strecke((9,-8),(9,8)); hausbau(-4,4,-1,7)
    elif art=='Ring mit Tor': ring(-11,-9,22,18); hausbau(-5,4,-4,4)
    elif art=='T-Stoss': strecke((-12,0),(12,0)); strecke((1,0),(1,13))
    elif art=='Vier Gaerten':
        strecke((-18,0),(18,0)); strecke((0,-16),(0,16)); strecke((-18,-16),(-18,16)); strecke((18,-16),(18,16)); [hausbau(a,a+8,c,c+7) for a,c in ((-13,4),(5,4),(-13,-11),(5,-11))]
    elif art=='Bogen':
        w_=np.linspace(-1.1,1.1,12); P=np.c_[14*np.sin(w_),14*np.cos(w_)-8]; [strecke(a,b) for a,b in zip(P[:-1],P[1:])]
    elif art=='Gerade': strecke((-12,0),(12,0))
    o=cv.GaussianBlur(z,(9,9),U(.84,1.22)); rgb=np.clip(cv.GaussianBlur(rgb,(5,5),.72)+r.normal(0,9,rgb.shape),0,255).astype('B')
    return (600+o+r.normal(0,.07,z.shape)).astype('f'),(600+r.normal(0,.045,(N//5,N//5))).astype('f'),haus,rgb,wahr
def laenge(Z): return sum(np.hypot(*np.diff(np.asarray(z['P'])[:,:2],axis=0).T).sum() for z in Z)
for art in ('Gerade','U-Form','Ring mit Tor','T-Stoss','Vier Gaerten','Bogen'):
    e=g=t=0.
    for s in range(20):
        dom,dgm,h,rgb,wahr=szene(art,700+s); Z=lesen(dom,dgm,h,rgb,0,S)
        # eigene Zuordnung: alle 10 cm ein Punkt auf der wahren Linie, gefunden wenn eine gemeldete Linie naeher als 60 cm ist
        import shapely
        L=[shapely.LineString(np.asarray(q['P'])[:,:2]) for q in Z]; W=[shapely.LineString(q['P']) for q in wahr]
        for l in W:
            p=shapely.line_interpolate_point(l,np.arange(.05,l.length,.1)); e+=len(p)*.1
            if L: t+=.1*(np.min([shapely.distance(p,x) for x in L],0)<.6).sum()
        g+=sum(x.length for x in L)
    print(f'{art:14s} echt {e:6.0f} m, gemeldet {g:6.0f} m, gefunden {100*t/e:5.1f} %')
