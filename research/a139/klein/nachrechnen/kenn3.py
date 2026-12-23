# Eigene Kennzahlen: Aufgaben 1a, 1b, 2, 4 (unabhaengig von auswerten.py/regel.py geschrieben)
import sys,json; sys.path.insert(0,'/tmp/nr/mein')
from daten import *
from concurrent.futures import ProcessPoolExecutor as PE
g=dict(np.load(R+'gesperrt/ergebnis/ergebnis.npz',allow_pickle=True)); K=np.array([pos[i] for i in g['id']])
T=[str(t) for t in g['themen']]; W=np.column_stack([wahr[K][:,:20],stoerer[K]]); Q=quelle[K]; G=gruppe[K]
ARME=['A1','A1s','A2','A3','A4','B','C','D']; ZUEGE=int(sys.argv[1]) if len(sys.argv)>1 else 4000
for _x in ARME[2:]:
    for _t in T:
        try: g[_x][:,T.index(_t)]=np.load(f'/tmp/nr/mein/kopf-{_x}-{_t}.npy')
        except FileNotFoundError: pass
def gef(score,y,a1,w,ziel):
    grenze=(w*((y==0)&a1)).sum(1); P=np.maximum((w*((y==1)&ziel)).sum(1),1e-9)
    if score is None: return (w*((y==1)&a1&ziel)).sum(1)/P
    o=np.argsort(-score,kind='stable'); s=score[o]; ende=np.r_[s[1:]!=s[:-1],True]
    cf=np.cumsum(w[:,o]*(y[o]==0),1)[:,ende]; ct=np.cumsum(w[:,o]*((y[o]==1)&ziel[o]),1)[:,ende]
    n=(cf<=grenze[:,None]+1e-9).sum(1); return np.where(n>0,np.take_along_axis(ct,np.maximum(n-1,0)[:,None],1)[:,0],0)/P
def arbeit(a):
    q,t,saat=a; j=T.index(t)
    if t=='stoerer':
        m=np.flatnonzero((Q=='stoerer')&(W[:,j]>=0)) if q=='stoerer' else np.flatnonzero(((Q=='stoerer')&(W[:,j]==1))|((Q=='reise')&(W[:,j]==0)))
        a1=(g['dokument'][m]>=.5)|g['utility'][m]; ziel=np.ones(len(m),bool)
    else:
        m=np.flatnonzero(np.isin(Q,['reise','coco'])&(W[:,j]>=0)); a1=g['A1s'][m,j]>=.8; ziel=Q[m]==q
    y=W[m,j]; sc={x:(None if x=='A1' else g[x][m,j]) for x in ARME}
    ein=np.ones((1,len(m)),np.float32); punkt={x:float(gef(sc[x],y,a1,ein,ziel)[0]) for x in ARME}
    fa=int(((y==0)&a1).sum()); beh=(y==1)|a1
    for x in ARME:
        if sc[x] is None: continue
        neg=np.sort(sc[x][y==0])[::-1]; beh|=(sc[x]>=neg[min(len(neg)-1,3*fa+60)])
    m2=np.flatnonzero(beh); y=y[m2]; a1=a1[m2]; ziel=ziel[m2]; sc={x:(None if v is None else v[m2]) for x,v in sc.items()}; n=len(m2); qq=Q[m][m2]; gg=G[m][m2]
    alle=np.unique(G[Q=='reise']); r1=np.random.default_rng(7); r2=np.random.default_rng(saat); raus={x:[] for x in ARME}; re=np.flatnonzero(qq=='reise'); B=250
    for i in range(0,ZUEGE,B):
        w=r2.poisson(1,(B,n)).astype(np.float32); kw=np.stack([np.bincount(z,minlength=len(alle)) for z in r1.integers(0,len(alle),(B,len(alle)))]).astype(np.float32)
        if len(re): w[:,re]=kw[:,np.searchsorted(alle,gg[re])]
        for x in ARME: raus[x].append(gef(sc[x],y,a1,w,ziel))
    return ('+'.join(q) if isinstance(q,tuple) else q,t),punkt,{x:np.concatenate(v) for x,v in raus.items()},dict(ja=int((W[m,j][ein[0]>0]==1).sum()) if t=='stoerer' else int(((W[:,j]==1)&(Q==q)).sum()),falsch_a1=fa)
unsicher={'sonne','sehen','archi'}
def zaehl(q,t,n): return (Q==q).sum() and ((Q==q)&(W[:,T.index(t)]==1)).sum()>=n
A=T[:12]; Bt=T[12:20]
pl={'1a':('reise',[t for t in A if zaehl('reise',t,40) and t not in unsicher],'coco',[t for t in A if zaehl('coco',t,300)]),
    '1b':('coco',[t for t in Bt if zaehl('coco',t,300)],'reise',[t for t in Bt if zaehl('reise',t,40) and t not in unsicher]),
    '2':('stoerer',['stoerer'],('stoerer','reise'),['stoerer'])}
