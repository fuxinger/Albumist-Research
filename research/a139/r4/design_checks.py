"""Synthetic r4 diagnostics; no media, models, real scores or actual power claim."""
import json, math, sys
import numpy as np
import scipy
from scipy.stats import beta
from scipy.special import logsumexp
L=23
A=.005  # illustrative K=10, not frozen
M=.001
GRID=1/(46*2.**np.arange(5))
VALUES=np.arange(-L,L+1)


def upper(b,c,n,a):
    b,c=np.broadcast_arrays(np.asarray(b),np.asarray(c))
    if n<=0 or not 0<a<1 or np.any((b<0)|(c<0)|(b+c>n)):
        raise ValueError('invalid paired counts')
    m=b+c
    qlo=np.where(m==0,0.,beta.ppf(a/3,m,n-m+1))
    qhi=np.where(m==n,1.,beta.ppf(1-a/3,m+1,n-m))
    p=np.where(b==m,1.,beta.ppf(1-a/3,b+1,c))
    return (2*p-1)*np.where(p>=.5,qhi,qlo)


def lower(b,c,n,a): return -upper(c,b,n,a)


def log_e(hist,m):
    # X = paired difference of counts of false assignments on a fully known negative image.
    # E of each product <=1 under mean >=m, independent groups; fixed mixture.
    if not -L<=m<=L or np.any(hist<0) or hist.shape[-1]!=2*L+1:
        raise ValueError('invalid histogram or margin')
    factors=1+GRID[:,None]*(m-VALUES[None,:])
    with np.errstate(divide='ignore'):
        logs=np.log(factors)
    terms=np.where(hist[...,None,:]>0, np.where(hist[...,None,:]>0,hist[...,None,:],1)*logs,0.)
    return logsumexp(terms.sum(axis=-1),axis=-1)-math.log(len(GRID))


def aggregate_pass(hist,a=A):
    return log_e(hist,L*M)>=-math.log(a)


def pairs(rng,n,pc,pa,shape,rho):
    pa=np.asarray(pa); pc=float(pc)
    x=rng.binomial(n,pc,size=shape)
    joint=rho*np.minimum(pc,pa)+(1-rho)*pc*pa
    y1=rng.binomial(x[...,None],np.clip(joint/pc,0,1),size=shape+(len(pa),))
    y0=rng.binomial((n-x)[...,None],np.clip((pa-joint)/(1-pc),0,1),size=shape+(len(pa),))
    return x[...,None]-y1,y0


def image_pmf(pc,pa,rho,cluster):
    j=rho*min(pc,pa)+(1-rho)*pc*pa
    p=np.array([pa-j,1-pc-pa+2*j,pc-j])
    q=np.array([1.])
    for _ in range(L): q=np.convolve(q,p)
    # mixture of independent labels and perfectly aligned labels within one image
    q*=1-cluster; q[[0,L,2*L]]+=cluster*p
    return q/q.sum()


def final_exclusion(a,k):
    # states: clear, excluded, unknown, error. A1 non-clear must remain protected.
    return a!='clear' or k!='clear'


