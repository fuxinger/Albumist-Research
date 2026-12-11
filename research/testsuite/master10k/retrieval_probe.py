#!/usr/bin/env python3
"""T03/T08 retrieval adapters on identical, fully judged reference galleries.
T08 uses verified GLD labels. T03 accepts separately adjudicated duplicate/series relations.
No unlabelled image is treated as a negative. All eligible features already extracted.
"""
import argparse,json,sys
from pathlib import Path
from sample_plan import validate_sample_plan
import numpy as np
from semantic_probe import ARMS,feature_arms,load_features,component_ids,candidates,sha,need
def landmark_cases(rows,split):
 labels_by_split={}
 for x in rows:
  if x["source"]=="gldv2" and x["kind"]=="natural_photo":
   label=str(x.get("label",""));need(bool(label),"missing landmark label")
   need(labels_by_split.setdefault(label,x["split"])==x["split"],"landmark label crosses split")
   need("gld:"+label in x["groups"] or "landmark:"+label in x["groups"],"landmark label not bound to provenance group")
 ix=[i for i,x in enumerate(rows) if x["split"]==split and x["source"]=="gldv2" and x["kind"]=="natural_photo"]
 need(len(ix)>=2 and all(str(rows[i].get("label","")) for i in ix),"missing landmark reference")
 labels=np.array([str(rows[i]["label"]) for i in ix]);g=component_ids(rows,np.array(ix));cases=[]
 for j,i in enumerate(ix):
  k=np.arange(len(ix))!=j;rel=labels[k]==labels[j]
  cases.append({"query":i,"gallery":np.array(ix)[k],"relevance":rel,"group":str(g[j]),"id":rows[i]["id"]})
 return cases
def relation_cases(rows,ref,split):
 index={x["id"]:i for i,x in enumerate(rows)}
 need(ref["frozen"] is True and ref["adjudicated"] is True and ref["task"]=="T03","unreviewed relation labels")
 cs=[];seen=set()
 for x in ref["cases"]:
  if x["split"]!=split:continue
  q=index[x["query"]];ids=list(x["relevance"]);g=np.array([index[v] for v in ids]);rel=np.array([x["relevance"][v] for v in ids])
  need(x["id"] not in seen and q not in g and len(g)>=2 and set(rel.tolist())<={0,1} and x["adjudicated"] is True and len(x["evidence_sha256"])==64,"invalid relation case")
  need(rows[q]["split"]==split and all(rows[i]["split"]==split for i in g),"relation split leakage")
  need(x["group"] in rows[q]["groups"],"unbound relation group")
  seen.add(x["id"]);cs.append({"query":q,"gallery":g,"relevance":rel.astype(bool),"group":x["group"],"id":x["id"]})
 need(bool(cs),"no adjudicated relation cases");return cs
def rank_scores(raw):
 # Exact stable midranks, vectorized tie runs. Same float64 arithmetic as
 # reference; do not approximate ranks or change gallery membership.
 n=len(raw);need(n>=2 and np.isfinite(raw).all(),"invalid score")
 o=np.argsort(raw,kind="stable");v=raw[o]
 starts=np.r_[0,np.flatnonzero(v[1:]!=v[:-1])+1]
 ends=np.r_[starts[1:],n]
 ranks=(starts+ends-1)/(2*(n-1))
 s=np.empty(n);s[o]=np.repeat(ranks,ends-starts)
 return s
def cache(cases,features,rows):
 # All common candidates scored once, reused in fusion.
 for c in cases:
  g=c["gallery"];q=c["query"];score=np.stack([rank_scores(x[g]@x[q]) for x in features])
  yield c,score,np.array([rows[i]["id"] for i in g])
def ap_and_recall(scores,rel,ids,k):
 n=int(np.sum(rel))
 if not n:return None,None
 o=np.lexsort((ids,-scores));v=rel[o];r=np.cumsum(v)
 return float(np.sum((r/np.arange(1,len(v)+1))*v)/n),float(np.sum(v[:k])/n)
