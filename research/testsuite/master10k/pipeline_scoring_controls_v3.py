"""Measured exact old/new scoring, generated arrays only, never actual holdout."""
import json,time,statistics,tempfile,hashlib
from pathlib import Path
import numpy as np
import semantic_probe as new
import semantic_probe_baseline as old
import retrieval_probe as rn
import retrieval_probe_baseline as ro
def main():
    checks=[]
    def ck(name,v):
        if not v:raise AssertionError(name)
        checks.append(name)
    rng=np.random.default_rng(20261211)
    def bench(a,b):
        aa=[];bb=[]
        for i in range(3):
            for k,fn in ((0,a),(1,b)) if i%2==0 else ((1,b),(0,a)):
                t=time.perf_counter();z=fn();(aa if k==0 else bb).append(time.perf_counter()-t)
        return {"old":statistics.median(aa),"new":statistics.median(bb)}
    # Threshold exactly .5, unknown -1, all unknown classes and ties.
    y=rng.choice(np.array([-1,0,1],np.int8),size=(4096,512),p=[.65,.2,.15])
    s=rng.random(y.shape,dtype=np.float32);s[::7]=.5;y[:,0]=-1;y[:,1]=0
    ck("full confusion and all metrics exact",old.metrics(y,s)==new.metrics(y,s))
    ck("unknown-only metrics exact",old.metrics(y[:,:1],s[:,:1])==new.metrics(y[:,:1],s[:,:1]))
    ck("empty image set parity",old.metrics(y[:0],s[:0])==new.metrics(y[:0],s[:0]))
    mt=bench(lambda:old.metrics(y,s),lambda:new.metrics(y,s))
    # Stable ties, including signed zero; exact floating point ranks.
    vectors=[rng.normal(size=4096).astype(np.float32) for _ in range(64)]
    vectors += [rng.integers(-20,21,4096).astype(np.float32) for _ in range(64)]
    vectors += [np.zeros(4096),np.array([-0.,0.,1.,1.,-1.])]
    ck("all 130 galleries rank bitwise parity",all(np.array_equal(ro.rank_scores(v),rn.rank_scores(v)) for v in vectors))
    rt=bench(lambda:[ro.rank_scores(v) for v in vectors],lambda:[rn.rank_scores(v) for v in vectors])
    for v in (np.array([1.]),np.array([0.,float("nan")]),np.array([0.,float("inf")])):
        for f in (ro.rank_scores,rn.rank_scores):
            try:f(v);raise AssertionError("invalid rank accepted")
            except ValueError:pass
    checks.append("invalid gallery scores rejected")
    # Same centroids, matrix sizes and arithmetic; no float precision changes.
    n=2048;dim=384;classes=128
    x=rng.random((n,dim),dtype=np.float32);x/=np.linalg.norm(x,axis=1,keepdims=True)
    di=np.arange(1536);vi=np.arange(1536,n);g=np.arange(len(di))//2
    labels=rng.choice(np.array([-1,0,1],np.int8),size=(len(di),classes))
    def ref():
        return old.train_scores(x,di,labels,g,di),old.train_scores(x,di,labels,g,vi)
    def opt():
        z=new.train_centroids(x,di,labels,g)
        return new.score_centroids(x,di,z),new.score_centroids(x,vi,z)
    ck("prototype outputs exact",all(np.array_equal(a,b) for a,b in zip(ref(),opt())))
    pt=bench(ref,opt)
    # End-to-end selection, with all candidates and group-aware references.
    rows=[];fs=[]
    for split in ("dev","validation","holdout"):
        for i in range(32):
            rows.append(dict(id=split+str(i),split=split,source="openimages-v7",kind="natural_photo",groups=[split+str(i//2)],labels={"a":(i//2)%2,"b":(i//4)%2} if i%3 else {"a":(i//2)%2}))
    for _ in old.ARMS:
        a=rng.random((len(rows),32),dtype=np.float32);a/=np.linalg.norm(a,axis=1,keepdims=True);fs.append(a)
    ck("complete semantic selection exact",old.select(rows,fs,5)==new.select(rows,fs,5))
    # Exact fixture chunk loading, no duplicate matrix, tamper rejection.
    with tempfile.TemporaryDirectory() as td:
        out=Path(td);d=out/"features-classical"/"features"/"classical-fixture";d.mkdir(parents=True)
        rs=[dict(sha256=hashlib.sha256(str(i).encode()).hexdigest()) for i in range(n)]
        evidence={};chunks=[]
        for i in range(0,n,64):
            p=d/f"{i:06d}.npy";np.save(p,x[i:i+64],allow_pickle=False);h=new.sha(p)
            evidence[str(p.relative_to(out))]=h
            chunks.append(dict(start=i,count=64,input_sha256=[z["sha256"] for z in rs[i:i+64]],feature_sha256=h))
        cp=d/"checkpoint.json";cp.write_text(json.dumps(dict(arm="classical",manifest_sha256="a"*64,complete=True,total=n,processed=n,dim=dim,chunks=chunks)))
        evidence[str(cp.relative_to(out))]=new.sha(cp)
        (out/"state.json").write_text(json.dumps({"stages":{"features-classical":{"status":"COMPLETE","evidence":evidence}}}))
        a,h=old.load_features(out,"a"*64,rs,"classical");b,k=new.load_features(out,"a"*64,rs,"classical")
        ck("feature matrix and checkpoint pin exact",h==k and np.array_equal(a,b) and np.array_equal(b,x))
        lt=bench(lambda:old.load_features(out,"a"*64,rs,"classical"),lambda:new.load_features(out,"a"*64,rs,"classical"))
        (d/"000000.npy").write_bytes(b"tampered")
        try:new.load_features(out,"a"*64,rs,"classical");raise AssertionError("tamper accepted")
        except ValueError:checks.append("feature tamper rejected")
    print(json.dumps(dict(status="PIPELINE_SCORING_CONTROLS_PASS",checks=len(checks),check_names=checks,metrics=mt,ranking=rt,prototypes=pt,feature_load=lt,metric_images=4096,metric_classes=512,rank_galleries=len(vectors),prototype_images=n,prototype_dimensions=dim,prototype_classes=classes,feature_matrix_bytes=x.nbytes,exact_parity=True,holdout_used=False,scientific_admission=False),sort_keys=True))
if __name__=="__main__":main()
