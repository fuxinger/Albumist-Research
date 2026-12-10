#!/usr/bin/env python3
"""Trainable downstream heads over identical full-corpus frozen embeddings.
T03/04/05/06/08/10 selected supervised subtasks; dev fit only, validation evaluation.
No native claim or confirmatory holdout; a reviewed final lock remains required.
"""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
from semantic_probe import ARMS,feature_arms,load_features,candidates,sha,need,component_ids
from evaluate_native import evaluate
from campaign_runner import contained,atomic
from specialist_run import gate
TASKS={"T03":("binary",),"T04":("binary","spearman"),"T05":("preference","spearman"),"T06":("multilabel",),"T08":("binary",),"T10":("binary","multilabel")}
def design(z,ids,index,metric,pair):
 if pair:
  need(len(ids)==2,"pair case required");a,b=[z[index[i]] for i in ids]
  return a-b if metric=="preference" else np.concatenate([abs(a-b),[float(a@b)]])
 need(len(ids)==1,"single image case required");return z[index[ids[0]]]
def label_matrix(ref,metric):
 t=[x["truth"] for x in ref]
 if metric=="multilabel":
  n=len(t[0]);need(n>0 and all(isinstance(x,list) and len(x)==n for x in t),"invalid label width")
 else:t=[[x] for x in t]
 need(all(x is None or type(x) in (float,int) and math.isfinite(x) for a in t for x in a),"invalid reference value")
 if metric in ("binary","multilabel"):need(all(x is None or x in (0,1) for a in t for x in a),"invalid binary truth")
 if metric=="preference":need(all(x is None or x in (-1,0,1) for a in t for x in a),"invalid pair truth")
 return np.array([[np.nan if x is None else float(x) for x in a] for a in t],dtype=np.float64)
def ridge(x,y,groups,z,alpha,min_groups,metric):
 # Group-balanced ridge with unpenalized intercept. Solve smaller primal/dual system.
 scores=[];supported=[]
 for j in range(y.shape[1]):
  mask=np.isfinite(y[:,j]);g=groups[mask];v=y[mask,j];a=x[mask]
  sufficient=len(set(g))>=min_groups and len(set(v))>=2
  if metric in ("binary","multilabel"):sufficient &= all(len(set(g[v==k]))>=min_groups for k in (0,1))
  if not sufficient:scores.append(np.full(len(z),np.nan));supported.append(False);continue
  _,inv,count=np.unique(g,return_inverse=True,return_counts=True);w=1./count[inv];w=w/w.sum();xm=w@a;ym=w@v
  a=(a-xm)*np.sqrt(w[:,None]);b=(v-ym)*np.sqrt(w)
  if a.shape[0]<a.shape[1]:beta=a.T@np.linalg.solve(a@a.T+alpha*np.eye(a.shape[0]),b)
  else:beta=np.linalg.solve(a.T@a+alpha*np.eye(a.shape[1]),a.T@b)
  pred=(z-xm)@beta+ym
  if metric in ("binary","multilabel"):pred=np.clip(pred,0,1)
  elif metric=="preference":pred=np.clip(pred,-1,1)
  scores.append(pred);supported.append(True)
 return np.stack(scores,axis=1),supported
def predictions(score,metric,tie):
 out=[]
 for row in score:
  if metric=="multilabel":out.append([None if not np.isfinite(v) else int(v>=.5) for v in row])
  else:
   v=row[0]
   if not np.isfinite(v):out.append(None)
   elif metric=="binary":out.append(int(v>=.5))
   elif metric=="preference":out.append(1 if v>tie else -1 if v<-tie else 0)
   else:out.append(float(v))
 return out
def fit_all(features,dev,val,index,groups,metric,pair,policy):
 y=label_matrix(dev,metric);all_scores=[];support=None
 for z in features:
  x=np.array([design(z,c["media_ids"],index,metric,pair) for c in dev],dtype=np.float64);v=np.array([design(z,c["media_ids"],index,metric,pair) for c in val],dtype=np.float64)
  pred,s=ridge(x,y,groups,v,policy["ridge_alpha"],policy["min_groups"],metric)
  if support is None:support=s
  else:need(s==support,"candidate class support differs")
  all_scores.append(pred)
 need(any(support),"no supported downstream targets")
 return all_scores,support