def evaluate(cases,features,rows,weights,k):
 stats={x:[] for x in weights};counts={"queries":len(cases),"no_positive":0,"judged_pairs":0}
 for c,sc,ids in cache(cases,features,rows):
  counts["judged_pairs"]+=len(ids);counts["no_positive"]+=not bool(c["relevance"].any())
  for name,w in weights.items():
   ap,rec=ap_and_recall(np.asarray(w)@sc,c["relevance"],ids,k)
   stats[name].append({"id":c["id"],"group":c["group"],"ap":ap,"recall_at_k":rec})
 def mean(v):return float(np.mean(v)) if v else None
 return {name:{"mAP":mean([x["ap"] for x in rr if x["ap"] is not None]),"recall_at_k":mean([x["recall_at_k"] for x in rr if x["recall_at_k"] is not None]),"defined_queries":sum(x["ap"] is not None for x in rr),**counts,"rows":rr} for name,rr in stats.items()}
def selection(dev,val,features,rows,k,shortlist,arms=ARMS):
 need(len(features)==len(arms),"feature family coverage")
 need(shortlist>=2,"invalid shortlist")
 need(not {x["group"] for x in dev}&{x["group"] for x in val},"group leakage")
 w=candidates(arms);d=evaluate(dev,features,rows,w,k)
 def ranked(m):
  need(all(x["mAP"] is not None for x in m.values()),"undefined retrieval metric")
  return sorted(m,key=lambda a:(-m[a]["mAP"],a))
 order=ranked(d);base=next(a for a in order if a in arms);chosen=list(dict.fromkeys(order[:shortlist]+[base]));v=evaluate(val,features,rows,{x:w[x] for x in chosen},k);final=ranked(v)[0]
 return {"status":"RETRIEVAL_VALIDATION_SELECTED_NOT_CONFIRMED","weights":w,"baseline":base,"finalist":final,"k":k,"dev":d,"validation":v,"dev_groups":sorted({x["group"] for x in dev}),"validation_groups":sorted({x["group"] for x in val}),"scope":"Judged galleries only, no unlabelled negatives; rank fusion; no full product acceptance."}
def confirm(holdout,features,rows,lock,margin,seed,reps):
 need(lock["status"]=="RETRIEVAL_VALIDATION_SELECTED_NOT_CONFIRMED" and not {x["group"] for x in holdout}&set(lock["dev_groups"]+lock["validation_groups"]),"holdout leak")
 a,b=lock["finalist"],lock["baseline"];v=evaluate(holdout,features,rows,{x:lock["weights"][x] for x in set([a,b])},lock["k"])
 delta={}
 for x,y in zip(v[a]["rows"],v[b]["rows"]):
  need(x["id"]==y["id"] and x["group"]==y["group"],"unpaired query")
  if x["ap"] is not None:delta.setdefault(x["group"],[]).append(x["ap"]-y["ap"])
 need(len(delta)>=2,"insufficient independent groups")
 g=np.array([[sum(z),len(z)] for z in delta.values()]);rng=np.random.default_rng(seed);dist=[]
 for _ in range(reps):
  z=g[rng.integers(0,len(g),len(g))].sum(0);dist.append(z[0]/z[1])
 ci=np.quantile(dist,[.025,.975]).tolist()
 return {"status":"RETRIEVAL_HOLDOUT_EVALUATED_NOT_RELEASED","finalist":a,"baseline":b,"holdout":v,"delta":v[a]["mAP"]-v[b]["mAP"],"ci95":ci,"groups":len(g),"margin":margin,"seed":seed,"reps":reps,"verdict":"PRACTICAL_SUPERIORITY_ON_THIS_METRIC" if ci[0]>margin else "PRACTICALLY_INFERIOR_ON_THIS_METRIC" if ci[1]<-margin else "INCONCLUSIVE","scope":"Judged-gallery metric only. Source-independent and native checks separate."}