def simulate(name,base,nneg,nimg,npos,rc,cluster,seed,trials=200,cf=.8,sensitive_rc=None,rho=.3):
    rng=np.random.default_rng(seed)
    pa=np.array([base,.8*base,.8*base,.8*base]); pc=cf*base
    ra=np.array([.80,.85,.86,.87])
    # main per-label known-negative panel; aggregate observed standardization equal n/p.
    b,c=pairs(rng,nneg,pc,pa[:1],(trials,L),rho)
    fmain=np.all(upper(b,c,nneg,A)<=M,axis=(1,2))
    obs=np.sum(b-c,axis=(1,2))<=0
    # Separate complete-negative image panels per comparison in this synthetic approximation.
    # Real freeze must use joint common panels/paired 512 and 256, not these independent panels.
    agg=[]
    for part in range(3):
        for ref in range(4):
            if part==0 and ref==0: continue
            hist=rng.multinomial(nimg,image_pmf(pc,pa[ref],rho,cluster),size=trials)
            agg.append(aggregate_pass(hist))
    ag=np.all(agg,axis=0)
    b,c=pairs(rng,npos,rc,ra,(trials,3,L),rho)
    d=(b-c)/npos
    loss=np.all(d>=-.05,axis=(1,2,3))
    macro=np.all((d[:,:2].mean(axis=2)>=.05)&(lower(b[:,:2],c[:,:2],npos,A/L).mean(axis=2)>0),axis=(1,2))
    b,c=pairs(rng,nneg,pc,pa,(trials,3),rho)
    t2safe=np.all(upper(b,c,nneg,A)<=M,axis=(1,2))
    b,c=pairs(rng,npos,rc,ra,(trials,3),rho)
    t2gain=np.all(((b[:,:2]-c[:,:2])/npos>=.05)&(lower(b[:,:2],c[:,:2],npos,A)>0),axis=(1,2))
    t2loss=np.all((b-c)/npos>=-.05,axis=(1,2))
    b,c=pairs(rng,npos,rc if sensitive_rc is None else sensitive_rc,ra,(trials,3,2),rho)
    sens=np.all(lower(b,c,npos,A)>=-.02,axis=(1,2,3))
    t1=fmain&obs&ag&loss&macro&t2safe&t2loss&sens
    t2=fmain&ag&loss&t2safe&t2gain&t2loss&sens
    return dict(name=name,base=base,nneg=nneg,nimg=nimg,npos=npos,rc=rc,cluster=cluster,cf=cf,sensitive_rc=sensitive_rc,rho=rho,seed=seed,trials=trials,**{k:int(v.sum()) for k,v in dict(main=fmain,observed=obs,aggregate=ag,macro=macro,t2safe=t2safe,sensitive=sens,T1=t1,T2=t2).items()})


def main():
    assert upper(0,0,6394,A)<=M<upper(0,0,6393,A)
    assert upper(30,50,10000,A)<M<upper(50,30,10000,A)
    h=np.zeros(47,dtype=int);h[23]=20000
    assert aggregate_pass(h) and log_e(h,.01)<log_e(h,.023)
    h[:]=0;h[24]=20000;assert not aggregate_pass(h)
    h[:]=0;h[23]=100;assert not aggregate_pass(h)
    for a in ('clear','excluded','unknown','error'):
        for k in ('clear','excluded','unknown','error'):
            assert final_exclusion(a,k)==((a,k)!=('clear','clear'))
    # all-candidate false vs reference clear adds exclusion; never reopens A1.
    assert final_exclusion('clear','excluded') and final_exclusion('unknown','clear')
    for cl in (0,.1,1):
        p=image_pmf(.004,.005,.3,cl)
        assert np.isclose(p.sum(),1) and np.isclose(p@VALUES,L*(.004-.005))
    scenarios=[]
    for i,base in enumerate((.0002,.001,.005,.01)):
        for j,npos in enumerate((300,1000)):
            scenarios.append((f'base{i}_pos{npos}',base,60000,20000,npos,.94,0,1390+i*2+j))
    scenarios += [('small',.005,30000,10000,1000,.94,0,1400),('larger',.005,100000,60000,1000,.94,0,1401),('cluster10',.005,60000,20000,1000,.94,.1,1402),('cluster100',.005,60000,20000,1000,.94,1,1403),('cluster100large',.005,100000,100000,1000,.94,1,1404),('strong300',.005,60000,20000,300,.99,0,1405),('equal_best',.005,60000,20000,1000,.87,0,1406),('worse',.005,60000,20000,1000,.74,0,1407),('unsafe_card',.005,60000,20000,1000,.94,0,1408),('fpr_drift',.005,60000,20000,1000,.94,0,1409),('t2_larger',.005,300000,60000,1000,.94,0,1410),('cluster10_larger',.005,300000,60000,1000,.94,.1,1411)]
    results=[simulate(*s,cf=1.2 if s[0]=='fpr_drift' else .8,sensitive_rc=.72 if s[0]=='unsafe_card' else None) for s in scenarios]
    # Null boundary: candidate 0.001/label worse; image-level mean equals .023.
    rng=np.random.default_rng(20261215); null=[]
    for cl in (0,.1,1):
        hist=rng.multinomial(20000,image_pmf(.005,.004,.3,cl),size=10000)
        null.append(dict(cluster=cl,trials=10000,false_pass=int(aggregate_pass(hist).sum())))
    print(json.dumps(dict(python=sys.version.split()[0],numpy=np.__version__,scipy=scipy.__version__,alpha=A,checks='passed',results=results,null_boundary=null),indent=2))


if __name__=='__main__': main()
