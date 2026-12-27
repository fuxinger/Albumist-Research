# Daten je Reise fuer die 3D-Seite: Hoehen, Farben, Weg, Orte, Foto. Aufruf: daten.py [name …]
import sys,json,numpy as np,math; sys.path.insert(0,'/tmp/h/kit')
import relief as R
from PIL import Image,ImageOps,ImageFilter
F='/tmp/h/fotos/'
REISEN={
 'toskana':dict(name='Toskana',datum='September 2026',tage='9 Tage',foto='l/toskana-09',fx=.60,fy=.5,orte=[('Montepulciano',43.092,11.781),('Pienza',43.077,11.679),('Montalcino',43.058,11.490),('Siena',43.318,11.331),('San Gimignano',43.468,11.043),('Florenz',43.770,11.256)]),
 'dolomiten':dict(name='Dolomiten',datum='Juni 2026',tage='6 Tage',foto='m/dolomiten-20',fx=.62,fy=.5,orte=[('Pragser Wildsee',46.694,12.085),('Drei Zinnen',46.619,12.303),('Cortina',46.540,12.136),('Sellajoch',46.508,11.768),('Seiser Alm',46.540,11.617)]),
 'island':dict(name='Island',datum='August 2025',tage='11 Tage',foto='l/island-10',fx=.72,fy=.5,orte=[('Reykjavík',64.146,-21.942),('Seljalandsfoss',63.616,-19.989),('Skógafoss',63.532,-19.511),('Vík',63.419,-19.006),('Jökulsárlón',64.048,-16.179)]),
 'kopenhagen':dict(name='Kopenhagen',datum='April 2026',tage='4 Tage',foto='l/kopenhagen-01',fx=.66,fy=.5,orte=[('Nyhavn',55.680,12.590),('Roskilde',55.642,12.080),('Helsingør',56.039,12.614),('Malmö',55.605,13.004)]),
 'lissabon':dict(name='Lissabon',datum='Mai 2025',tage='5 Tage',foto='l/lissabon-04',fx=.5,fy=.5,orte=[('Alfama',38.712,-9.130),('Belém',38.692,-9.216),('Cascais',38.697,-9.421),('Sintra',38.797,-9.390)]),
 'kyoto':dict(name='Kyoto',herbst=.30,datum='November 2024',tage='12 Tage',foto='l/japan-13',fx=.5,fy=.5,orte=[('Kyoto',35.011,135.768),('Nara',34.685,135.805),('Osaka',34.694,135.502),('Kobe',34.690,135.195)]),
}
ROOM=(430.,300.,120.)   # Lage der Orte auf der Seite: vorn bleibt Papier frei
def glatt(p,n=40):
    p=np.array(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            a,b,c,d=q[i-1:i+3]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    o.append(p[-1]); return np.array(o)
def noise(w,h,z,seed):
    r=np.random.default_rng(seed).random((h//z+3,w//z+3)).astype(np.float32); return np.asarray(Image.fromarray(r).resize((w,h),Image.BICUBIC))
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def zellen(W,H,z,seed,yz=1.):
    """Zellmuster: Abstand und Richtung zur naechsten Mitte, Nummer der Zelle, Abstand zur zweiten."""
    rg=np.random.default_rng(seed); gw,gh=int(W/z)+3,int(H/(z*yz))+3; jx=rg.random((gh,gw)).astype(np.float32); jy=rg.random((gh,gw)).astype(np.float32)
    x=(np.arange(W,dtype=np.float32)/z)[None,:]; y=(np.arange(H,dtype=np.float32)/(z*yz))[:,None]; cx=np.floor(x).astype(int); cy=np.floor(y).astype(int)
    d1=np.full((H,W),9,np.float32); d2=d1.copy(); dx=np.zeros_like(d1); dy=dx.copy(); nr=np.zeros((H,W),np.int32)
    for j in(-1,0,1):
        for i in(-1,0,1):
            gx=np.clip(cx+i+1,0,gw-1); gy=np.clip(cy+j+1,0,gh-1); ax=gx-1+.12+.76*jx[gy,gx]-x; ay=gy-1+.12+.76*jy[gy,gx]-y; d=np.hypot(ax,ay)
            k=d<d1; d2=np.where(k,d1,np.minimum(d2,d)); dx=np.where(k,ax,dx); dy=np.where(k,ay,dy); nr=np.where(k,gy*gw+gx,nr); d1=np.where(k,d,d1)
    return d1,d2,dx,dy,nr,gw*gh
def himmelslicht(h,schritt=2.):
    """Wie viel Himmel ein Punkt sieht (weiche Schatten in den Taelern)."""
    H,W=h.shape; su=0
    for a in np.arange(12)/12*2*np.pi:
        t=np.zeros_like(h)
        for r in(1,2,3,5,8,12,18,26,38):
            i,j=int(round(np.cos(a)*r)),int(round(np.sin(a)*r)); q=h[np.clip(np.arange(H)+j,0,H-1)][:,np.clip(np.arange(W)+i,0,W-1)]; t=np.maximum(t,(q-h)/(np.hypot(i,j)*schritt))
        su=su+1/np.sqrt(1+t*t)-t/np.sqrt(1+t*t)*.35
    return np.clip(su/12,0,1)
def baumgrenze(lat): return float(np.interp(abs(lat),[0,30,46,52,58,64,70],[3900,3300,2050,1500,950,320,0]))
def farbe(sh,h,m,seed,lat,herbst=0.):
    W,H=1860,1350; E=1.5   # Bildpunkte je Seitenpunkt
    c,_=R.farbe(sh,W,H); c=np.clip(c/255,.004,1).astype(np.float32)
    up=lambda a:np.asarray(Image.fromarray(a.astype(np.float32)).resize((W,H),Image.BICUBIC))
    hh,mm,licht=up(h),up(m),up(himmelslicht(h)); steil=np.hypot(np.gradient(hh,axis=1),np.gradient(hh,axis=0))*E
    n=lambda z,k:noise(W,H,z,seed+k)
    n1,n2,n3,n4=n(4,1),n(14,2),n(46,3),n(130,4)
    l=(c*[.3,.6,.1]).sum(-1); ton=c/l[...,None]; bunt=ton.max(-1)-ton.min(-1)
    weiss=ss(.62,.86,l)*ss(.55,.20,bunt)                      # Eis und Schnee aus dem NASA-Bild
    # Wiese: Ton der Gegend, hell wie auf Papier gemalt
    g=np.clip(1+(ton-1)*1.10,.2,2.2); hell=.36+.60*np.clip(l,0,1)**.62; wiese=np.clip(g*hell[...,None],0,1)
    wz=np.array([.690,.730,.400],np.float32); wiese=wiese*.50+(wz*(.86+.36*l[...,None]))*.50*np.clip(.55+(ton[...,1:2]-.9)*1.8,.35,1.1)+wiese*(.50*(1-np.clip(.55+(ton[...,1:2]-.9)*1.8,.35,1.1)))
    wiese*=(1+.13*(n3-.5)+.10*(n2-.5)+.10*(n4-.5))[...,None]
    grenze=baumgrenze(lat); ueber=ss(grenze*.86,grenze*1.10+60,mm+(n2-.5)*260*min(1,grenze/900))
    # Felder in den flachen, offenen Lagen
    d1,d2,dx,dy,nr,an=zellen(W,H,40*E/1.5*1.15,seed+11,.72); rf=np.random.default_rng(seed+12).random((an,3)).astype(np.float32); f=rf[nr]
    flach=ss(.30,.10,steil+.05*(n2-.5))*(1-ueber)*(1-weiss); acker=flach*ss(.36,.48,f[...,2]+.40*(n4-.5))
    fa=np.array([[.86,.76,.46],[.70,.74,.40],[.60,.67,.34],[.80,.68,.44],[.68,.56,.40]],np.float32)[np.minimum((f[...,0]*5).astype(int),4)]
    wi=f[...,1]*np.pi; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); reihe=np.sin((xx*np.cos(wi)+yy*np.sin(wi))*1.25)*.035
    fa=fa*(1+reihe[...,None]+.05*(n1-.5)[...,None]); fa=fa*(.55+.45*np.clip(g,.6,1.4))
    land=wiese*(1-.82*acker[...,None])+fa*(.82*acker[...,None])
    rand=ss(.12,.02,d2-d1)*acker; land*=(1-.30*rand)[...,None]
    # Fels, Matten, Schnee nach echter Hoehe und Steilheit
    fels=np.clip(ss(.50,1.05,steil+.35*(n2-.5))*ss(grenze*.45,grenze*.95,mm)+ueber*ss(.22,.60,steil+.3*(n2-.5)),0,1)
    fz=np.array([.74,.70,.65],np.float32)*(.88+.22*n2+.16*(n1-.5))[...,None]; matte=np.array([.66,.68,.44],np.float32)*(.92+.2*n2)[...,None]
    if abs(lat)>58: matte=np.array([.52,.56,.36],np.float32)*(.86+.3*n2)[...,None]; fz=np.array([.50,.48,.47],np.float32)*(.85+.3*n2)[...,None]
    land=land*(1-ueber[...,None]*.75)+matte*(ueber[...,None]*.75); land=land*(1-fels[...,None])+fz*fels[...,None]
    schnee=np.clip(weiss+ss(grenze*1.30+350,grenze*1.30+800,mm+(n2-.5)*500+300*(licht-.7))*ss(1.15,.55,steil),0,1); land=land*(1-schnee[...,None])+np.array([.955,.970,.985],np.float32)*schnee[...,None]
    # Wald: einzelne Kronen, Licht von links oben
    d1,d2,dx,dy,nr,an=zellen(W,H,6.4*E/1.5*1.25,seed+21,.80); rb=np.random.default_rng(seed+22).random((an,3)).astype(np.float32)[nr]
    dunkel=ss(.40,.20,l+.06*(n3-.5)); hang=ss(.05,.34,steil); dicht=np.clip(-.12+.60*hang+.34*dunkel*(1-.5*acker)+1.15*(n3-.5)+.55*(n2-.5)+.5*(n4-.5)-.55*acker,0,1)*(1-ueber)*(1-fels)*(1-schnee)
    if abs(lat)>58: dicht*=.12
    da=(rb[...,0]<dicht)*ss(.62,.50,d1); kugel=np.clip(1-(d1/.60)**2,0,1); li=.60+.62*(dx*.55+dy*.62)+.34*kugel
    warm=abs(lat)<45; kr=np.array([[.46,.54,.24],[.36,.46,.20],[.54,.58,.28]] if warm else [[.26,.42,.24],[.21,.36,.22],[.36,.50,.25]],np.float32)[np.minimum((rb[...,1]*3).astype(int),2)]
    if herbst: rot=(rb[...,2]<herbst*(.35+1.3*ss(.35,.75,n4)))[...,None]; kr=np.where(rot,np.array([[.86,.42,.17],[.80,.29,.15],[.88,.62,.22]],np.float32)[np.minimum((rb[...,1]*3).astype(int),2)],kr)
    krone=np.clip(kr*li[...,None]*1.32,0,1); schatten=ss(1.0,.30,np.hypot(dx+.28,dy+.26))*(rb[...,0]<dicht)
    land=land*(1-.38*schatten[...,None]); land=land*(1-da[...,None])+krone*da[...,None]
    # Himmelslicht: Taeler tiefer und kuehler, Hoehen klar
    t=np.clip((licht-.34)/.52,0,1)**.9; land=land*(np.array([.50,.54,.64],np.float32)*(1-t[...,None])+np.array([1.05,1.035,1.0],np.float32)*t[...,None])
    # Meer: flach und hell am Ufer, tiefer draussen, eine feine Brandung
    from scipy import ndimage as nd
    see=1-ss(1.0,4.2,mm); s=see>.5; weit=nd.distance_transform_edt(s)/E; nah=nd.distance_transform_edt(~s)/E
    a,b,d=np.array([.56,.78,.76],np.float32),np.array([.22,.55,.62],np.float32),np.array([.10,.36,.47],np.float32); t1=ss(0,26,weit+10*(n3-.5))[...,None]; t2=ss(16,120,weit+30*(n4-.5))[...,None]
    meer=(a*(1-t1)+b*t1)*(1-t2)+d*t2; meer*=(1+.05*(n(9,7)-.5)+.05*(n3-.5))[...,None]; brand=ss(3.4,1.6,np.abs(weit-2.6)+2.2*(n2-.5))*.55; meer=meer*(1-brand[...,None])+.97*brand[...,None]
    strand=ss(5.5,1.5,nah)*ss(.35,.10,steil)*.75; land=land*(1-strand[...,None])+np.array([.90,.83,.66],np.float32)*strand[...,None]
    aus=land*(1-see[...,None])+meer*see[...,None]
    return np.clip(aus,0,1),see
def mach(n):
    r=REISEN[n]; sh=R.Sheet([o[1:] for o in r['orte']],ROOM); h,ts,m=R.relief(sh,high=84.,tief=.55)
    seed=abs(hash(n))%9999 if False else sum(map(ord,n))
    c,see=farbe(sh,h,m,seed,r['orte'][0][1],r.get('herbst',0)); h=np.where(h<.03,0,h)
    h.astype('<f4').tofile(f'tex/{n}-h.bin'); a=np.dstack([c*255,(1-see)*255]).astype(np.uint8); Image.fromarray(a[...,:3]).save(f'tex/{n}-c.jpg',quality=93); Image.fromarray((see*255).astype(np.uint8)).resize((1240,900),Image.BILINEAR).save(f'tex/{n}-w.png')
    p=[sh.point(*o[1:]) for o in r['orte']]; w=glatt(p)
    # Wegfeld 620x450: Abstand (0..26) und Anteil
    X,Y=np.meshgrid((np.arange(620)+.5)*2-620,(np.arange(450)+.5)*2-450); d=np.full(X.shape,1e9,np.float32); s=np.zeros(X.shape,np.float32); seg=np.hypot(*np.diff(w,axis=0).T); tot=seg.sum(); vor=0
    for i,l in enumerate(seg):
        ax,ay=w[i]; bx,by=w[i+1]-w[i]; x0,x1,y0,y1=min(ax,ax+bx)-28,max(ax,ax+bx)+28,min(ay,ay+by)-28,max(ay,ay+by)+28
        i0,i1=max(int((x0+620)/2),0),min(int((x1+620)/2)+1,620); j0,j1=max(int((y0+450)/2),0),min(int((y1+450)/2)+1,450)
        if i0>=i1 or j0>=j1: vor+=l; continue
        x,y=X[j0:j1,i0:i1]-ax,Y[j0:j1,i0:i1]-ay; t=np.clip((x*bx+y*by)/max(l*l,1e-9),0,1); dd=np.hypot(x-t*bx,y-t*by); k=dd<d[j0:j1,i0:i1]; d[j0:j1,i0:i1][k]=dd[k]; s[j0:j1,i0:i1][k]=((vor+t*l)/tot)[k]; vor+=l
    Image.fromarray(np.dstack([np.clip(d/26*255,0,255),s*255,np.zeros_like(d)]).astype(np.uint8)).save(f'tex/{n}-weg.png')
    im=ImageOps.exif_transpose(Image.open(F+r['foto']+'.jpg')).convert('RGB'); im.save(f'tex/{n}-foto.jpg',quality=95)
    json.dump(dict(herbst=r.get('herbst',0),name=r['name'],datum=r['datum'],tage=r['tage'],fx=r['fx'],fy=r['fy'],fw=im.width,fh=im.height,orte=[dict(n=o[0],x=round(q[0],1),z=round(q[1],1)) for o,q in zip(r['orte'],p)],weg=[[round(a,1),round(b,1)] for a,b in w[::4]],hmax=float(h.max()),lat=r['orte'][0][1]),open(f'tex/{n}.json','w'),ensure_ascii=False)
    print(n,'max',round(float(h.max())),'m/pt',round(sh.mpp()),[(o['n'],o['x'],o['z']) for o in json.load(open(f'tex/{n}.json'))['orte']])
if __name__=='__main__':
    for n in (sys.argv[1:] or REISEN): mach(n)