def main():
 p=argparse.ArgumentParser();p.add_argument("task",choices=["T03","T08"]);p.add_argument("phase",choices=["select","confirm"]);p.add_argument("--manifest",type=Path,required=True);p.add_argument("--policy",type=Path,required=True);p.add_argument("--reference",type=Path);p.add_argument("--lock",type=Path);p.add_argument("--out",type=Path,required=True);p.add_argument("--work",type=Path,required=True);p.add_argument("--report",type=Path,required=True);a=p.parse_args()
 mh=sha(a.manifest);m=json.loads(a.manifest.read_text());pol=json.loads(a.policy.read_text())
 validate_sample_plan(m)
 need(pol["frozen"] is True and pol["manifest_sha256"]==mh and pol["task"]==a.task and pol["reference_review"]=="approved" and pol["primary_metric"]=="mAP","unapproved reference")
 need(isinstance(pol["k"],int) and pol["k"]>0 and pol["shortlist"]>=2 and 0<=pol["margin"]<=1 and pol["reps"]>=1000,"bad policy")
 state=json.loads((a.out/"state.json").read_text());need(state["stages"]["corpus-gate"]["status"]=="COMPLETE","input gate incomplete")
 rows=[x for x in m["rows"] if x["kind"] in ("natural_photo","catalog","document_photo","document_scan","screenshot","synthetic")]
 # Explicit source/reference contract; T03 is not created from similarity scores.
 ref=None
 if a.task=="T03":
  need(a.reference is not None and pol["reference_sha256"]==sha(a.reference),"reference pin mismatch")
  ref=json.loads(a.reference.read_text());need(ref["manifest_sha256"]==mh,"reference corpus mismatch")
 def cases(s):
  result=landmark_cases(rows,s) if a.task=="T08" else relation_cases(rows,ref,s)
  # Bind bootstrap groups globally to overlap-connected corpus groups, not per-split ordinal numbers.
  ix=np.arange(len(rows));group=component_ids(rows,ix)
  for c in result:
   need(all(group[i]==group[c["query"]] for i in c["gallery"][c["relevance"]]),"positive relation crosses independent group")
   c["group"]=str(group[c["query"]])
  return result
 arms=feature_arms(pol);features=[];pins={}
 for arm in arms:
  z,h=load_features(a.out,mh,rows,arm);features.append(z);pins[arm]=h
 identity={"manifest":mh,"code":sha(Path(__file__)),"semantic_loader":sha(Path(__file__).with_name("semantic_probe.py")),"feature_checkpoints":pins,"reference":sha(a.reference) if a.reference else None,"task":a.task,"numpy":np.__version__}
 fixed={k:pol[k] for k in ("k","shortlist","margin","reps","seed","primary_metric")}
 if "feature_arms" in pol:fixed["feature_arms"]=list(arms)
 if a.phase=="select":result=selection(cases("dev"),cases("validation"),features,rows,pol["k"],pol["shortlist"],arms)
 else:
  need(a.lock is not None and pol["reviewed_selection_sha256"]==sha(a.lock),"holdout not authorized")
  lock=json.loads(a.lock.read_text());need(lock["identity"]==identity and lock["locked_policy"]==fixed,"lock mismatch")
  result=confirm(cases("holdout"),features,rows,lock,pol["margin"],pol["seed"],pol["reps"])
 result["identity"]=identity;result["locked_policy"]=fixed
 f=a.work/(a.task+"-"+a.phase+"-"+a.report.stem+".json")
 with f.open("x") as h:json.dump(result,h,indent=2)
 with a.report.open("x") as h:json.dump({"status":result["status"],"complete":True,"artifacts":{str(f.relative_to(a.out)):sha(f)}},h,indent=2)
 return 0
if __name__=="__main__":sys.exit(main())
