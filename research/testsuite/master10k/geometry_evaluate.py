#!/usr/bin/env python3
"""Compare geometry/copy/global features on the same adjudicated relation galleries.
Dev/validation only; no model inference, no final holdout selection.
"""
import argparse,json,sys,itertools
from pathlib import Path
from functools import lru_cache
import numpy as np
from campaign_runner import atomic,contained
from specialist_candidates import need,file_sha
from specialist_run import gate
from geometry_extract import ARMS as GEOMETRY,KINDS
from semantic_probe import ARMS as GLOBAL,feature_arms,load_features
from retrieval_probe import relation_cases,rank_scores,ap_and_recall
def inspect(root,bundle,manifest):
 b=json.loads(bundle.read_text());mh=file_sha(manifest);m=json.loads(manifest.read_text())
 need(b["schema"]=="albumist-geometry-eval-v1" and b["frozen"] is True and b["manifest_sha256"]==mh and b["reference_review"]=="approved","unreviewed geometry evaluation")
 need(m["schema"]=="albumist-master10k-v1" and m["frozen"] is True and sum(x["kind"]=="natural_photo" for x in m["rows"])>=10000,"unapproved manifest")
 for p,h in b["inputs"].items():
  f=contained(root,p);need(f.is_file() and file_sha(f)==h,"input pin mismatch")
 need(b["reference"] in b["inputs"] and b["policy"] in b["inputs"],"missing inputs")
 ref=json.loads(contained(root,b["reference"]).read_text());p=json.loads(contained(root,b["policy"]).read_text())
 need(p["frozen"] is True and p["split"] in ("dev","validation") and p["relation"] in ("copy","edited-copy","same-planar-instance") and type(p["k"])==int and p["k"]>0,"invalid policy")
 need(p["ransac_threshold_normalized"]==.004 and p["min_inliers"]==8 and p["seed"]==32,"fixed geometry policy")
 rows=[x for x in m["rows"] if x["kind"] in KINDS]
 need(ref["relation"]==p["relation"],"mixed relation truth")
 cases=relation_cases(rows,ref,p["split"])
 return b,p,rows,cases
class Cache:
 def __init__(self,out,arm,rows,mh):
  self.arm=arm;self.rows=rows;self.d=out/("T03-geometry-"+arm)
  s=json.loads((out/"state.json").read_text())["stages"]["T03-geometry-"+arm];need(s["status"]=="COMPLETE","incomplete geometry "+arm)
  for p,h in s["evidence"].items():
   f=contained(out,p);need(f.is_file() and file_sha(f)==h,"geometry evidence drift")
  c=json.loads((self.d/"complete.json").read_text());self.identity=c["identity"];need(self.identity["manifest"]==mh and self.identity["arm"]==arm and c["images"]==len(rows),"wrong geometry corpus")
  for i in range(0,len(rows),32):
   f=self.d/f"{i:06d}.npz";j=f.with_suffix(".json");need(all(str(x.relative_to(out)) in s["evidence"] for x in (f,j)),"unreceipted chunk")
   z=json.loads(j.read_text());need(z["identity"]==self.identity and z["sha256"]==file_sha(f) and z["inputs"]==[{"id":x["id"],"sha256":x["sha256"]} for x in rows[i:i+32]],"geometry coverage mismatch")
 @lru_cache(maxsize=32)
 def chunk(self,i):
  with np.load(self.d/f"{i:06d}.npz",allow_pickle=False) as z:return z["points"],z["descriptors"],z["offsets"]
 def get(self,i):
  start=i//32*32;k,d,o=self.chunk(start);j=i-start;return k[o[j]:o[j+1]],d[o[j]:o[j+1]]
def geom(a,b,arm,cv2,policy):
 k,d=a;l,e=b
 if arm=="sscd":
  need(d.shape==e.shape==(1,512),"invalid copy feature");return float(d[0]@e[0])
 if min(len(d),len(e))<policy["min_inliers"]:return 0.
 norm=cv2.NORM_HAMMING if arm=="orb" else cv2.NORM_L2
 if arm!="orb":d=d.astype(np.float32);e=e.astype(np.float32)
 matches=cv2.BFMatcher(norm,crossCheck=True).match(d,e)
 matches=sorted(matches,key=lambda x:(x.distance,x.queryIdx,x.trainIdx))
 if len(matches)<policy["min_inliers"]:return 0.
 x=np.array([k[m.queryIdx] for m in matches],np.float32);y=np.array([l[m.trainIdx] for m in matches],np.float32)
 cv2.setRNGSeed(policy["seed"])
 H,mask=cv2.findHomography(x,y,cv2.RANSAC,policy["ransac_threshold_normalized"],maxIters=2000,confidence=.995)
 if H is None or mask is None or not np.isfinite(H).all():return 0.
 v=mask.ravel().astype(bool);n=int(v.sum())
 if n<policy["min_inliers"]:return 0.
 # Reject near-collinear/degenerate matches by spatial support.
 area=min(cv2.contourArea(cv2.convexHull(x[v])),cv2.contourArea(cv2.convexHull(y[v])))
 return float(n/min(len(d),len(e))*min(1.,area/.1))
