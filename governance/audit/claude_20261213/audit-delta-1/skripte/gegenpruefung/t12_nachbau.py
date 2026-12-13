# Eigener Nachbau (nur numpy) von Generator, Pixel-, Persistenz- und Histogramm-Detektor aus
# t12_generated_scene_cascade_v2.py:28-36, 48-76, 90-94, 101-103; ohne Kodierung (entspricht verlustfreiem FFV1).
import numpy as np, collections
N=48;H=W=96
yy,xx=np.indices((H,W))
def fixture(kind,seed):
    rng=np.random.default_rng(6000+seed)
    a=np.zeros((H,W,3),np.uint8);a[:]=[35+seed*3,45,165];a[(xx//12+yy//12)%2==0]=[95,105,215]
    b=np.zeros_like(a);b[:]=[175,55,35];b[(xx//8)%2==0]=[240,130,50]
    checker=np.repeat((((xx//8+yy//8)%2)*255).astype(np.uint8)[:,:,None],3,2)
    cut=20+seed;frames=[];truth=[]
    for i in range(N):
        z=a.copy()
        if kind=='hard_cut':z=(a if i<cut else b).copy();truth=[cut]
        elif kind=='double_cut':z=(a if i<12+seed else b if i<34-seed else checker).copy();truth=[12+seed,34-seed]
        elif kind=='flash':z=np.full_like(a,255) if i==cut else a.copy()
        elif kind=='histogram_cut':z=(checker if i<cut else 255-checker).copy();truth=[cut]
        elif kind=='fade':
            alpha=min(1,max(0,(i-8)/30));z=np.rint((1-alpha)*a+alpha*b).astype(np.uint8)
        elif kind=='motion':
            x=(i*3+seed)%72;z[20:44,x:x+20]=[245,235,20]
        elif kind=='pan':z=np.roll(a,i*2,axis=1)
        elif kind=='brightness_step':z=np.clip(a.astype(np.int16)+(65 if i>=cut else 0),0,255).astype(np.uint8)
        elif kind=='short_scene':z=(b if cut<=i<cut+3 else a).copy();truth=[cut,cut+3]
        noise=rng.integers(-2,3,z.shape,dtype=np.int16)
        frames.append(np.clip(z.astype(np.int16)+noise,0,255).astype(np.uint8))
    return np.stack(frames),truth
def score(pred,truth,tol=1):
    i=j=tp=0;p=sorted(set(pred));t=sorted(set(truth))
    while i<len(p) and j<len(t):
        if p[i]<t[j]-tol:i+=1
        elif p[i]>t[j]+tol:j+=1
        else:tp+=1;i+=1;j+=1
    return dict(tp=tp,fp=len(p)-tp,fn=len(t)-tp)
kinds=('hard_cut','double_cut','flash','histogram_cut','fade','motion','pan','brightness_step','short_scene','static')
tot={m:collections.Counter() for m in ('pixel','histogram','persistent_pixel','uniform_step_rule')};fpk=collections.defaultdict(collections.Counter);truths=0
for kind in kinds:
    for seed in range(4):
        fr,truth=fixture(kind,seed);truths+=len(truth)
        v=fr.astype(np.float32)/255
        pix=lambda a,b:float(np.mean(np.abs(a-b)))
        pd=np.mean(np.abs(np.diff(v,axis=0)),axis=(1,2,3))
        pp=[i+1 for i,x in enumerate(pd) if x>=.18]
        hist=np.stack([np.concatenate([np.histogram(z[:,:,k],bins=16,range=(0,1))[0]/(H*W) for k in range(3)]) for z in v]);hd=np.sum(abs(np.diff(hist,axis=0)),axis=1)/6
        hp=[i+1 for i,x in enumerate(hd) if x>=.30]
        def fb(k):return ((k+1<N and pix(v[k-1],v[k+1])<.08 and pd[k]>=.18) or (k>=2 and pix(v[k-2],v[k])<.08 and pd[k-2]>=.18))
        pers=[k for k in pp if k+1<N and not fb(k) and pix(v[k-1],v[k+1])>=.18]
        # Helligkeitsregel des Hybrid-Detektors allein auf die Persistenz-Treffer angewandt (ohne Kantenstufe)
        hy=[]
        for k in pers:
            d=v[k]-v[k-1];res=float(np.mean(abs(d-d.mean(axis=(0,1),keepdims=True))));color=float(np.std(d.mean(axis=(0,1))))
            if res>=.10 or color>=.09:hy.append(k)
        for m,pr in (('pixel',pp),('histogram',hp),('persistent_pixel',pers),('uniform_step_rule',hy)):
            r=score(pr,truth);tot[m].update(r);fpk[m][kind]+=r['fp']
print('wahre Schnitte (40 Clips ohne Kodierung):',truths)
for m,c in tot.items():
    f1=2*c['tp']/max(1,2*c['tp']+c['fp']+c['fn']);print(m,dict(c),'F1=%.4f'%f1,'FP je Fallart:',{k:n for k,n in fpk[m].items() if n})
