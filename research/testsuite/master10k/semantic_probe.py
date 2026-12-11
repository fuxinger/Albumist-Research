#!/usr/bin/env python3
"""T02: verified Open Images labels; common full feature corpus, dev-only prototypes.
Partial task (semantic image-level labels, not detection/localization). Unknown != negative.
Validation selects a bounded late-fusion family; separate holdout needs a reviewed lock.
"""
import argparse,hashlib,json,sys,itertools
from pathlib import Path
from sample_plan import validate_sample_plan
import numpy as np
ARMS=("classical","resnet50","dinov2","siglip2")
def feature_arms(policy):
 a=tuple(policy.get("feature_arms",ARMS));need(a in (ARMS,ARMS+("tinyclip",)),"unsupported feature arm registry");return a
def need(x,msg):
 if not x:raise ValueError(msg)
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def load_features(out,manifest,rows,arm):
 state=json.loads((out/"state.json").read_text());s=state["stages"]["features-"+arm]
 need(s["status"]=="COMPLETE","feature prerequisite incomplete "+arm)
 paths=[out/x for x in s["evidence"] if Path(x).name=="checkpoint.json"];need(len(paths)==1,"missing checkpoint")
 p=paths[0].resolve();need(p.is_relative_to(out.resolve()),"checkpoint path escape");ph=sha(p);need(ph==s["evidence"][str(p.relative_to(out))],"checkpoint changed")
 c=json.loads(p.read_text());need(c["arm"]==arm and c["manifest_sha256"]==manifest and c["complete"] is True and c["total"]==len(rows)==c["processed"],"wrong feature corpus")
 result=None;i=0
 for v in c["chunks"]:
  n=v["count"];q=p.parent/f"{i:06d}.npy"
  need(type(n) is int and 0<n<=len(rows)-i and q.resolve().is_relative_to(out.resolve()),"invalid feature chunk")
  need(v["start"]==i and v["input_sha256"]==[x["sha256"] for x in rows[i:i+n]] and sha(q)==v["feature_sha256"]==s["evidence"][str(q.relative_to(out))],"feature row mismatch")
  a=np.load(q,allow_pickle=False);need(a.shape==(n,c["dim"]) and np.isfinite(a).all() and np.allclose(np.linalg.norm(a,axis=1),1,atol=1e-4),"invalid embeddings")
  # All current global feature adapters write float32. Allocate once and
  # release each chunk after validation instead of retaining a second matrix.
  need(a.dtype==np.float32,"unexpected feature dtype")
  if result is None:result=np.empty((len(rows),c["dim"]),dtype=np.float32)
  result[i:i+n]=a;i+=n
 need(i==len(rows) and result is not None,"incomplete feature corpus");return result,ph
def labelled(rows,split,classes=None):
 idx=[i for i,x in enumerate(rows) if x["split"]==split and x["source"]=="openimages-v7" and x["kind"]=="natural_photo"]
 need(bool(idx),"no applicable reference rows")
 # Keep all applicable image rows including those with no known label in selected vocabulary.
 for i in idx:
  labels=rows[i].get("labels",{});need(isinstance(labels,dict) and all(v in (0,1) and not isinstance(v,bool) for v in labels.values()),"invalid verified label")
 if classes is None:classes=sorted({k for i in idx for k in rows[i].get("labels",{})})
 y=np.full((len(idx),len(classes)),-1,dtype=np.int8);mapping={k:j for j,k in enumerate(classes)}
 for k,i in enumerate(idx):
  for label,value in rows[i].get("labels",{}).items():
   if label in mapping:y[k,mapping[label]]=value
 return np.array(idx),y,classes
def component_ids(rows,idx):
 # All overlapping provenance groups merge into one bootstrap unit.
 parent=list(range(len(idx)));seen={}
 def find(a):
  while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
  return a
 for j,i in enumerate(idx):
  gs=rows[int(i)]["groups"];need(bool(gs),"missing group")
  for g in gs:
   if g in seen:parent[find(j)]=find(seen[g])
   else:seen[g]=j
 return np.array([find(j) for j in range(len(idx))])
def eligible(y,groups,min_groups):
 return [j for j in range(y.shape[1]) if all(len(set(groups[y[:,j]==v]))>=min_groups for v in (0,1))]
def train_centroids(x,dev,y,groups):
 # Group-balanced centroids for known positives and known negatives.
 n=x.shape[1];centroids=[]
 for j in range(y.shape[1]):
  vv=[]
  for label in (0,1):
   mask=y[:,j]==label;g=groups[mask];z=x[dev[mask]]
   unique,inv,c=np.unique(g,return_inverse=True,return_counts=True)
   v=(z/c[inv,None]).sum(axis=0)/len(unique);norm=np.linalg.norm(v)
   need(norm>0 and np.isfinite(norm),"invalid centroid")
   vv.append(v/norm)
  centroids.append(vv[1]-vv[0])
 return np.asarray(centroids)
