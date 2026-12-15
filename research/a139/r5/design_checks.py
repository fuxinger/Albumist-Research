"""Synthetic r5 diagnostic; imports byte-pinned r4 primitives; no real media or scores."""
import hashlib, importlib.util, json, math, sys
from pathlib import Path
import numpy as np
import scipy
from scipy.special import logsumexp

PIN='c60f1b0dee0e8a3af2c8a440ffa16971c7c67948b3cf17f4acdc7ad3a0e9718f'
p=Path(__file__).resolve().parents[1]/'r4'/'design_checks.py'
if len(sys.argv)>1: p=Path(sys.argv[1])
if hashlib.sha256(p.read_bytes()).hexdigest()!=PIN: raise ValueError('r4 pin mismatch')
spec=importlib.util.spec_from_file_location('r4',p); r4=importlib.util.module_from_spec(spec);spec.loader.exec_module(r4)
L,A,M=r4.L,r4.A,r4.M
GRID=1/(23.5*2.**np.arange(6))


def log_e(hist,m):
    if not -.5<=m<=23 or np.any(hist<0) or hist.shape[-1]!=47: raise ValueError('invalid range/histogram')
    f=1+GRID[:,None]*(m-r4.VALUES[None,:])
    if np.any(f<0): raise ValueError('negative factor')
    with np.errstate(divide='ignore'):
        logs=np.log(f)
    terms=np.where(hist[...,None,:]>0,np.where(hist[...,None,:]>0,hist[...,None,:],1)*logs,0.)
    return logsumexp(terms.sum(axis=-1),axis=-1)-math.log(len(GRID))


def identity_pass(expected,actual,expected_keys):
    # Synthetic stand-in for exact keyed full semantic trace comparison. Missing/duplicate rows fail.
    def index(rows):
        d={}
        for k,v in rows:
            if k in d: raise ValueError('duplicate key')
            d[k]=v
        return d
    try: a,b=index(expected),index(actual)
    except ValueError: return False
    return bool(expected_keys) and set(a)==set(b)==set(expected_keys) and a==b


def simulate(name,base,nneg,nimg,npos,rc,cluster,seed,trials=200,cf=.8,sensitive_rc=None,rho=.3,isolated=True):
    rng=np.random.default_rng(seed)
    pa=np.array([base,.8*base,.8*base,.8*base]);pc=cf*base
    ra=np.array([.80,.85,.86,.87])
    b,c=r4.pairs(rng,nneg,pc,pa[:1],(trials,L),rho)
    fmain=np.all(r4.upper(b,c,nneg,A)<=M,axis=(1,2))
    obs=np.sum(b-c,axis=(1,2))<=0
    agg=[]
    for part in range(3):
        for ref in range(4):
            if part==0 and ref==0: continue
            h=rng.multinomial(nimg,r4.image_pmf(pc,pa[ref],rho,cluster),size=trials)
            agg.append(log_e(h,L*M)>=-math.log(A))
    ag=np.all(agg,axis=0)
    b,c=r4.pairs(rng,npos,rc,ra,(trials,3,L),rho)
    d=(b-c)/npos
    loss=np.all(d>=-.05,axis=(1,2,3))
    macro=np.all((d[:,:2].mean(axis=2)>=.05)&(r4.lower(b[:,:2],c[:,:2],npos,A/L).mean(axis=2)>0),axis=(1,2))
    # T1 claim is a separate pipeline with unchanged A1 T2; structural identity assumption, not measured.
    t1=fmain&obs&ag&loss&macro&isolated
    # Separate T2 pipeline, unchanged T1 classification assumed; no claim about coupled changes.
    b,c=r4.pairs(rng,nneg,pc,pa,(trials,3),rho)
    t2safe=r4.upper(b[:,0,0],c[:,0,0],nneg,A)<=M
    t2old=np.all(r4.upper(b,c,nneg,A)<=M,axis=(1,2))
    # Other references/parts are descriptive only, not a series of sign-test vetoes.
    t2diag=np.all(np.concatenate([(b-c)[:,0,1:],(b-c)[:,1:,:].reshape(trials,-1)],axis=1)<=0,axis=1)
    b,c=r4.pairs(rng,npos,rc,ra,(trials,3),rho)
    t2gain=np.all(((b[:,:2]-c[:,:2])/npos>=.05)&(r4.lower(b[:,:2],c[:,:2],npos,A)>0),axis=(1,2))
    t2loss=np.all((b-c)/npos>=-.05,axis=(1,2))
    b,c=r4.pairs(rng,npos,rc if sensitive_rc is None else sensitive_rc,ra,(trials,3,2),rho)
    sens=np.all(r4.lower(b,c,npos,A)>=-.02,axis=(1,2,3))
    t2=t2safe&t2gain&t2loss&sens&isolated
    return dict(name=name,base=base,nneg=nneg,nimg=nimg,npos=npos,rc=rc,cluster=cluster,cf=cf,sensitive_rc=sensitive_rc,rho=rho,seed=seed,trials=trials,isolated=isolated,**{k:int(v.sum()) for k,v in dict(main=fmain,observed=obs,aggregate=ag,macro=macro,t2main=t2safe,t2old=t2old,t2diag=t2diag,sensitive=sens,T1=t1,T2=t2).items()})