auf=[(q,t,7 if q=='reise' else 100+T.index(t)) for v in pl.values() for q,ts in((v[0],v[1]),(v[2],v[3])) for t in ts]
def kurz(v): return f"{v*100:5.1f}"
if __name__=='__main__':
    with PE(4) as ex: erg={e[0]:e[1:] for e in ex.map(arbeit,auf)}
    aus={}
    for n,(q,ts,q2,ts2) in pl.items():
        print('=== Aufgabe',n,'Hauptzahl',q,ts,'| Gegenprobe',q2,ts2)
        def zeige(q,ts):
            q='+'.join(q) if isinstance(q,tuple) else q
            if not ts: print('   keine'); return None
            P={x:np.array([erg[q,t][0][x] for t in ts]) for x in ARME}; Z={x:np.stack([erg[q,t][1][x] for t in ts]) for x in ARME}
            for i,t in enumerate(ts): print(f"   {t:9}",erg[q,t][2],' '.join(f"{x}={kurz(P[x][i])}" for x in ARME))
            print('   Mittel    ',' '.join(f"{x}={kurz(P[x].mean())}" for x in ARME))
            return P,Z
        P,Z=zeige(q,ts); print('   -- Gegenprobe'); GP=zeige(q2,ts2)
        beste=max(['A1s','A2','A3','A4'],key=lambda x:P[x].mean()); print('   beste Apple-Regel',beste)
        iv=lambda d:np.percentile(d,[100*.0167/2,100-100*.0167/2])*100
        def verg(x,y0):
            d=P[x]-P[y0]; D=Z[x]-Z[y0]; lo,hi=iv(D.mean(0)); k=int(np.argmax(d)); ohne=[i for i in range(len(d)) if i!=k]
            s=f"{d.mean()*100:6.1f} [{lo:5.1f};{hi:5.1f}]"
            o=None
            if ohne: l2,h2=iv(D[ohne].mean(0)); o=(d[ohne].mean()*100,l2); s+=f" ohne {ts[k]}: {o[0]:.1f} [{l2:.1f};{h2:.1f}]"
            verl=[ts[i] for i in range(len(d)) if iv(D[i])[1]<-5]
            geg=None if GP is None else float((GP[0][x]-GP[0][y0]).mean()*100)
            return s+f" Verlust>5: {verl} Gegenprobe {geg if geg is None else round(geg,1)}",dict(d=d.mean()*100,lo=lo,hi=hi,ohne=o,verl=verl,geg=geg)
        def besteht(v,mi,lo): return v['d']>=mi and v['lo']>lo and (v['ohne'] is None or (v['ohne'][0]>=mi and v['ohne'][1]>lo)) and not v['verl'] and (v['geg'] is None or v['geg']>0)
        V={}
        for x in ARME[1:]:
            s,v=verg(x,'A1'); V[x]=v; print(f"   {x:3} gegen A1    ",s,'| erfuellt' if besteht(v,10,5) else '| nein')
        eig=[]
        for x in 'BCD':
            s,v=verg(x,beste); print(f"   {x:3} gegen {beste:4}  ",s,'| erfuellt' if besteht(v,5,0) else '| nein')
            if besteht(V[x],10,5) and besteht(v,5,0): eig.append(x)
        app=[x for x in ['A1s','A2','A3','A4'] if besteht(V[x],10,5)]
        print('   URTEIL:', 'Eigenes Modell '+str(eig) if eig else 'Apple mit besserer Regel '+str(app) if app else 'Apple reicht' if all(V[x]['hi']<10 for x in 'BCD') else 'Unklar')
    # Aufgabe 4
    pa=tsv(R+'paare.tsv'); ia=np.array([pos[z['a']] for z in pa]); ib=np.array([pos[z['b']] for z in pa]); y=np.array([{'j':1,'n':0,'u':-1}[z['gleich']] for z in pa]); gr=np.array([z['gruppe'] for z in pa])
    print('=== Aufgabe 4 Paare',len(pa),{v:int((y==v).sum()) for v in(1,0,-1)}); ok=y>=0; ia,ib,y,gr=ia[ok],ib[ok],y[ok],gr[ok]
    cos={}
    for x,f in(('A3','abdruck'),('B','siglip2'),('C','pe'),('D','dinov2')):
        v=lade(f); v=v/np.linalg.norm(v,axis=1,keepdims=True); cos[x]=(v[ia]*v[ib]).sum(1)
    def find(s,w):
        o=np.argsort(-s,kind='stable'); e=np.r_[s[o][1:]!=s[o][:-1],True]; tp=np.cumsum(w[:,o]*(y[o]==1),1)[:,e]; al=np.cumsum(w[:,o],1)[:,e]
        return np.where((tp>=.95*al-1e-9)&(al>0),tp,0).max(1)/np.maximum(tp[:,-1],1e-9)
    u=np.unique(gr); r=np.random.default_rng(5); ein=np.ones((1,len(y))); wz=[np.stack([np.bincount(z,minlength=len(u)) for z in r.integers(0,len(u),(250,len(u)))])[:,np.searchsorted(u,gr)] for _ in range(ZUEGE//250)]
    P={x:find(cos[x],ein)[0] for x in cos}; Z={x:np.concatenate([find(cos[x],w) for w in wz]) for x in cos}
    print('   gefunden',{x:round(100*v,1) for x,v in P.items()})
    for x in 'BCD': print('  ',x,'gegen A3',round(100*(P[x]-P['A3']),1),np.round(np.percentile(Z[x]-Z['A3'],[.835,99.165])*100,1))
