#!/usr/bin/env python3
"""Bind a frozen reviewed prediction bundle to the existing common evaluator.
Supports T01--T14 as metric execution, not generation of native or specialist predictions.
Development/validation only: confirmatory plans require separate reviewed lock.
"""
import argparse,json,hashlib,subprocess,sys
from pathlib import Path
from campaign_runner import digest,contained
def need(x,msg):
 if not x:raise ValueError(msg)
def inspect(root,bundle,manifest):
 b=json.loads(bundle.read_text());mh=digest(manifest)
 need(b["schema"]=="albumist-reviewed-evaluation-v1" and b["frozen"] is True and b["reference_review"]=="approved" and b["manifest_sha256"]==mh,"bundle not reviewed")
 need(b["task"] in [f"T{i:02d}" for i in range(1,15)] and b["split"] in ("dev","validation"),"unsupported evaluation phase")
 need(isinstance(b["inputs"],dict) and len(b["inputs"])>=3,"missing input pins")
 for p,h in b["inputs"].items():
  f=contained(root,p);need(f.is_file() and digest(f)==h,"bundle pin mismatch "+p)
 needed=[b["plan"],b["reference"],*b["predictions"].values()]
 need(len(b["predictions"])>=2 and len(set(needed))==len(needed) and all(p in b["inputs"] for p in needed),"missing or duplicate bundle files")
 plan=json.loads(contained(root,b["plan"]).read_text())
 need("plan_sha256" not in plan and plan["task"]==b["task"] and plan["split"]==b["split"] and plan["corpus_sha256"]==mh and plan["frozen"] is True,"plan identity mismatch")
 need(plan["reference_sha256"]==b["inputs"][b["reference"]],"reference pin mismatch")
 need(set(plan["candidate_arms"])==set(b["predictions"]) and len(plan["candidate_arms"])==len(b["predictions"]),"candidate set differs from plan")
 m=json.loads(manifest.read_text());need(m["schema"]=="albumist-master10k-v1" and m["frozen"] is True and sum(x["kind"]=="natural_photo" for x in m["rows"])>=10000,"unapproved manifest")
 rows={x["id"]:x for x in m["rows"]};refs=json.loads(contained(root,b["reference"]).read_text())
 for x in refs:
  need(isinstance(x["media_ids"],list) and bool(x["media_ids"]) and len(set(x["media_ids"]))==len(x["media_ids"]),"missing case media")
  need(all(i in rows and rows[i]["split"]==b["split"] for i in x["media_ids"]),"reference crosses split or unknown media")
  need(any(x["group"] in rows[i]["groups"] for i in x["media_ids"]),"reference group unbound")
 for arm,p in b["predictions"].items():
  q=json.loads(contained(root,p).read_text());need(q["arm"]==arm and q["execution_receipt"] in b["inputs"] and q["execution_sha256"]==b["inputs"][q["execution_receipt"]],"prediction execution pin missing")
  receipt=json.loads(contained(root,q["execution_receipt"]).read_text())
  need(receipt["arm"]==arm and receipt["manifest_sha256"]==mh and receipt["plan_sha256"]==b["inputs"][b["plan"]] and receipt["complete"] is True,"execution evidence mismatch")
 return b
def main():
 p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--bundle",type=Path,required=True);p.add_argument("--manifest",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--work",type=Path,required=True);p.add_argument("--report",type=Path,required=True);a=p.parse_args()
 root=a.root.resolve();b=inspect(root,a.bundle,a.manifest)
 state=json.loads((a.out/"state.json").read_text());need(state["stages"]["corpus-gate"]["status"]=="COMPLETE","input gate incomplete")
 from evaluate_native import evaluate
 read=lambda p:json.loads(contained(root,p).read_text())
 plan=read(b["plan"]);plan["plan_sha256"]=digest(contained(root,b["plan"]))
 result={"status":"REVIEWED_PREDICTIONS_EVALUATED_NOT_ACCEPTED","task":b["task"],"split":b["split"],"results":[evaluate(plan,read(b["reference"]),read(p)) for p in b["predictions"].values()],"bundle_sha256":digest(a.bundle),"engine_sha256":digest(Path(__file__).with_name("evaluate_native.py"))}
 f=a.work/("evaluation-"+a.report.stem+".json")
 with f.open("x") as h:json.dump(result,h,indent=2)
 with a.report.open("x") as h:json.dump({"status":result["status"],"complete":True,"artifacts":{str(f.relative_to(a.out)):digest(f)}},h,indent=2)
 return 0
if __name__=="__main__":sys.exit(main())