def main():
    h=np.zeros(47,dtype=int);h[23]=20000
    assert log_e(h,.023)>=-math.log(A) and log_e(h,-.5)<log_e(h,.023)
    h[:]=0;h[24]=20000;assert log_e(h,.023)<-math.log(A)
    try: log_e(h,-.500001)
    except ValueError: pass
    else: raise AssertionError('invalid inversion range')
    a=[('a',('excluded','ocr','ok')),('b',('unknown','no_ocr','error'))]; keys={'a','b'}
    assert identity_pass(a,a[::-1],keys)
    assert not identity_pass(a,a[:1],keys)
    assert not identity_pass(a,a+[a[0]],keys)
    assert not identity_pass(a,[('a',('clear','ocr','ok')),a[1]],keys)
    assert not identity_pass(a,[a[0],('b',('unknown','ocr','error'))],keys)
    assert not identity_pass([],[],set())
    for x in ('clear','excluded','unknown','error'):
        for y in ('clear','excluded','unknown','error'):
            assert r4.final_exclusion(x,y)==((x,y)!=('clear','clear'))
    cases=[]
    for i,base in enumerate((.0002,.001,.005,.01)):
        for j,npos in enumerate((300,1000)):
            cases.append((f'base{i}_pos{npos}',base,60000,20000,npos,.94,0,1390+i*2+j))
    cases += [('small',.005,30000,10000,1000,.94,0,1400),('larger',.005,100000,60000,1000,.94,0,1401),('cluster10',.005,60000,20000,1000,.94,.1,1402),('cluster100',.005,60000,20000,1000,.94,1,1403),('cluster100large',.005,100000,100000,1000,.94,1,1404),('strong300',.005,60000,20000,300,.99,0,1405),('equal_best',.005,60000,20000,1000,.87,0,1406),('worse',.005,60000,20000,1000,.74,0,1407),('unsafe_card',.005,60000,20000,1000,.94,0,1408),('fpr_drift',.005,60000,20000,1000,.94,0,1409),('coupled',.005,100000,60000,1000,.94,0,1410)]
    results=[simulate(*s,cf=1.2 if s[0]=='fpr_drift' else .8,sensitive_rc=.72 if s[0]=='unsafe_card' else None,isolated=s[0]!='coupled') for s in cases]
    assert all(x['T1']==x['T2']==0 for x in results if x['name'] in ('equal_best','worse','fpr_drift','coupled'))
    assert next(x for x in results if x['name']=='unsafe_card')['T2']==0
    rng=np.random.default_rng(20261215);null=[]
    for cl in (0,.1,1):
        hist=rng.multinomial(20000,r4.image_pmf(.005,.004,.3,cl),size=10000)
        null.append(dict(cluster=cl,trials=10000,false_pass=int((log_e(hist,L*M)>=-math.log(A)).sum())))
    print(json.dumps(dict(python=sys.version.split()[0],numpy=np.__version__,scipy=scipy.__version__,alpha=A,r4_sha256=PIN,checks='passed',results=results,null_boundary=null),indent=2))


if __name__=='__main__': main()