def inspect(root,bundle,manifest):
 b=json.loads(bundle.read_text());mh=sha(manifest)
 need(b["schema"]=="albumist-supervised-head-v1" and b["frozen"] is True and b["reference_review"]=="approved" and b["manifest_sha256"]==mh,"unreviewed learned contract")
 m=json.loads(manifest.read_text());need(m["schema"]=="albumist-master10k-v1" and m["frozen"] is True and sum(x["kind"]=="natural_photo" for x in m["rows"])>=10000,"unapproved manifest")
 for p,h in b["inputs"].items():
  f=contained(root,p);need(f.is_file() and sha(f)==h,"input pin mismatch")
 needed=[b["plan"],b["dev_reference"],b["validation_reference"],b["policy"]];need(len(set(needed))==4 and all(k in b["inputs"] for k in needed),"missing pinned references")
 read=lambda p:json.loads(contained(root,p).read_text());plan,dev,val,pol=map(read,needed)
 task=plan["task"];metric=plan["metric"];need(task in TASKS and metric in TASKS[task],"unsupported head task")
 need(plan["frozen"] is True and plan["split"]=="validation" and plan["corpus_sha256"]==mh and plan["reference_sha256"]==b["inputs"][b["validation_reference"]] and plan["dev_reference_sha256"]==b["inputs"][b["dev_reference"]] and plan["policy_sha256"]==b["inputs"][b["policy"]] and "plan_sha256" not in plan,"plan pin mismatch")
 need(set(plan["candidate_arms"])==set(candidates(feature_arms(pol))) and len(plan["candidate_arms"])==len(candidates(feature_arms(pol))),"all candidate variants required")
 need(pol["frozen"] is True and 0<pol["ridge_alpha"]<=10 and type(pol["min_groups"])==int and pol["min_groups"]>=5 and 0<=pol["tie_margin"]<=1 and type(pol["pair"])==bool,"invalid fixed policy")
 need(not (metric=="preference" and not pol["pair"]),"pair preference requires pair")
 rows=[x for x in m["rows"] if x["kind"] in ("natural_photo","catalog","document_photo","document_scan","screenshot","synthetic")];idx={x["id"]:i for i,x in enumerate(rows)};g=component_ids(rows,np.arange(len(rows)));group_sets=[]
 for cases,split,expected in [(dev,"dev",plan["dev_case_ids"]),(val,"validation",plan["case_ids"])]:
  need(bool(expected) and len(set(expected))==len(expected) and sorted(expected)==sorted(x["id"] for x in cases),"incomplete case registry")
  gs=[]
  for c in cases:
   ids=c["media_ids"];need(len(ids)==(2 if pol["pair"] else 1) and len(set(ids))==len(ids) and all(i in idx and rows[idx[i]]["split"]==split for i in ids),"case split/media mismatch")
   need(c["split"]==split and c["adjudicated"] is True and any(c["group"] in rows[idx[i]]["groups"] for i in ids),"unreviewed case group")
   # Every pair is grouped as one independent unit; cross-component pairs not accepted.
   gg={int(g[idx[i]]) for i in ids};need(len(gg)==1,"pair crosses independent group");gs.append(next(iter(gg)))
  group_sets.append(np.array(gs))
 need(not set(group_sets[0])&set(group_sets[1]),"dev/validation group leakage")
 plan["plan_sha256"]=b["inputs"][b["plan"]]
 return b,plan,dev,val,pol,rows,idx,group_sets[0]
def main():
 p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--bundle",type=Path,required=True);p.add_argument("--manifest",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--work",type=Path,required=True);p.add_argument("--report",type=Path,required=True);a=p.parse_args()
 b,plan,dev,val,pol,rows,idx,groups=inspect(a.root.resolve(),a.bundle,a.manifest);mh=sha(a.manifest);gate(a.out,mh)
 arms=feature_arms(pol);features=[];pins={}
 for arm in arms:
  z,h=load_features(a.out,mh,rows,arm);features.append(z);pins[arm]=h
 scores,support=fit_all(features,dev,val,idx,groups,plan["metric"],pol["pair"],pol);weights=candidates(arms)
 identity={"bundle":sha(a.bundle),"manifest":mh,"features":pins,"code":sha(Path(__file__)),"loader":sha(Path(__file__).with_name("semantic_probe.py")),"numpy":np.__version__}
 artifacts={};results=[]
 for arm,w in weights.items():
  # Ignore zero-weight arms to avoid 0*NaN; unsupported targets remain unknown.
  score=sum(float(v)*s for v,s in zip(w,scores) if v)
  pred=predictions(score,plan["metric"],pol["tie_margin"])
  p=a.work/(arm.replace(":","_").replace("+","_")+"-scores.json")
  atomic(p,{"arm":arm,"weights":w,"supported_targets":support,"scores":[[None if not np.isfinite(v) else float(v) for v in row] for row in score],"case_ids":plan["case_ids"],"actual_case_order":[x["id"] for x in val],"identity":identity})
  artifacts[str(p.relative_to(a.out))]=sha(p)
  result=evaluate(plan,val,{"arm":arm,"plan_sha256":plan["plan_sha256"],"corpus_sha256":mh,"execution_sha256":sha(p),"rows":[{"id":x["id"],"status":"abstain" if v is None else "ok","prediction":v} for x,v in zip(val,pred)]})
  results.append(result)
 f=a.work/("results-"+a.report.stem+".json");atomic(f,{"status":"LEARNED_HEAD_VALIDATION_EVALUATED_NOT_CONFIRMED","task":plan["task"],"identity":identity,"fit_cases":len(dev),"validation_cases":len(val),"supported_targets":support,"results":results,"scope":"Frozen embeddings; dev-only supervised fit, all frozen single/fusion candidates, validation only. Not a complete specialist comparison or native test."});artifacts[str(f.relative_to(a.out))]=sha(f)
 with a.report.open("x") as h:json.dump({"status":"LEARNED_HEAD_VALIDATION_EVALUATED_NOT_CONFIRMED","complete":True,"artifacts":artifacts},h)
 return 0
if __name__=="__main__":sys.exit(main())
