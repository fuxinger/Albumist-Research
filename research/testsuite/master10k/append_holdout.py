#!/usr/bin/env python3
"""Append reviewed holdout stages without repeating finished feature extraction.
Requires exact original registry and evidence-pinned development/validation lock.
No automatic holdout authorization; never modifies an existing stage.
"""
import argparse,fcntl,hashlib,json
from pathlib import Path
from campaign_runner import digest,atomic,order,contained
def need(x,msg):
 if not x:raise ValueError(msg)
def identity(reg):return hashlib.sha256(json.dumps(reg,sort_keys=True).encode()).hexdigest()
def append_stage(old,state,root,out,task,policy_path):
 need(state["registry_sha256"]==identity(old),"old registry does not match state")
 need(task in ("T02","T03","T08"),"unsupported holdout branch")
 name="T02-verified-label-selection" if task=="T02" else task+"-retrieval-selection"
 by={x["id"]:x for x in old["stages"]};need(name in by and by[name]["kind"]=="command","selection not executable")
 need(task+"-holdout" not in by,"holdout already registered")
 rec=state["stages"][name];need(rec["status"]=="COMPLETE","selection not completed")
 evidence=rec["evidence"]
 files=[p for p in evidence if Path(p).name.startswith(task+"-select-") and p.endswith(".json")]
 need(len(files)==1,"missing selected result")
 lock=contained(out,files[0]);need(digest(lock)==evidence[files[0]],"selection artifact changed")
 pol=json.loads(policy_path.read_text());need(pol["frozen"] is True and pol["reviewed_selection_sha256"]==digest(lock),"selection not reviewed")
 # Find the exact original selection command's policy and manifest via pinned paths.
 prev=by[name];args=list(prev["args"]);i=args.index("--policy")+1;original=contained(root,args[i].removeprefix("@ROOT@/"))
 need(policy_path.resolve()!=original.resolve(),"reviewed policy must be a separate immutable file")
 need(digest(original)==prev["inputs"][str(original.relative_to(root))],"original policy changed")
 oldpol=json.loads(original.read_text())
 fixed=("primary_metric","min_dev_groups_per_label_value","margin","bootstrap_reps","seed") if task=="T02" else ("k","shortlist","margin","reps","seed","primary_metric")
 need(all(pol[k]==oldpol[k] for k in fixed) and pol.get("feature_arms")==oldpol.get("feature_arms"),"holdout policy changed after selection")
 need(pol["manifest_sha256"]==oldpol["manifest_sha256"],"corpus changed")
 rel=str(policy_path.relative_to(root));args[i]="@ROOT@/"+rel;args[0 if task=="T02" else 1]="confirm"
 args+=["--lock",str(lock)]
 inputs=dict(prev["inputs"]);inputs[rel]=digest(policy_path)
 if task=="T03":need(pol["reference_sha256"]==oldpol["reference_sha256"],"reference changed")
 stage={**prev,"id":task+"-holdout","depends":[name,*prev["depends"]],"args":args,"inputs":inputs,"report_status":"T02_HOLDOUT_EVALUATED_NOT_RELEASED" if task=="T02" else "RETRIEVAL_HOLDOUT_EVALUATED_NOT_RELEASED"}
 new={**old,"stages":[*old["stages"],stage]};order(new["stages"])
 return new
def main():
 p=argparse.ArgumentParser();p.add_argument("--registry",type=Path,required=True);p.add_argument("--new-registry",type=Path,required=True);p.add_argument("--root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--task",choices=["T02","T03","T08"],required=True);p.add_argument("--reviewed-policy",type=Path,required=True);a=p.parse_args()
 root=a.root.resolve();out=a.out.resolve();policy=a.reviewed_policy.resolve();need(policy.is_relative_to(root),"policy outside pinned root")
 need(a.new_registry.resolve()!=a.registry.resolve() and not a.new_registry.exists(),"new registry path required")
 with (out/"writer.lock").open("a") as f:
  fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
  sf=out/"state.json";state=json.loads(sf.read_text());old=json.loads(a.registry.read_text())
  new=append_stage(old,state,root,out,a.task,policy)
  # New file first: if interrupted before state write, original registry still works.
  with a.new_registry.open("x") as h:json.dump(new,h,indent=2)
  state.setdefault("registry_history",[]).append({"prior_sha256":state["registry_sha256"],"new_sha256":identity(new),"added_stage":a.task+"-holdout"})
  state["registry_sha256"]=identity(new);state["complete"]=False;atomic(sf,state)
 print(json.dumps({"status":"REVIEWED_HOLDOUT_APPENDED_NOT_EXECUTED","registry_sha256":identity(new),"stage":a.task+"-holdout"}))
if __name__=="__main__":main()