def main():
 a=argparse.ArgumentParser()
 for k in ("root","bundle","manifest","out","work","report"):a.add_argument("--"+k,type=Path,required=True)
 a=a.parse_args();b,p,rows,cases=inspect(a.root.resolve(),a.bundle,a.manifest);mh=file_sha(a.manifest);gate(a.out,mh)
 import cv2
 need(cv2.__version__==p["opencv"],"OpenCV drift");cv2.setNumThreads(1)
 arms=feature_arms(p);g=[];pins={}
 for arm in arms:
  z,h=load_features(a.out,mh,rows,arm);g.append(z);pins[arm]=h
 caches=[Cache(a.out,arm,rows,mh) for arm in GEOMETRY]
 names=list(arms)+list(GEOMETRY);weights={n:np.eye(len(names))[i] for i,n in enumerate(names)}
 # All singles and equal-weight pairs; three-way complementary geometry/copy/global.
 for i,j in itertools.combinations(range(len(names)),2):weights[names[i]+"+"+names[j]]=(weights[names[i]]+weights[names[j]])/2
 for n in arms:weights[n+"+sscd+xfeat"]=(weights[n]+weights["sscd"]+weights["xfeat"])/3
 identity={"manifest":mh,"bundle":file_sha(a.bundle),"global":pins,"geometry":{x.arm:x.identity for x in caches},"code":file_sha(Path(__file__)),"opencv":cv2.__version__,"numpy":np.__version__}
 ip=a.work/"identity.json"
 if ip.exists():need(json.loads(ip.read_text())==identity,"evaluation identity drift")
 else:atomic(ip,identity)
 artifacts={str(ip.relative_to(a.out)):file_sha(ip)};stats={n:[] for n in weights}
 import time
 start=time.monotonic()
 for i,c in enumerate(cases):
  q=c["query"];gallery=c["gallery"];ids=np.array([rows[j]["id"] for j in gallery]);f=a.work/f"case-{i:06d}.json";receipt=f.with_suffix(".sha.json")
  if f.exists() and receipt.exists():
   need(json.loads(receipt.read_text())["sha256"]==file_sha(f),"case drift");z=json.loads(f.read_text());need(z["identity"]==identity and z["id"]==c["id"],"case identity drift")
  else:
   if time.monotonic()-start>500:return 75
   scores=[rank_scores(v[gallery]@v[q]) for v in g]
   for cache in caches:
    v=cache.get(q);scores.append(rank_scores(np.array([geom(v,cache.get(int(j)),cache.arm,cv2,p) for j in gallery])))
   scores=np.stack(scores);result={}
   for n,w in weights.items():
    ap,rec=ap_and_recall(w@scores,c["relevance"],ids,p["k"]);result[n]={"ap":ap,"recall_at_k":rec}
   z={"identity":identity,"id":c["id"],"group":c["group"],"gallery_size":len(gallery),"scores":result};atomic(f,z);atomic(receipt,{"sha256":file_sha(f)})
  for n,v in z["scores"].items():stats[n].append({"id":c["id"],"group":c["group"],**v})
  for x in (f,receipt):artifacts[str(x.relative_to(a.out))]=file_sha(x)
 def avg(v):return float(np.mean(v)) if v else None
 results={n:{"mAP":avg([x["ap"] for x in v if x["ap"] is not None]),"recall_at_k":avg([x["recall_at_k"] for x in v if x["recall_at_k"] is not None]),"rows":v} for n,v in stats.items()}
 f=a.work/("results-"+a.report.stem+".json");atomic(f,{"status":"GEOMETRY_EVALUATED_NOT_CONFIRMED","identity":identity,"split":p["split"],"relation":p["relation"],"queries":len(cases),"candidate_count":len(weights),"weights":{n:v.tolist() for n,v in weights.items()},"results":results,"scope":"All judged galleries; no unknown negatives, no full holdout or native claim."});artifacts[str(f.relative_to(a.out))]=file_sha(f)
 with a.report.open("x") as w:json.dump({"status":"GEOMETRY_EVALUATED_NOT_CONFIRMED","complete":True,"artifacts":artifacts},w)
 return 0
if __name__=="__main__":sys.exit(main())