def score_centroids(x,target,centroids):
 return np.clip(.5+(x[target]@centroids.T)/4,0,1)
def train_scores(x,dev,y,groups,target):
 return score_centroids(x,target,train_centroids(x,dev,y,groups))
def counts(y,s):
 p=s>=.5;k=y!=-1
 return np.array([np.sum(k&(y==1)&p),np.sum(k&(y==0)&p),np.sum(k&(y==1)&~p),np.sum(k&(y==0)&~p)],dtype=np.int64)
def f1(c):
 t,p,n,_=c;d=2*t+p+n;return float(2*t/d) if d else None
def metrics(y,s):
 # Bounded class blocks: integer confusion counts, same threshold and unknown
 # semantics as the scalar reference. Do not retain full-size boolean arrays.
 need(y.ndim==2 and y.shape==s.shape,"score/label shape")
 totals=np.zeros((4,y.shape[1]),dtype=np.int64)
 for start in range(0,y.shape[1],64):
  t=y[:,start:start+64];p=s[:,start:start+64]>=.5
  pos=t==1;neg=t==0
  totals[:,start:start+64]=np.stack(((pos&p).sum(axis=0),(neg&p).sum(axis=0),(pos&~p).sum(axis=0),(neg&~p).sum(axis=0)))
 c=totals.sum(axis=1);fs=[f1(totals[:,j]) for j in range(y.shape[1])]
 unknown=int(np.sum(y==-1))
 return {"micro_f1":f1(c),"macro_f1":float(np.mean([v for v in fs if v is not None])) if any(v is not None for v in fs) else None,"tp_fp_fn_tn":c.tolist(),"known_labels":int(y.size-unknown),"unknown_labels":unknown,"images":len(y),"classes":y.shape[1],"classes_with_defined_f1":sum(v is not None for v in fs)}
def candidates(arms=ARMS):
 out={a:[float(a==b) for b in arms] for a in arms}
 for i,j in itertools.combinations(range(len(arms)),2):
  for w in (.25,.5,.75):
   z=[0.]*len(arms);z[i]=w;z[j]=1-w;out[f"{arms[i]}+{arms[j]}:{w}"]=z
 out["equal-all"]=[1/len(arms)]*len(arms);return out
def fusion(scores,w):return sum(float(a)*x for a,x in zip(w,scores))
def select(rows,features,min_groups=5,arms=ARMS):
 need(len(features)==len(arms),"feature family coverage")
 di,dy,classes=labelled(rows,"dev");g=component_ids(rows,di);keep=eligible(dy,g,min_groups)
 need(len(keep)>0,"no sufficiently supported development class")
 excluded=[x for j,x in enumerate(classes) if j not in set(keep)];classes=[classes[j] for j in keep];dy=dy[:,keep]
 vi,vy,_=labelled(rows,"validation",classes)
 need(np.any(vy==1) and np.any(vy==0),"validation missing known positives or negatives")
 # Train each arm once and reuse exact centroids across dev and validation.
 centroids=[train_centroids(x,di,dy,g) for x in features]
 ds=[score_centroids(x,di,z) for x,z in zip(features,centroids)];vs=[score_centroids(x,vi,z) for x,z in zip(features,centroids)]
 # Training-set scores are descriptive only. No selection on same-data fit metrics.
 dev_desc={a:metrics(dy,s) for a,s in zip(arms,ds)}
 results={k:metrics(vy,fusion(vs,w)) for k,w in candidates(arms).items()}
 rank=sorted(results,key=lambda k:(-(results[k]["micro_f1"] if results[k]["micro_f1"] is not None else -1),k))
 baseline=next(k for k in rank if k in arms)
 return {"status":"T02_VALIDATION_SELECTED_NOT_CONFIRMED","classes":classes,"excluded_dev_classes":excluded,"min_dev_groups_per_label_value":min_groups,"train_descriptive":dev_desc,"validation":results,"rank":rank,"baseline":baseline,"finalist":rank[0],"weights":candidates(arms),"dev_rows":len(di),"validation_rows":len(vi),"dev_groups":len(set(g)),"validation_groups":len(set(component_ids(rows,vi))),"threshold":.5,"primary_metric":"micro_f1","limitations":"Open Images verified label subset only, full image features but not every image labelled. No detection, localization, source-held-out claim, or release decision. Validation selection descriptive; holdout untouched by select."}
