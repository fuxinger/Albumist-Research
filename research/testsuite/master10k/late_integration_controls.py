import tempfile,json,subprocess,sys
from pathlib import Path
from append_holdout import append_stage,identity
from evaluate_bundle import inspect
from campaign_runner import digest
from retrieval_probe import landmark_cases
checks=[]
def ck(n,x):
 assert x,n
 checks.append(n)
def reject(n,fn):
 try:fn()
 except Exception:checks.append(n);return
 raise AssertionError(n)
with tempfile.TemporaryDirectory() as d:
 base=Path(d);root=base/"root";root.mkdir();out=base/"out";out.mkdir()
 def wr(path,x):
  path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(x));return path
 h="a"*64;oldp={"primary_metric":"micro_f1","min_dev_groups_per_label_value":5,"margin":.02,"bootstrap_reps":1000,"seed":32,"manifest_sha256":h,"frozen":True}
 op=wr(root/"old.json",oldp);lock=wr(out/"T02-verified-label-selection/T02-select-report-1.json",{"status":"T02_VALIDATION_SELECTED_NOT_CONFIRMED"})
 p=wr(root/"review.json",{**oldp,"reviewed_selection_sha256":digest(lock)})
 s={"id":"T02-verified-label-selection","kind":"command","depends":[],"script":"probe.py","inputs":{"old.json":digest(op),"probe.py":h},"args":["select","--policy","@ROOT@/old.json"],"report_status":"T02_VALIDATION_SELECTED_NOT_CONFIRMED"}
 old={"stages":[s]};state={"registry_sha256":identity(old),"stages":{s["id"]:{"status":"COMPLETE","evidence":{str(lock.relative_to(out)):digest(lock)}}}}
 new=append_stage(old,state,root,out,"T02",p)
 ck("old selection unchanged",new["stages"][0]==s)
 ck("reviewed lock pinned and holdout connected",new["stages"][-1]["args"]==["confirm","--policy","@ROOT@/review.json","--lock",str(lock)] and new["stages"][-1]["depends"]==[s["id"]])
 wr(p,{**oldp,"margin":.01,"reviewed_selection_sha256":digest(lock)})
 reject("post-selection margin changes",lambda:append_stage(old,state,root,out,"T02",p))
 wr(p,{**oldp,"reviewed_selection_sha256":"b"*64})
 reject("unreviewed selection",lambda:append_stage(old,state,root,out,"T02",p))
 # Minimal metadata fixture only; not a real corpus or gate result.
 manifest=wr(root/"manifest.json",{"schema":"albumist-master10k-v1","frozen":True,"rows":[{"id":str(i),"kind":"natural_photo","split":"dev","groups":[f"g{i}"]} for i in range(10000)]})
 ref=wr(root/"reference.json",[{"id":"c","truth":1,"split":"dev","group":"g0","adjudicated":True,"evidence_sha256":h,"media_ids":["0"]}])
 plan=wr(root/"plan.json",{"task":"T03","metric":"binary","split":"dev","frozen":True,"corpus_sha256":digest(manifest),"reference_sha256":digest(ref),"candidate_arms":["a","b"],"case_ids":["c"]})
 inputs={"reference.json":digest(ref),"plan.json":digest(plan)};pred={}
 for arm in ["a","b"]:
  rec=wr(root/(arm+"-receipt.json"),{"arm":arm,"manifest_sha256":digest(manifest),"plan_sha256":digest(plan),"complete":True})
  q=wr(root/(arm+".json"),{"arm":arm,"corpus_sha256":digest(manifest),"plan_sha256":digest(plan),"execution_receipt":rec.name,"execution_sha256":digest(rec),"rows":[{"id":"c","status":"ok","prediction":1 if arm=="a" else 0}]})
  inputs[rec.name]=digest(rec);inputs[q.name]=digest(q);pred[arm]=q.name
 bundle=wr(root/"bundle.json",{"schema":"albumist-reviewed-evaluation-v1","frozen":True,"reference_review":"approved","manifest_sha256":digest(manifest),"task":"T03","split":"dev","inputs":inputs,"plan":plan.name,"reference":ref.name,"predictions":pred})
 ck("complete pinned prediction bundle",inspect(root,bundle,manifest)["task"]=="T03")
 wr(out/"state.json",{"stages":{"corpus-gate":{"status":"COMPLETE"}}})
 work=out/"work";work.mkdir();report=work/"report.json"
 p=subprocess.run([sys.executable,str(Path(__file__).with_name("evaluate_bundle.py")),"--root",str(root),"--bundle",str(bundle),"--manifest",str(manifest),"--out",str(out),"--work",str(work),"--report",str(report)],capture_output=True,text=True,timeout=60)
 ck("actual common evaluator CLI",p.returncode==0 and json.loads(report.read_text())["status"]=="REVIEWED_PREDICTIONS_EVALUATED_NOT_ACCEPTED")
 wr(root/"a.json",{})
 reject("tampered prediction rejected",lambda:inspect(root,bundle,manifest))
 rows=[{"source":"gldv2","kind":"natural_photo","label":"A","split":"dev","groups":["gld:A"]},{"source":"gldv2","kind":"natural_photo","label":"A","split":"holdout","groups":["gld:A"]}]
 reject("same landmark across splits",lambda:landmark_cases(rows,"dev"))
print(json.dumps({"status":"PASS_SYNTHETIC_LATE_INTEGRATION_CONTROLS","count":len(checks),"checks":checks,"scope":"Generated metadata and predictions, no natural photos or real model runs."}))
