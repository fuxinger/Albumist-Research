#!/usr/bin/env python3
"""Bridge reviewed corpus gate and pinned feature adapters to campaign_runner.
No synthetic input accepted as a real campaign by this wrapper's caller.
"""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
from sample_plan import validate_gate
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(x,msg):
 if not x:raise ValueError(msg)
def write(p,x):
 with p.open("x") as f:json.dump(x,f,indent=2,sort_keys=True)
def main():
 p=argparse.ArgumentParser();p.add_argument("stage",choices=["gate","resnet50","dinov2","siglip2","classical","tinyclip"]);p.add_argument("--manifest",type=Path,required=True);p.add_argument("--corpus-root",type=Path,required=True);p.add_argument("--work",type=Path,required=True);p.add_argument("--report",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--phase-seconds",type=int,default=540);p.add_argument("--model-policy",type=Path);a=p.parse_args()
 here=Path(__file__).resolve().parent
 manifest=a.manifest.resolve();out=a.out.resolve();work=a.work.resolve();mh=sha(manifest)
 need(work.is_relative_to(out) and a.report.resolve().is_relative_to(work),"invalid output paths")
 if a.stage=="gate":
  gate=work/"gate.json"
  if gate.exists():gate=work/("gate-"+a.report.stem+".json")
  rc=subprocess.run([sys.executable,str(here/"input_gate.py"),"--manifest",str(manifest),"--root",str(a.corpus_root),"--out",str(gate)]).returncode
  if rc:return rc
  g=json.loads(gate.read_text());validate_gate(json.loads(manifest.read_text()),g,mh)
  write(a.report,{"status":"PASS_INPUT_GATE_ONLY","complete":True,"manifest_sha256":mh,"gate_path":str(gate.relative_to(out)),"artifacts":{str(gate.relative_to(out)):sha(gate)}});return 0
 state=json.loads((out/"state.json").read_text());g=state["stages"]["corpus-gate"];need(g["status"]=="COMPLETE","gate dependency incomplete")
 reports=[out/f for f in g["evidence"] if Path(f).name.startswith("report-")]
 need(len(reports)==1,"missing gate receipt")
 receipt=json.loads(reports[0].read_text());gate=out/receipt["gate_path"]
 need(sha(gate)==g["evidence"][receipt["gate_path"]] and receipt["manifest_sha256"]==mh,"gate evidence mismatch")
 features=work/"features";features.mkdir(exist_ok=True)
 prefix=[sys.executable,str(here/"extract_classical.py")] if a.stage=="classical" else [sys.executable,str(here/"extract_approved.py"),a.stage]
 if a.stage=="tinyclip":
  need(a.model_policy is not None,"TinyCLIP needs reviewed policy");prefix+=["--model-policy",str(a.model_policy)]
 else:need(a.model_policy is None,"unexpected model policy")
 rc=subprocess.run(prefix+["--manifest",str(manifest),"--gate",str(gate),"--root",str(a.corpus_root),"--out",str(features),"--phase-seconds",str(a.phase_seconds)]).returncode
 if rc:return rc
 candidates=list(features.glob(a.stage+"-*/checkpoint.json"))
 need(len(candidates)==1,"ambiguous runtime identities; isolate run")
 checkpoint=candidates[0];c=json.loads(checkpoint.read_text());rows=[x for x in json.loads(manifest.read_text())["rows"] if x["kind"] in ("natural_photo","catalog","document_photo","document_scan","screenshot","synthetic")]
 need(c["complete"] is True and c["arm"]==a.stage and c["manifest_sha256"]==mh and c["total"]==len(rows)==c["processed"],"incomplete feature coverage")
 artifacts={str(checkpoint.relative_to(out)):sha(checkpoint)};cursor=0
 for chunk in c["chunks"]:
  n=chunk["count"];need(n>0 and chunk["start"]==cursor and chunk["input_sha256"]==[x["sha256"] for x in rows[cursor:cursor+n]],"feature coverage mismatch")
  p=checkpoint.parent/f"{cursor:06d}.npy";q=checkpoint.parent/f"{cursor:06d}.json"
  ph=sha(p);qh=sha(q)
  need(ph==chunk["feature_sha256"] and json.loads(q.read_text())==chunk,"chunk receipt mismatch")
  artifacts[str(p.relative_to(out))]=ph;artifacts[str(q.relative_to(out))]=qh
  cursor+=n
 need(cursor==len(rows),"missing feature rows")
 write(a.report,{"status":"COMPLETE_FEATURE_EXTRACTION_ONLY","complete":True,"arm":a.stage,"manifest_sha256":mh,"processed":cursor,"artifacts":artifacts});return 0
if __name__=="__main__":sys.exit(main())
