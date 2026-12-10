"""Bulk landmark retrieval baselines: development and validation only; holdout untouched."""
import collections,hashlib,json,time,resource
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps
ROOT=Path("bulk_classical31");ROOT.mkdir(exist_ok=True)
manifest=Path("bulk_public28/manifest.json").read_bytes()
(ROOT/"source_manifest.json").write_bytes(manifest)
m=json.loads(manifest)
rows=[x for x in m["rows"] if x["source"]=="gldv2" and x["split"] in ("dev","validation")]
assert len(rows)>=200 and len({x["sha256"] for x in rows})==len(rows)
groups=collections.Counter(x["group"] for x in rows)
assert all(n>=2 for n in groups.values())
dev=np.array([i for i,x in enumerate(rows) if x["split"]=="dev"]);val=np.array([i for i,x in enumerate(rows) if x["split"]=="validation"])
assert not {rows[i]["group"] for i in dev}&{rows[i]["group"] for i in val}
def norm(a):
    a=np.asarray(a,dtype=np.float32);return a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-12)
def hist(a):
    q=(a.astype(np.int32)//32)
    return np.sqrt(np.bincount((q[:,:,0]*64+q[:,:,1]*8+q[:,:,2]).flatten(),minlength=512))
H=[];Q=[];D=[];G=[];t=time.monotonic()
for x in rows:
    p=Path(x["path"]);b=p.read_bytes()
    assert hashlib.sha256(b).hexdigest()==x["sha256"]
    with Image.open(p) as im:
        im=ImageOps.exif_transpose(im).convert("RGB")
        a=np.array(im.resize((128,128),Image.Resampling.BILINEAR))
        H.append(hist(a));Q.append(np.concatenate([hist(a[y:y+64,z:z+64]) for y in (0,64) for z in (0,64)]))
        g=np.array(im.convert("L").resize((9,8),Image.Resampling.BILINEAR));D.append((g[:,1:]>g[:,:-1]).flatten().astype(np.float32))
        g=np.asarray(im.convert("L").resize((128,128),Image.Resampling.BILINEAR),np.float32)
        dy,dx=np.gradient(g);mag=np.hypot(dx,dy);ori=(np.arctan2(dy,dx)+np.pi)*(8/(2*np.pi))
        f=[]
        for y in range(0,128,32):
            for z in range(0,128,32):
                sl=np.s_[y:y+32,z:z+32]
                f.extend(np.bincount(np.floor(ori[sl]).astype(int).ravel()%8,weights=mag[sl].ravel(),minlength=8))
        G.append(f)
H,Q,G=map(norm,(H,Q,G));D=np.array(D,dtype=np.float32)
n=len(rows);d=(D.sum(1)[:,None]+D.sum(1)[None,:]-2*D@D.T)/64
s={"rgb":H@H.T,"spatial_rgb":Q@Q.T,"dhash":1-d,"gradient":G@G.T}
singles=list(s)
import itertools
for a,b in itertools.combinations(singles,2):s[a+"+"+b]=(s[a]+s[b])/2
s["all_equal"]=sum(s[k] for k in singles)/len(singles)
labels=np.array([x["group"] for x in rows]);ids=np.array([x["sha256"] for x in rows])
def evaluate(mat,idx):
    aps=[];h1=0;h3=0;pos=[];neg=[]
    for i in idx:
        cand=idx[idx!=i];order=np.lexsort((ids[cand],-mat[i,cand]));rank=cand[order]
        y=labels[rank]==labels[i];assert y.sum()>=1
        ranks=np.flatnonzero(y)+1
        ap=float(np.mean(np.arange(1,len(ranks)+1)/ranks));aps.append(ap)
        # independent AP through precision-at-positive recurrence
        k=0;acc=0.
        for j,positive in enumerate(y,1):
            if positive:k+=1;acc+=k/j
        assert abs(ap-acc/k)<1e-12
        h1+=int(y[0]);h3+=int(y[:3].any())
        j=cand[cand>i];p=labels[j]==labels[i]
        pos.extend(mat[i,j[p]]);neg.extend(mat[i,j[~p]])
    p=np.asarray(pos);q=np.sort(neg)
    auc=float((np.searchsorted(q,p,"left")+np.searchsorted(q,p,"right")).sum()/(2*len(p)*len(q)))
    # independent AUC as ranks over combined scores with tie groups
    vals=np.concatenate((p,q));truth=np.concatenate((np.ones(len(p),dtype=int),np.zeros(len(q),dtype=int)))
    o=np.argsort(vals,kind="stable");v=vals[o];y=truth[o]
    cuts=np.r_[0,np.flatnonzero(v[1:]!=v[:-1])+1,len(v)]
    sizes=np.diff(cuts);pp=np.add.reduceat(y,cuts[:-1]);nn=sizes-pp
    auc2=float(np.sum(pp*(np.cumsum(nn)-nn/2))/(len(p)*len(q)))
    assert abs(auc-auc2)<1e-10
    return {"mAP":float(np.mean(aps)),"hit1":h1,"hit3":h3,"queries":len(idx),"groups":len(set(labels[idx])),"auc":auc,"positive_pairs":len(p),"negative_pairs":len(q),"per_query_ap":aps}
d={k:evaluate(v,dev) for k,v in s.items()}
best=min(d,key=lambda k:(-d[k]["mAP"],k.count("+"),k));single=min(singles,key=lambda k:(-d[k]["mAP"],k))
v={k:evaluate(a,val) for k,a in s.items()}
delta=np.array(v[best]["per_query_ap"])-np.array(v[single]["per_query_ap"])
ug=sorted(set(labels[val]));rng=np.random.default_rng(31)
sums=np.array([delta[labels[val]==g].sum() for g in ug]);counts=np.array([(labels[val]==g).sum() for g in ug]);bs=rng.integers(0,len(ug),(4000,len(ug)))
ci=np.quantile(sums[bs].sum(1)/counts[bs].sum(1),[.025,.975]).tolist()
result={"scope":"development and validation only; holdout not read, no AI or final quality claims","source_manifest_sha256":hashlib.sha256(manifest).hexdigest(),"photos":n,"groups":len(groups),"dev_photos":len(dev),"validation_photos":len(val),"arms":len(s),"locked_dev_choice":best,"locked_dev_single":single,"validation_delta_mAP":float(delta.mean()),"group_bootstrap_95pct":ci,"dev":d,"validation":v,"metric_audit":{"ap_replays":n*len(s),"auc_replays":2*len(s)},"seconds":time.monotonic()-t,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"numpy":np.__version__}
(ROOT/"result.json").write_text(json.dumps(result,indent=2,allow_nan=False))
np.savez_compressed(ROOT/"scores.npz",**s)
summary={**{k:x for k,x in result.items() if k not in ("dev","validation")},"dev":{k:{a:b for a,b in x.items() if a!="per_query_ap"} for k,x in d.items()},"validation":{k:{a:b for a,b in x.items() if a!="per_query_ap"} for k,x in v.items()}}
(ROOT/"summary.json").write_text(json.dumps(summary,indent=2))
print(json.dumps(summary),flush=True)
