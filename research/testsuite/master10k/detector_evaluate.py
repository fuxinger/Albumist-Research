#!/usr/bin/env python3
"""Reviewed restricted detection AP, not the official Open Images challenge metric.
Only fully judged image/category pairs, unknowns ignored, no group-of scoring.
"""
import argparse,json,math,sys
from collections import defaultdict
from pathlib import Path
from campaign_runner import atomic,contained
from specialist_candidates import need,file_sha
from specialist_run import gate
from detector_extract import ARMS,KINDS
from evaluate_native import iou
def inspect(root,bundle,manifest):
 b=json.loads(bundle.read_text());mh=file_sha(manifest);m=json.loads(manifest.read_text())
 need(b["schema"]=="albumist-detection-eval-v1" and b["frozen"] is True and b["manifest_sha256"]==mh and b["reference_review"]=="approved" and b["ontology_review"]=="approved" and b["orientation_review"]=="approved","unreviewed detection bundle")
 need(m["schema"]=="albumist-master10k-v1" and m["frozen"] is True and sum(x["kind"]=="natural_photo" for x in m["rows"])>=10000,"unapproved manifest")
 for p,h in b["inputs"].items():
  f=contained(root,p);need(f.is_file() and file_sha(f)==h,"input pin mismatch")
 need(b["reference"] in b["inputs"] and b["policy"] in b["inputs"],"missing inputs")
 refs=json.loads(contained(root,b["reference"]).read_text());p=json.loads(contained(root,b["policy"]).read_text())
 need(p["frozen"] is True and p["split"] in ("dev","validation") and p["iou_thresholds"]==[.5,.75] and set(p["arms"])==set(ARMS),"unapproved detection metric policy")
 need(type(p["min_positive_groups"])==int and p["min_positive_groups"]>=5 and type(p["min_negative_groups"])==int and p["min_negative_groups"]>=5,"insufficient group support policy")
 rows={x["id"]:x for x in m["rows"] if x["kind"] in KINDS};seen=set();by=defaultdict(list)
 for x in refs:
  k=(x["id"],x["category"]);need(k not in seen and x["id"] in rows,"duplicate/unknown case");seen.add(k);r=rows[x["id"]]
  need(x["split"]==p["split"]==r["split"] and x["sha256"]==r["sha256"] and x["group"] in r["groups"] and x["adjudicated"] is True and x["exhaustive_for_category"] is True and x["orientation_review"]=="approved","unreviewed reference case")
  need(x["state"] in ("positive","negative") and bool(x["boxes"])==(x["state"]=="positive"),"unknown/invalid case")
  need(all(len(v)==4 and 0<=v[0]<v[2]<=1 and 0<=v[1]<v[3]<=1 for v in x["boxes"]),"invalid normalized reference box")
  by[x["category"]].append(x)
 need(bool(by) and set(by)==set(p["categories"]),"category coverage mismatch")
 for c,v in by.items():
  need(len({x["group"] for x in v if x["state"]=="positive"})>=p["min_positive_groups"] and len({x["group"] for x in v if x["state"]=="negative"})>=p["min_negative_groups"],"insufficient group support "+c)
 return b,p,refs,rows
def load(out,arm,rows,mh):
 k="T02-detection-"+arm;s=json.loads((out/"state.json").read_text())["stages"][k];need(s["status"]=="COMPLETE","incomplete detector "+arm);d=out/k
 for p,h in s["evidence"].items():
  f=contained(out,p);need(f.is_file() and file_sha(f)==h,"detector evidence drift")
 c=json.loads((d/"complete.json").read_text());identity=c["identity"];need(identity["manifest"]==mh and identity["arm"]==arm and c["images"]==len(rows),"wrong detector corpus")
 by={}
 for i in range(0,len(rows),16):
  f=d/f"{i:06d}.json";need(str(f.relative_to(out)) in s["evidence"],"unreceipted chunk");z=json.loads(f.read_text());need(z["identity"]==identity,"chunk identity drift")
  for x in z["predictions"]:
   j=x["id"];need(j not in by and j in rows and x["sha256"]==rows[j]["sha256"],"wrong detector row");by[j]=x["detections"]
 need(set(by)==set(rows),"incomplete detector coverage")
 return by,identity
def score(refs,pred,t):
 # Deterministic global confidence ranking, one-to-one matching, duplicate detections FP.
 truth={x["id"]:x["boxes"] for x in refs};category=refs[0]["category"];matched={i:set() for i in truth}
 det=[]
 for i in truth:
  for x in pred[i]:
   if x["category"]==category:det.append((x["score"],i,x["xyxy"]))
 det.sort(key=lambda x:(-x[0],x[1],x[2]));n=sum(map(len,truth.values()));tp=fp=0;precision=[];recall=[]
 for s,i,b in det:
  candidates=[(iou(b,v),j) for j,v in enumerate(truth[i]) if j not in matched[i]]
  v,j=max(candidates,default=(0.,-1))
  if v>=t:matched[i].add(j);tp+=1
  else:fp+=1
  precision.append(tp/(tp+fp));recall.append(tp/n)
 # COCO-style 101-point interpolated precision at fixed IoU, on restricted judged pairs.
 ap=sum(max((p for p,r in zip(precision,recall) if r>=k/100),default=0.) for k in range(101))/101
 return {"AP101":ap,"recall":tp/n,"tp":tp,"fp":fp,"fn":n-tp,"reference_boxes":n,"judged_images":len(truth),"positive_groups":len({x["group"] for x in refs if x["boxes"]}),"negative_groups":len({x["group"] for x in refs if not x["boxes"]})}
def main():
 a=argparse.ArgumentParser()
 for k in ("root","bundle","manifest","out","work","report"):a.add_argument("--"+k,type=Path,required=True)
 a=a.parse_args();b,p,refs,rows=inspect(a.root.resolve(),a.bundle,a.manifest);mh=file_sha(a.manifest);gate(a.out,mh)
 by=defaultdict(list)
 for x in refs:by[x["category"]].append(x)
 results={}
 for arm in ARMS:
  pred,identity=load(a.out,arm,rows,mh);need(set(by)<=set(identity["categories"]),"detector class unavailable")
  thresholds={}
  for t in p["iou_thresholds"]:
   s={c:score(x,pred,t) for c,x in by.items()}
   thresholds[str(t)]={"macro_AP101":sum(v["AP101"] for v in s.values())/len(s),"classes":s}
  results[arm]={"identity":identity,"thresholds":thresholds}
 f=a.work/("results-"+a.report.stem+".json");atomic(f,{"status":"DETECTION_EVALUATED_NOT_CONFIRMED","bundle_sha256":file_sha(a.bundle),"manifest_sha256":mh,"split":p["split"],"judged_pairs":len(refs),"results":results,"scope":"Restricted reviewed exhaustive image-category pairs, not official Open Images mAP; no holdout or native claim."})
 with a.report.open("x") as w:json.dump({"status":"DETECTION_EVALUATED_NOT_CONFIRMED","complete":True,"artifacts":{str(f.relative_to(a.out)):file_sha(f)}},w)
 return 0
if __name__=="__main__":sys.exit(main())
