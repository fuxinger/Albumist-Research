"""Lokale Geometrie in Metern, z nach oben. Keine externen Modelle."""
from pathlib import Path
import json
import numpy as np

ARTEN = json.loads(Path(__file__).with_name('baeume.json').read_text('utf8'))['arten']
TAU = np.pi * 2


def zuordnung(zeile):
    """Weltzeile nach dem Einsetzen der Geländehöhe. Keine erfundene Art."""
    x,y,z,r,h,form,_,ton = zeile
    art = {2:0,3:15,4:1,5:17,6:16}.get(int(form))
    if form == 1:
        art = {1:5,2:3,3:2,9:5}.get(int(ton))
    if form == 0:
        art = {4:10,5:7,10:10}.get(int(ton))
    return art, dict(hoehe=float(h), radius=float(r))


def stufen(pixel):
    """Deckungsanteile zweier benachbarter Stufen, gemeinsam zu rasterisieren."""
    for i,grenze in enumerate((160,48,16)):
        t = np.clip((pixel/grenze-.875)*4, 0, 1)
        if t > 0:
            s = float(t*t*(3-2*t))
            return [(i,s),(i+1,1-s)] if s<1 else [(i,1.)]
    return [(3,1.)]


def farbe(hexcode):
    return np.array(list(bytes.fromhex(hexcode)),float)


class Netz:
    def __init__(self):
        self.p,self.f,self.c,self.w = [],[],[],[]
        self.n = 0

    def gitter(self, punkte, farben, wind, rund=True):
        m,n,_ = punkte.shape
        idx = np.arange(m*n).reshape(m,n)+self.n
        a = idx[:-1] if rund else idx[:-1,:-1]
        b = np.roll(idx[:-1],-1,axis=1) if rund else idx[:-1,1:]
        self.f.extend([np.stack([a,b,a+n],-1).reshape(-1,3),
                       np.stack([a+n,b,b+n],-1).reshape(-1,3)])
        self.p.append(punkte.reshape(-1,3))
        self.c.append(np.broadcast_to(farben,punkte.shape).reshape(-1,3))
        self.w.append(np.broadcast_to(wind,(m,n)).ravel())
        self.n += m*n

    def rohr(self, achse, radien, seiten, farbton, bewegung):
        theta = np.arange(seiten)*TAU/seiten
        richtung = achse[-1]-achse[0]
        richtung /= np.linalg.norm(richtung)
        u = np.cross(richtung,[0,1,0] if abs(richtung[1])<.9 else [1,0,0])
        u /= np.linalg.norm(u)
        v = np.cross(richtung,u)
        ring = np.outer(np.cos(theta),u)+np.outer(np.sin(theta),v)
        self.gitter(achse[:,None]+ring*np.array(radien)[:,None,None],farbton,
                    np.array(bewegung)[:,None])


