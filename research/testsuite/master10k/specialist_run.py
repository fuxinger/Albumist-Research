#!/usr/bin/env python3
"""Execute specialist candidates on the entire reviewed applicable case registry.
No truth is supplied to candidate functions. All arms get the same observations.
Resumable per-arm chunks; gate required; no scientific verdict from completion.
"""
import argparse,json,sys,time,platform,math,os
from pathlib import Path
from sample_plan import validate_sample_plan
import numpy as np
from PIL import Image
from specialist_candidates import ARMS,METRICS,Media,predict,need,file_sha
from evaluate_native import evaluate
from campaign_runner import atomic,contained
def inspect(root,bundle,manifest):
 b=json.loads(bundle.read_text());mh=file_sha(manifest)
 need(b["schema"]=="albumist-specialist-v1" and b["frozen"] is True and b["reference_review"]=="approved" and b["observation_review"]=="approved" and b["manifest_sha256"]==mh,"unreviewed specialist contract")
 m=json.loads(manifest.read_text());validate_sample_plan(m)
 for p,h in b["inputs"].items():
  f=contained(root,p);need(f.is_file() and file_sha(f)==h,"input pin mismatch "+p)
 needed=[b["plan"],b["reference"],b["cases"],b["observations"],b["policy"]];need(len(set(needed))==len(needed) and all(p in b["inputs"] for p in needed),"missing independent input file")
 read=lambda p:json.loads(contained(root,p).read_text())
 plan,refs,cases,obs,policy=map(read,needed);task=plan["task"];metric=plan["metric"];split=plan["split"]
 need(task in ARMS and metric in METRICS[task] and split in ("dev","validation"),"unsupported specialist plan")
 need(plan["frozen"] is True and plan["corpus_sha256"]==mh and plan["reference_sha256"]==b["inputs"][b["reference"]] and "plan_sha256" not in plan,"plan pin mismatch")
 need(set(plan["candidate_arms"])==set(ARMS[task]) and len(plan["candidate_arms"])==len(ARMS[task]),"incomplete candidate family")
 need(plan["case_input_sha256"]==b["inputs"][b["cases"]] and plan["observation_sha256"]==b["inputs"][b["observations"]] and plan["policy_sha256"]==b["inputs"][b["policy"]],"observation policy pin mismatch")
 need(policy["frozen"] is True and policy["task"]==task and policy["metric"]==metric,"policy mismatch")
 expected=sorted(plan["case_ids"]);need(bool(expected) and len(set(expected))==len(expected) and sorted(x["id"] for x in cases)==expected==sorted(x["id"] for x in refs),"case coverage mismatch")
 rows={x["id"]:x for x in m["rows"]};ref={x["id"]:x for x in refs};needed_media=set()
 # Inputs and truths are independent files; no label, truth or reference fields in inputs.
 allowed={"id","media_ids","rules","query","invariant"}
 for c in cases:
  need(set(c)<=allowed and c["media_ids"] and len(set(c["media_ids"]))==len(c["media_ids"]),"invalid observable case")
  q=ref[c["id"]];ids=c["media_ids"];need(ids==q["media_ids"] and q["split"]==split and q["adjudicated"] is True,"reference/case mismatch")
  need(all(i in rows and rows[i]["split"]==split and rows[i]["rights_status"]=="approved" and rows[i]["privacy_status"]=="approved" for i in ids),"unapproved media or split")
  need(any(q["group"] in rows[i]["groups"] for i in ids),"reference group unbound")
  needed_media.update(ids)
 need(set(obs)==needed_media,"observation media mismatch")
 for i,v in obs.items():
  need(isinstance(v,dict) and set(v)<={"timestamp","gps","kind","tags","text","eligible","excluded","duration","quality"},"unapproved observable fields")
  if "kind" in v:need(v["kind"]==rows[i]["kind"],"kind mismatch")
 if task=="T11":
  for c in cases:need(set(c["media_ids"])==set(ref[c["id"]]["truth"]),"unjudged search gallery")
 plan["plan_sha256"]=b["inputs"][b["plan"]]
 return b,plan,refs,cases,obs,policy,rows
def gate(out,mh):
 s=json.loads((out/"state.json").read_text())["stages"]["corpus-gate"]
 need(s["status"]=="COMPLETE","input gate incomplete")
 receipts=[p for p in s["evidence"] if Path(p).name.startswith("report-")]
 need(len(receipts)==1,"missing gate receipt")
 p=contained(out,receipts[0]);need(file_sha(p)==s["evidence"][receipts[0]],"gate receipt changed");q=json.loads(p.read_text())
 f=contained(out,q["gate_path"]);need(file_sha(f)==s["evidence"][q["gate_path"]],"gate proof changed")
 g=json.loads(f.read_text());need(g["manifest_sha256"]==mh and g["status"]=="PASS_INPUT_GATE_ONLY" and type(g.get("sample_plan_sha256")) is str and len(g["sample_plan_sha256"])==64 and type(g["kinds"]["natural_photo"]) is int and g["kinds"]["natural_photo"]>0,"gate mismatch")