def confirm(rows,features,lock,margin,seed=32,reps=2000):
 need(lock["status"]=="T02_VALIDATION_SELECTED_NOT_CONFIRMED" and 0<=margin<=1 and reps>=1000,"bad lock policy")
 di,dy,_=labelled(rows,"dev",lock["classes"]);hi,hy,_=labelled(rows,"holdout",lock["classes"]);g=component_ids(rows,di);hg=component_ids(rows,hi)
 need(len(set(hg))>=2 and np.any(hy==1) and np.any(hy==0),"insufficient holdout")
 scores=[train_scores(x,di,dy,g,hi) for x in features];a=fusion(scores,lock["weights"][lock["finalist"]]);b=fusion(scores,lock["weights"][lock["baseline"]])
 groups=np.unique(hg);ac=np.stack([counts(hy[hg==v],a[hg==v]) for v in groups]);bc=np.stack([counts(hy[hg==v],b[hg==v]) for v in groups]);rng=np.random.default_rng(seed);dist=[]
 for _ in range(reps):
  i=rng.integers(0,len(groups),len(groups));x=f1(ac[i].sum(0));y=f1(bc[i].sum(0))
  if x is not None and y is not None:dist.append(x-y)
 need(len(dist)>=.99*reps,"bootstrap undefined too often")
 ci=np.quantile(dist,[.025,.975]).tolist();am=metrics(hy,a);bm=metrics(hy,b)
 return {"status":"T02_HOLDOUT_EVALUATED_NOT_RELEASED","finalist":lock["finalist"],"baseline":lock["baseline"],"finalist_metrics":am,"baseline_metrics":bm,"delta":am["micro_f1"]-bm["micro_f1"],"ci95":ci,"groups":len(groups),"margin":margin,"seed":seed,"reps":reps,"valid_reps":len(dist),"verdict":"PRACTICAL_SUPERIORITY_ON_THIS_METRIC" if ci[0]>margin else "PRACTICALLY_INFERIOR_ON_THIS_METRIC" if ci[1]<-margin else "INCONCLUSIVE","limitations":"Within-source grouped holdout, not independent source or full T02. No product decision."}
def main():
 p=argparse.ArgumentParser();p.add_argument("phase",choices=["select","confirm"]);p.add_argument("--manifest",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--report",type=Path,required=True);p.add_argument("--work",type=Path,required=True);p.add_argument("--lock",type=Path);p.add_argument("--policy",type=Path,required=True);a=p.parse_args()
 mh=sha(a.manifest);m=json.loads(a.manifest.read_text());pol=json.loads(a.policy.read_text())
 validate_sample_plan(m)
 need(pol["manifest_sha256"]==mh and pol["verified_label_provenance_review"]=="approved" and pol["frozen"] is True and pol["primary_metric"]=="micro_f1","missing reference policy")
 need(pol["min_dev_groups_per_label_value"]>=5 and 0<=pol["margin"]<=1 and pol["bootstrap_reps"]>=1000,"weak policy")
 state=json.loads((a.out/"state.json").read_text());g=state["stages"]["corpus-gate"];need(g["status"]=="COMPLETE","gate incomplete")
 rows=[x for x in m["rows"] if x["kind"] in ("natural_photo","catalog","document_photo","document_scan","screenshot","synthetic")]
 arms=feature_arms(pol);arr=[];pins={}
 for arm in arms:
  z,h=load_features(a.out,mh,rows,arm);arr.append(z);pins[arm]=h
 identity={"manifest_sha256":mh,"policy_sha256":sha(a.policy),"code_sha256":sha(Path(__file__)),"feature_checkpoints":pins,"numpy":np.__version__}
 fixed={k:pol[k] for k in ("primary_metric","min_dev_groups_per_label_value","margin","bootstrap_reps","seed")}
 if "feature_arms" in pol:fixed["feature_arms"]=list(arms)
 if a.phase=="select":result=select(rows,arr,pol["min_dev_groups_per_label_value"],arms)
 else:
  need(a.lock is not None and pol.get("reviewed_selection_sha256")==sha(a.lock),"holdout not authorized by reviewed selection pin")
  lock=json.loads(a.lock.read_text());need(lock["identity"]["manifest_sha256"]==mh and lock["identity"]["code_sha256"]==identity["code_sha256"] and lock["identity"]["feature_checkpoints"]==pins and lock["locked_policy"]==fixed,"lock changed")
  result=confirm(rows,arr,lock,pol["margin"],pol["seed"],pol["bootstrap_reps"])
 result["identity"]=identity;result["locked_policy"]=fixed
 f=a.work/("T02-"+a.phase+"-"+a.report.stem+".json")
 with f.open("x") as h:json.dump(result,h,indent=2)
 with a.report.open("x") as h:json.dump({"status":result["status"],"complete":True,"artifacts":{str(f.relative_to(a.out)):sha(f)}},h,indent=2)
 return 0
if __name__=="__main__":sys.exit(main())
