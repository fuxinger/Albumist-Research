#!/usr/bin/env python3
"""Build a pinned executable registry only when actual final reviewed manifest exists.
Unimplemented tasks stay explicit manual blockers; never invent completion.
"""
import argparse,hashlib,json
from pathlib import Path
from sample_plan import validate_sample_plan
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("--source-root",type=Path,required=True);p.add_argument("--manifest",type=Path,required=True);p.add_argument("--corpus-root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--semantic-policy",type=Path);p.add_argument("--tinyclip-policy",type=Path);p.add_argument("--landmark-policy",type=Path);p.add_argument("--relation-policy",type=Path);p.add_argument("--relation-reference",type=Path);p.add_argument("--evaluation-bundle",type=Path,action="append",default=[]);p.add_argument("--specialist-bundle",type=Path,action="append",default=[]);p.add_argument("--learned-bundle",type=Path,action="append",default=[]);p.add_argument("--detector-policy",type=Path);p.add_argument("--geometry-policy",type=Path);p.add_argument("--geometry-bundle",type=Path,action="append",default=[]);p.add_argument("--detector-bundle",type=Path,action="append",default=[]);p.add_argument("--search-bundle",type=Path,action="append",default=[]);a=p.parse_args()
 root=a.source_root.resolve();manifest=a.manifest.resolve();rel=str(manifest.relative_to(root));here=Path(__file__).resolve().parent
 m=json.loads(manifest.read_text())
 validate_sample_plan(m,a.corpus_root.resolve())
 adapter=str((here/"stage_adapter.py").relative_to(root))
 def make(k,mode,dep,extra,status,timeout):
  inputs={rel:sha(manifest),adapter:sha(root/adapter)}
  for n in extra:
   f=here/n;inputs[str(f.relative_to(root))]=sha(f)
  return {"id":k,"kind":"command","depends":dep,"reviewed":True,"script":adapter,"inputs":inputs,"args":[mode,"--manifest","@ROOT@/"+rel,"--corpus-root",str(a.corpus_root.resolve()),"--work","@WORK@","--out","@OUT@","--report","@REPORT@"],"timeout":timeout,"report_status":status}
 stages=[make("corpus-gate","gate",[],["input_gate.py"],"PASS_INPUT_GATE_ONLY",1800)]
 for arm in ["classical","resnet50","dinov2","siglip2"]:stages.append(make("features-"+arm,arm,["corpus-gate"],["extract_classical.py" if arm=="classical" else "extract_approved.py"],"COMPLETE_FEATURE_EXTRACTION_ONLY",720))
 if a.tinyclip_policy:
  policy=a.tinyclip_policy.resolve();pr=str(policy.relative_to(root));po=json.loads(policy.read_text())
  if not(po["schema"]=="albumist-tinyclip-policy-v1" and po["frozen"] is True and po["manifest_sha256"]==sha(manifest) and po["model_rights_review"]=="approved" and po["execution_review"]=="approved" and po["revision"]=="a2a8c6eaa2549ad66eb7c31b85022bf58273a26c"):raise ValueError("unapproved TinyCLIP policy")
  st=make("features-tinyclip","tinyclip",["corpus-gate"],["extract_approved.py"],"COMPLETE_FEATURE_EXTRACTION_ONLY",720);st["inputs"][pr]=sha(policy);st["args"]+=["--model-policy","@ROOT@/"+pr];stages.append(st)
 from semantic_probe import feature_arms,ARMS
 active=ARMS+("tinyclip",) if a.tinyclip_policy else ARMS
 def require_family(policy):
  if feature_arms(policy)!=active:raise ValueError("all enabled global feature arms required in task policy")
  return ["features-"+arm for arm in active]
 if a.semantic_policy:
  policy=a.semantic_policy.resolve();pr=str(policy.relative_to(root));po=json.loads(policy.read_text());
  if not(po["frozen"] is True and po["manifest_sha256"]==sha(manifest) and po["verified_label_provenance_review"]=="approved"):raise ValueError("unapproved semantic policy")
  deps=require_family(po)
  script=here/"semantic_probe.py";sr=str(script.relative_to(root));stages.append({"id":"T02-verified-label-selection","kind":"command","depends":deps,"reviewed":True,"script":sr,"inputs":{rel:sha(manifest),pr:sha(policy),sr:sha(script)},"args":["select","--manifest","@ROOT@/"+rel,"--policy","@ROOT@/"+pr,"--work","@WORK@","--out","@OUT@","--report","@REPORT@"],"timeout":720,"report_status":"T02_VALIDATION_SELECTED_NOT_CONFIRMED"})
 else:stages.append({"id":"T02-verified-label-selection","kind":"manual","depends":["corpus-gate"],"reason":"approved label provenance and frozen metric policy required"})
 for task,policy,reference in [("T03",a.relation_policy,a.relation_reference),("T08",a.landmark_policy,None)]:
  k=task+"-retrieval-selection"
  if not policy:
   stages.append({"id":k,"kind":"manual","depends":["corpus-gate"],"reason":"approved retrieval reference and metric policy required"});continue
  policy=policy.resolve();pr=str(policy.relative_to(root));po=json.loads(policy.read_text())
  if not(po["frozen"] is True and po["manifest_sha256"]==sha(manifest) and po["task"]==task and po["reference_review"]=="approved"):raise ValueError("unapproved retrieval policy")
  deps=require_family(po)
  script=here/"retrieval_probe.py";sr=str(script.relative_to(root));loader=here/"semantic_probe.py"
  inputs={rel:sha(manifest),pr:sha(policy),sr:sha(script),str(loader.relative_to(root)):sha(loader)}
  args=[task,"select","--manifest","@ROOT@/"+rel,"--policy","@ROOT@/"+pr,"--work","@WORK@","--out","@OUT@","--report","@REPORT@"]
  if task=="T03":
   if reference is None:raise ValueError("T03 requires adjudicated relation references")
   reference=reference.resolve();rr=str(reference.relative_to(root))
   if sha(reference)!=po["reference_sha256"]:raise ValueError("reference mismatch")
   inputs[rr]=sha(reference);args+=["--reference","@ROOT@/"+rr]
  stages.append({"id":k,"kind":"command","depends":deps,"reviewed":True,"script":sr,"inputs":inputs,"args":args,"timeout":720,"report_status":"RETRIEVAL_VALIDATION_SELECTED_NOT_CONFIRMED"})
 from evaluate_bundle import inspect
 for bundle in a.evaluation_bundle:
  bundle=bundle.resolve();br=str(bundle.relative_to(root));bb=inspect(root,bundle,manifest);script=here/"evaluate_bundle.py";sr=str(script.relative_to(root))
  inputs={**bb["inputs"],rel:sha(manifest),br:sha(bundle),sr:sha(script)}
  for n in ("campaign_runner.py","evaluate_native.py"):
   f=here/n;inputs[str(f.relative_to(root))]=sha(f)
  stages.append({"id":bb["task"]+"-eval-"+bb["split"]+"-"+sha(bundle)[:12],"kind":"command","depends":["corpus-gate"],"reviewed":True,"script":sr,"inputs":inputs,"args":["--root","@ROOT@","--bundle","@ROOT@/"+br,"--manifest","@ROOT@/"+rel,"--out","@OUT@","--work","@WORK@","--report","@REPORT@"],"timeout":720,"report_status":"REVIEWED_PREDICTIONS_EVALUATED_NOT_ACCEPTED"})
 from specialist_run import inspect as inspect_specialist
 for bundle in a.specialist_bundle:
  bundle=bundle.resolve();br=str(bundle.relative_to(root));bb,plan,*_=inspect_specialist(root,bundle,manifest);script=here/"specialist_run.py";sr=str(script.relative_to(root))
  inputs={**bb["inputs"],rel:sha(manifest),br:sha(bundle),sr:sha(script)}
  for n in ("campaign_runner.py","specialist_candidates.py","evaluate_native.py","portable_media_probe.py"):
   f=here/n;inputs[str(f.relative_to(root))]=sha(f)
  stages.append({"id":plan["task"]+"-specialist-"+plan["split"]+"-"+sha(bundle)[:12],"kind":"command","depends":["corpus-gate"],"reviewed":True,"script":sr,"inputs":inputs,"args":["--root","@ROOT@","--bundle","@ROOT@/"+br,"--manifest","@ROOT@/"+rel,"--corpus-root",str(a.corpus_root.resolve()),"--out","@OUT@","--work","@WORK@","--report","@REPORT@"],"timeout":720,"report_status":"SPECIALIST_EVALUATED_NOT_ACCEPTED"})
 from learned_probe import inspect as inspect_learned
 for bundle in a.learned_bundle:
  bundle=bundle.resolve();br=str(bundle.relative_to(root));bb,plan,*_=inspect_learned(root,bundle,manifest);deps=require_family(json.loads((root/bb["policy"]).read_text()));script=here/"learned_probe.py";sr=str(script.relative_to(root))
  inputs={**bb["inputs"],rel:sha(manifest),br:sha(bundle),sr:sha(script)}
  for n in ("campaign_runner.py","semantic_probe.py","specialist_run.py","specialist_candidates.py","evaluate_native.py"):
   f=here/n;inputs[str(f.relative_to(root))]=sha(f)
  stages.append({"id":plan["task"]+"-learned-validation-"+sha(bundle)[:12],"kind":"command","depends":deps,"reviewed":True,"script":sr,"inputs":inputs,"args":["--root","@ROOT@","--bundle","@ROOT@/"+br,"--manifest","@ROOT@/"+rel,"--out","@OUT@","--work","@WORK@","--report","@REPORT@"],"timeout":720,"report_status":"LEARNED_HEAD_VALIDATION_EVALUATED_NOT_CONFIRMED"})
 from detector_extract import inspect as inspect_detector, ARMS as DETECTOR_ARMS
 if a.detector_policy:
  policy=a.detector_policy.resolve();pr=str(policy.relative_to(root));inspect_detector(policy,manifest);script=here/"detector_extract.py";sr=str(script.relative_to(root))
  inputs={rel:sha(manifest),pr:sha(policy),sr:sha(script)}
  for n in ("campaign_runner.py","specialist_run.py","specialist_candidates.py","evaluate_native.py","portable_media_probe.py"):
   f=here/n;inputs[str(f.relative_to(root))]=sha(f)
  for arm in DETECTOR_ARMS:
   stages.append({"id":"T02-detection-"+arm,"kind":"command","depends":["corpus-gate"],"reviewed":True,"script":sr,"inputs":inputs,"args":["--arm",arm,"--policy","@ROOT@/"+pr,"--manifest","@ROOT@/"+rel,"--corpus-root",str(a.corpus_root.resolve()),"--out","@OUT@","--work","@WORK@","--report","@REPORT@"],"timeout":720,"report_status":"DETECTOR_FEATURES_COMPLETE_ONLY"})
 from detector_evaluate import inspect as inspect_detector_eval
 for bundle in a.detector_bundle:
  if not a.detector_policy:raise ValueError("detector evaluation requires detector extraction policy")
  bundle=bundle.resolve();br=str(bundle.relative_to(root));bb,plan,*_=inspect_detector_eval(root,bundle,manifest);script=here/"detector_evaluate.py";sr=str(script.relative_to(root))
  inputs={**bb["inputs"],rel:sha(manifest),br:sha(bundle),sr:sha(script)}
  for n in ("campaign_runner.py","detector_extract.py","specialist_run.py","specialist_candidates.py","evaluate_native.py","portable_media_probe.py"):
   f=here/n;inputs[str(f.relative_to(root))]=sha(f)
  stages.append({"id":"T02-detection-eval-"+plan["split"]+"-"+sha(bundle)[:12],"kind":"command","depends":["T02-detection-"+arm for arm in DETECTOR_ARMS],"reviewed":True,"script":sr,"inputs":inputs,"args":["--root","@ROOT@","--bundle","@ROOT@/"+br,"--manifest","@ROOT@/"+rel,"--out","@OUT@","--work","@WORK@","--report","@REPORT@"],"timeout":720,"report_status":"DETECTION_EVALUATED_NOT_CONFIRMED"})
 from geometry_extract import inspect as inspect_geometry, ARMS as GEOMETRY_ARMS
 if a.geometry_policy:
  policy=a.geometry_policy.resolve();pr=str(policy.relative_to(root));inspect_geometry(policy,manifest);script=here/"geometry_extract.py";sr=str(script.relative_to(root))
  inputs={rel:sha(manifest),pr:sha(policy),sr:sha(script)}
  for n in ("campaign_runner.py","specialist_run.py","specialist_candidates.py","evaluate_native.py","portable_media_probe.py"):
   f=here/n;inputs[str(f.relative_to(root))]=sha(f)
  for arm in GEOMETRY_ARMS:
   stages.append({"id":"T03-geometry-"+arm,"kind":"command","depends":["corpus-gate"],"reviewed":True,"script":sr,"inputs":inputs,"args":["--arm",arm,"--policy","@ROOT@/"+pr,"--manifest","@ROOT@/"+rel,"--corpus-root",str(a.corpus_root.resolve()),"--out","@OUT@","--work","@WORK@","--report","@REPORT@"],"timeout":720,"report_status":"GEOMETRY_FEATURES_COMPLETE_ONLY"})
 from geometry_evaluate import inspect as inspect_geometry_eval
 for bundle in a.geometry_bundle:
  if not a.geometry_policy:raise ValueError("geometry evaluation requires geometry extraction policy")
  bundle=bundle.resolve();br=str(bundle.relative_to(root));bb,plan,*_=inspect_geometry_eval(root,bundle,manifest);deps=require_family(plan);script=here/"geometry_evaluate.py";sr=str(script.relative_to(root))
  inputs={**bb["inputs"],rel:sha(manifest),br:sha(bundle),sr:sha(script)}
  for n in ("campaign_runner.py","geometry_extract.py","semantic_probe.py","retrieval_probe.py","specialist_run.py","specialist_candidates.py","evaluate_native.py","portable_media_probe.py"):
   f=here/n;inputs[str(f.relative_to(root))]=sha(f)
  stages.append({"id":"T03-geometry-eval-"+plan["split"]+"-"+sha(bundle)[:12],"kind":"command","depends":["T03-geometry-"+arm for arm in GEOMETRY_ARMS]+deps,"reviewed":True,"script":sr,"inputs":inputs,"args":["--root","@ROOT@","--bundle","@ROOT@/"+br,"--manifest","@ROOT@/"+rel,"--out","@OUT@","--work","@WORK@","--report","@REPORT@"],"timeout":720,"report_status":"GEOMETRY_EVALUATED_NOT_CONFIRMED"})
 from search_siglip import inspect as inspect_search
 for bundle in a.search_bundle:
  bundle=bundle.resolve();br=str(bundle.relative_to(root));bb,plan,*_=inspect_search(root,bundle,manifest);sp=json.loads((root/bb["policy"]).read_text())
  if bool("tinyclip" in sp)!=bool(a.tinyclip_policy):raise ValueError("all enabled text/image feature arms required in search policy")
  search_deps=["features-siglip2"]+(["features-tinyclip"] if a.tinyclip_policy else []);script=here/"search_siglip.py";sr=str(script.relative_to(root))
  inputs={**bb["inputs"],rel:sha(manifest),br:sha(bundle),sr:sha(script)}
  for n in ("campaign_runner.py","semantic_probe.py","retrieval_probe.py","specialist_run.py","specialist_candidates.py","evaluate_native.py","portable_media_probe.py"):
   f=here/n;inputs[str(f.relative_to(root))]=sha(f)
  stages.append({"id":"T11-text-image-"+plan["split"]+"-"+sha(bundle)[:12],"kind":"command","depends":search_deps,"reviewed":True,"script":sr,"inputs":inputs,"args":["--root","@ROOT@","--bundle","@ROOT@/"+br,"--manifest","@ROOT@/"+rel,"--out","@OUT@","--work","@WORK@","--report","@REPORT@"],"timeout":720,"report_status":"T11_SEARCH_EVALUATED_NOT_CONFIRMED"})
 reasons=["native import/lifecycle harness and reference cases","object detection/classification adapters and reference labels","duplicate/series ground truth and similarity adapters","quality adapters and rated corpus","aesthetic adapters and blinded ratings","document adapters and cleared references","OCR/layout adapters and multilingual truth","geographic retrieval and unknown-location reference","real event boundaries and grouping truth","album membership and user control references","text embeddings and multilingual search judgments","real video and temporal annotations","real travel-film references and blinded editorial comparisons","native original/iPhone lifecycle, performance and privacy"]
 for i,reason in enumerate(reasons,1):stages.append({"id":f"T{i:02d}","kind":"manual","depends":["T02-verified-label-selection"] if i==2 else [f"T{i:02d}-retrieval-selection"] if i in (3,8) else ["corpus-gate"],"reason":reason+"; missing executable task registry, not a passed test"})
 stages.extend([{"id":"fusion-dev","kind":"manual","depends":[f"T{i:02d}" for i in range(1,15)],"reason":"complete task-specific candidate outputs and preregistered fusion search required"},{"id":"locked-holdout","kind":"manual","depends":["fusion-dev"],"reason":"locked finalists and independent holdout references required"},{"id":"native-and-review","kind":"manual","depends":["locked-holdout"],"reason":"real native original/commercial comparison, independent review and Claude handoff"}])
 for stage in stages:
  if stage["kind"]=="command":
   f=here/"sample_plan.py";stage["inputs"][str(f.relative_to(root))]=sha(f)
   if stage["id"].startswith("features-"):
    for n in ("frozen_media_reader.py","input_gate.py"):
     f=here/n;stage["inputs"][str(f.relative_to(root))]=sha(f)
 with a.out.open("x") as f:json.dump({"schema":"albumist-campaign-v1","scope":"approved-public-research-only","frozen":True,"stages":stages},f,indent=2)
if __name__=="__main__":main()