def execute(root,bundle,manifest,corpus,out,work,report,phase):
 b,plan,refs,cases,obs,pol,rows=inspect(root,bundle,manifest);mh=file_sha(manifest);gate(out,mh)
 task=plan["task"];metric=plan["metric"];arms=plan["candidate_arms"]
 # Runtime pins for optional external executables are part of the frozen policy.
 identity={"bundle":file_sha(bundle),"manifest":mh,"code":{n:file_sha(Path(__file__).with_name(n)) for n in ("specialist_run.py","specialist_candidates.py","evaluate_native.py","portable_media_probe.py")},"runtime":{"python":platform.python_version(),"numpy":np.__version__,"pillow":Image.__version__}}
 ip=work/"identity.json"
 if ip.exists():need(json.loads(ip.read_text())==identity,"specialist execution identity changed")
 else:atomic(ip,identity)
 start=time.monotonic();media=Media(corpus,rows);artifacts={str(ip.relative_to(out)):file_sha(ip)};result=[]
 try:
  for arm in arms:
   d=work/arm;d.mkdir(exist_ok=True);pred=[];extra=[]
   for start_idx in range(0,len(cases),16):
    batch=cases[start_idx:start_idx+16];p=d/f"{start_idx:06d}.json"
    if p.exists():
     obj=json.loads(p.read_text());need(obj["identity"]==identity and obj["arm"]==arm and [x["id"] for x in obj["rows"]]==[x["id"] for x in batch],"stale chunk")
    else:
     if time.monotonic()-start>phase:return 75
     rr=[];details=[]
     for c in batch:
      v,detail=predict(task,metric,arm,c,obs,media,pol)
      rr.append({"id":c["id"],"status":"ok","prediction":v})
      if detail is not None:details.append({"id":c["id"],"detail":detail})
     obj={"identity":identity,"arm":arm,"rows":rr,"details":details};atomic(p,obj)
    pred.extend(obj["rows"]);extra.extend(obj["details"]);artifacts[str(p.relative_to(out))]=file_sha(p)
   ep=d/"execution.json";atomic(ep,{"arm":arm,"complete":True,"manifest_sha256":mh,"plan_sha256":plan["plan_sha256"],"identity":identity,"case_ids":[x["id"] for x in pred],"chunks":{k:v for k,v in artifacts.items() if k.startswith(str(d.relative_to(out))+"/")},"scope":"candidate execution, not release acceptance"})
   pp=d/"predictions.json";prediction={"arm":arm,"plan_sha256":plan["plan_sha256"],"corpus_sha256":mh,"execution_sha256":file_sha(ep),"rows":pred};atomic(pp,prediction)
   if extra:atomic(d/"details.json",extra);artifacts[str((d/"details.json").relative_to(out))]=file_sha(d/"details.json")
   for p in (ep,pp):artifacts[str(p.relative_to(out))]=file_sha(p)
   result.append(evaluate(plan,refs,prediction))
 finally:media.close()
 p=work/("results-"+report.stem+".json");atomic(p,{"status":"SPECIALIST_EVALUATED_NOT_ACCEPTED","task":task,"metric":metric,"split":plan["split"],"case_count":len(cases),"applicable_media":len(obs),"arms":arms,"results":result,"scope":"Every reviewed applicable case, not necessarily every corpus row; narrow classical subtask only. No holdout or native claim."});artifacts[str(p.relative_to(out))]=file_sha(p)
 with report.open("x") as f:json.dump({"status":"SPECIALIST_EVALUATED_NOT_ACCEPTED","complete":True,"artifacts":artifacts},f,indent=2)
 return 0
def main():
 p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--bundle",type=Path,required=True);p.add_argument("--manifest",type=Path,required=True);p.add_argument("--corpus-root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--work",type=Path,required=True);p.add_argument("--report",type=Path,required=True);p.add_argument("--phase-seconds",type=int,default=540);a=p.parse_args()
 need(1<=a.phase_seconds<=650 and a.work.resolve().is_relative_to(a.out.resolve()),"invalid phase/output")
 return execute(a.root.resolve(),a.bundle,a.manifest,a.corpus_root,a.out.resolve(),a.work.resolve(),a.report,a.phase_seconds)
if __name__=="__main__":sys.exit(main())
