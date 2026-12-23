import sys; sys.argv=['x','4000']; exec(open('/tmp/nr/mein/kenn2.py').read().split("unsicher={'sonne'")[0])
j=20; ST5=["beleg","ticket","karte","dokument","schild"]; WS=wahr[K][:,20:25]
rng=np.random.default_rng(3); alle=np.unique(G[Q=='reise'])
for name in('sammlung','reise'):
    st=(Q=='stoerer')&(W[:,j]==1); gut=((Q=='stoerer') if name=='sammlung' else (Q=='reise'))&(W[:,j]==0)
    m=np.flatnonzero(st|gut); y=W[m,j]; a1=(g['dokument'][m]>=.5)|g['utility'][m]
    arten=[a for i,a in enumerate(ST5) if (st&(WS[:,i]==1)).sum()>=40]
    print(name,{a:int((st&(WS[:,i]==1)).sum()) for i,a in enumerate(ST5)},'gute',int(gut.sum()))
    r=np.random.default_rng(3); w=r.poisson(1,(ZUEGE,len(m))).astype(np.float32)
    if name=='reise':
        kw=np.stack([np.bincount(z,minlength=len(alle)) for z in rng.integers(0,len(alle),(ZUEGE,len(alle)))]).astype(np.float32); re=np.flatnonzero(Q[m]=='reise'); w[:,re]=kw[:,np.searchsorted(alle,G[m][re])]
    ein=np.ones((1,len(m)),np.float32); P={};Z={}
    for x in ARME:
        s=None if x=='A1' else g[x][m,j]
        zi=[WS[m,ST5.index(a)]==1 for a in arten]
        P[x]=np.array([gef(s,y,a1,ein,z)[0] for z in zi]); Z[x]=np.stack([gef(s,y,a1,w,z) for z in zi])
    print('  Mittel über Arten',{x:round(100*P[x].mean(),1) for x in ARME})
    for x in ARME[1:]:
        d=P[x]-P['A1']; D=(Z[x]-Z['A1']); k=int(d.argmax()); o=[i for i in range(len(d)) if i!=k]; iv=lambda v:np.round(np.percentile(v,[.835,99.165])*100,1)
        print('  ',x,round(100*d.mean(),1),iv(D.mean(0)),'ohne',arten[k],round(100*d[o].mean(),1),iv(D[o].mean(0)))