def baum(art, alter=1, saat=0, stufe=0, monat=7, hoehe=None, radius=None):
    if not (0<=art<20 and alter in range(3) and stufe in range(4) and 1<=monat<=12):
        raise ValueError('Art, Alter, Stufe oder Monat')
    if stufe==3:
        return tafel(baum(art,alter,saat,2,monat,hoehe,radius))
    b = ARTEN[art]
    rng = np.random.default_rng([saat,art,alter])
    zufall = rng.uniform
    # Größe und Achse bleiben über alle Detailstufen gleich.
    h0 = zufall(*b['hoehe'])*(.52,1,1.08)[alter]
    r0 = zufall(*b['breite'])*(.44,1,1.18)[alter]/2
    h,r = h0 if hoehe is None else hoehe,r0 if radius is None else radius
    if not (np.isfinite(h) and np.isfinite(r) and h>0 and r>0):
        raise ValueError('Abmessungen')
    k = (b['ansatz']+zufall(-2,2))*.01
    d = (b['dichte']+zufall(-5,5))*.01
    himmel = (b['himmel']+zufall(-5,5))*.01
    phase = zufall(0,TAU)
    neigung = (.38 if art==17 else .10)*r*np.array([np.cos(phase),np.sin(phase)])
    def mitte(z):
        return np.r_[neigung*(2*z-z*z),z*h]
    farbfaktor = zufall(.94,1.06)
    laub = farbe(b['blatt'])
    unten = farbe(b['unten'])
    holz = farbe(b['rinde'])*farbfaktor
    kahl = b['laub']!='immer' and monat in (12,1,2,3)
    if b['laub']!='immer' and monat in (10,11):
        laub = farbe('d3a035' if b['laub']=='gold' else 'af5a2c')
        unten = laub*.86
    laub *= farbfaktor*(1+.035*np.cos((monat-6)*TAU/12))
    if kahl:
        d,himmel = .13,.89
    n = Netz()
    palme = art in (16,17)
    fuss = min(.15*r,h*(.041 if art==15 else .015))
    top = .86 if palme else (.98 if kahl else k+.78*(1-k))
    z = np.linspace(0,top,(8,4,2)[stufe])
    n.rohr(np.array([mitte(t) for t in z]),fuss*(1-.65*z/top),
           (10,6,4)[stufe],holz,.07*z*z)
    if palme:
        # Gebogene Wedel mit gefalteter Mittelrippe und gefiedertem Rand.
        for j in range((24,16,10)[stufe]):
            a = phase+j*2.399963
            u = np.array([np.cos(a),np.sin(a),0])
            v = np.array([-u[1],u[0],0])
            t = np.linspace(0,1,(31,9,3)[stufe])
            breite = (.18 if art==16 else .13)*r*(.035+np.sin(np.pi*t)**.68)
            if stufe==0:
                breite[1::2]*=.48
            end = (k-.86)+(.98-k)*(j%5)/4
            weg = mitte(.86)+np.outer(t*(1-.11*(j%5))*r,u)
            weg[:,2] += h*(end*t*t+(.42 if art==16 else .28)*t*(1-t))
            seg = ([-1,0,1] if stufe<2 else [-1,1])
            p = weg[:,None]+breite[:,None,None]*np.outer(seg,v)
            p[:,:,2] -= .34*breite[:,None]*np.abs(seg)
            n.gitter(p,laub*(.83+.06*(j%5)),.06+.9*t[:,None]**2,False)
    else:
        profil = np.array(list(b['profil']),float)/9
        if not kahl:
            m,l = [(31,32),(13,14),(6,5)][stufe]
            t = (np.linspace(0,1,m) if stufe<2 else np.array([0,.08,.36,.68,.9,1]))[:,None]
            a = np.arange(l)[None,:]*TAU/l+phase
            rad = np.interp(t,np.linspace(0,1,10),profil)
            if art in (3,4,5,6):
                rad *= 1-.22*((t*9)%1)
            rad = rad * (1+.08*np.cos(5*a+phase+t*8)+.05*np.sin(a*3+9*t))
            rad *= (.83+.16*d) if stufe<2 else 1.04
            y = k+t*(1-k)
            xyz = np.empty((m,l,3))
            xyz[:,:,:2] = (2*y-y*y)[:,:,None]*neigung
            xyz[:,:,0] += r*rad*np.cos(a)
            xyz[:,:,1] += r*rad*np.sin(a)
            xyz[:,:,2] = h*y
            # Deckel mit flacher Spitze bzw. Basis.
            for j in (0,-1):
                xyz[j,:,:2] = mitte(float(y[j,0]))[:2]+.0001*xyz[j,:,:2]
            c = unten+(laub-unten)*np.minimum(1,t[:,:,None]*3)
            n.gitter(xyz,c*(.94+.06*np.cos(7*a[:,:,None]+17*t[:,:,None])),.07*y*y+.48*rad)
        # Tragbögen und äußere Kronengruppen. Im Winter bleiben nur Äste.
        anz = (18,9,6 if kahl else 0)[stufe]
        for j in range(anz):
            a = phase+j*2.399963
            t = .1+.78*((j*7%19)/19)
            y = k+t*(1-k)
            punkt = mitte(y)
            q = np.interp(t,np.linspace(0,1,10),profil)
            punkt[:2] += r*q*.79*np.array([np.cos(a),np.sin(a)])
            p0 = mitte(max(.04,y-.19))
            n.rohr(np.array([p0,punkt]),[fuss*.43,fuss*.12],(5,3,3)[stufe],
                   holz,[.07*(y-.19)**2,.36])
            if kahl and stufe<2:
                for s in (-1,1):
                    spitze = punkt+np.array([.17*r*np.cos(a+s),.17*r*np.sin(a+s),.09*h])
                    n.rohr(np.array([punkt,spitze]),[fuss*.13,.001],3,holz,[.36,.74])
            if not kahl:
                m,l = [(6,8),(3,4)][stufe]
                t0 = np.linspace(-1.56,1.56,m)[:,None]
                a0 = np.arange(l)[None,:]*TAU/l+a
                ell = np.empty((m,l,3))
                ell[:,:,0] = r*.31*q*np.cos(t0)*np.cos(a0)
                ell[:,:,1] = r*.31*q*np.cos(t0)*np.sin(a0)
                ell[:,:,2] = (1-k)*h*(.065 if art in (3,4,5,6) else .12)*np.sin(t0)
                n.gitter(ell+punkt,unten+(laub-unten)*(.5+.5*np.sin(t0[:,:,None])),
                         .36+.4*np.abs(np.sin(t0)))
    p = np.vstack(n.p)
    # Ausdehnung und Standpunkt auch nach dem Stufenwechsel erhalten.
    p[:,2] *= h/p[:,2].max()
    p[:,:2] *= 2*r/np.ptp(p[:,:2],axis=0)
    return dict(punkte=p.astype('f4'),flaechen=np.vstack(n.f).astype('uint16'),
                farben=np.clip(np.vstack(n.c),0,255).astype('uint8'),
                wind=np.concatenate(n.w).astype('f4'),hoehe=h,radius=r,
                innen_dunkel=float(np.clip(d*(1-himmel*.5),0,1)),
                sonne=float(himmel+(1-himmel)*(1-d)*.27))


def tafel(net):
    # Nur die Fernmaske benötigt Pillow. Der Zeichner richtet sie zur Kamera aus.
    from PIL import Image, ImageDraw
    p,h,r = net['punkte'],net['hoehe'],net['radius']
    lo,hi = float(p[:,0].min()),float(p[:,0].max())
    raster = Image.new('1',(64,64))
    stift = ImageDraw.Draw(raster)
    xy = np.column_stack(((p[:,0]-lo)/(hi-lo)*63,63-p[:,2]*(63/h)))
    for tri in xy[net['flaechen']]:
        stift.polygon(list(map(tuple,tri.tolist())),fill=1)
    return {**net,'punkte':np.array([[lo,0,0],[hi,0,0],[hi,0,h],[lo,0,h]],'f4'),
            'flaechen':np.array([[0,1,2],[0,2,3]],'uint16'),
            'farben':np.tile(net['farben'].mean(0).astype('uint8'),(4,1)),
            'wind':np.array([0,0,.15,.15],'f4'),'maske':np.asarray(raster)}
