import tempfile,json,sys,subprocess
from pathlib import Path
import numpy as np
from learned_probe import ridge,predictions,design,fit_all,inspect
from semantic_probe import ARMS,candidates,sha
from campaign_runner import digest
checks=[]
def ck(n,x):
 assert x,n
 checks.append(n)
def reject(n,fn):
 try:fn()
 except Exception:checks.append(n);return
 raise AssertionError(n)
x=np.array([[1.,0.],[0.,1.]]*6);y=np.array([[1.],[0.]]*6);g=np.arange(12)
z,s=ridge(x,y,g,x,.01,5,"binary")
ck("group-balanced ridge classification",s==[True] and predictions(z,"binary",0)==[1,0]*6)
z,s=ridge(x,np.concatenate([y,np.full_like(y,np.nan)],axis=1),g,x,.01,5,"multilabel")
ck("unsupported target stays unknown",s==[True,False] and all(v[1] is None for v in predictions(z,"multilabel",0)))
ck("pair preference antisymmetric features",np.array_equal(design(x,["a","b"],{"a":0,"b":1},"preference",True),-design(x,["b","a"],{"a":0,"b":1},"preference",True)))
ck("pair relation symmetric features",np.array_equal(design(x,["a","b"],{"a":0,"b":1},"binary",True),design(x,["b","a"],{"a":0,"b":1},"binary",True)))
with tempfile.TemporaryDirectory() as d:
 base=Path(d);root=base/"root";root.mkdir();out=base/"out";out.mkdir();work=out/"learned";work.mkdir()
 def wr(path,x):
  path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(x));return path
 # All rows are generated metadata/control vectors, not real photographs.
 rows=[{"id":str(i),"sha256":format(i,"064x"),"kind":"natural_photo","split":"dev" if i<12 else "validation" if i<24 else "holdout","groups":[f"g{i}"]} for i in range(10000)]
 manifest=wr(root/"manifest.json",{"schema":"albumist-master10k-v1","frozen":True,"rows":rows});mh=sha(manifest)
 def cases(a,b):
  return [{"id":f"c{i}","truth":1-i%2,"group":f"g{i}","split":rows[i]["split"],"adjudicated":True,"evidence_sha256":"a"*64,"media_ids":[str(i)]} for i in range(a,b)]
 dev=wr(root/"dev.json",cases(0,12));val=wr(root/"val.json",cases(12,24));pol=wr(root/"policy.json",{"frozen":True,"ridge_alpha":.01,"min_groups":5,"tie_margin":.1,"pair":False})
 plan=wr(root/"plan.json",{"task":"T04","metric":"binary","split":"validation","frozen":True,"corpus_sha256":mh,"reference_sha256":sha(val),"dev_reference_sha256":sha(dev),"policy_sha256":sha(pol),"candidate_arms":list(candidates()),"case_ids":[f"c{i}" for i in range(12,24)],"dev_case_ids":[f"c{i}" for i in range(12)]})
 bundle=wr(root/"bundle.json",{"schema":"albumist-supervised-head-v1","frozen":True,"reference_review":"approved","manifest_sha256":mh,"inputs":{p.name:sha(p) for p in (dev,val,pol,plan)},"plan":plan.name,"dev_reference":dev.name,"validation_reference":val.name,"policy":pol.name})
 g=wr(out/"gate/gate.json",{"status":"PASS_INPUT_GATE_ONLY","manifest_sha256":mh,"kinds":{"natural_photo":10000}});rp=wr(out/"gate/report-1.json",{"gate_path":"gate/gate.json"})
 state={"stages":{"corpus-gate":{"status":"COMPLETE","evidence":{"gate/gate.json":sha(g),"gate/report-1.json":sha(rp)}}}}
 z=np.tile(np.array([[1.,0.],[0.,1.]],dtype=np.float32),(5000,1))
 for arm in ARMS:
  q=out/arm;q.mkdir();p=q/"000000.npy";np.save(p,z,allow_pickle=False)
  c=wr(q/"checkpoint.json",{"arm":arm,"manifest_sha256":mh,"complete":True,"total":len(rows),"processed":len(rows),"dim":2,"chunks":[{"start":0,"count":len(rows),"input_sha256":[x["sha256"] for x in rows],"feature_sha256":sha(p)}]})
  state["stages"]["features-"+arm]={"status":"COMPLETE","evidence":{str(p.relative_to(out)):sha(p),str(c.relative_to(out)):sha(c)}}
 wr(out/"state.json",state);report=work/"report-1.json"
 q=subprocess.run([sys.executable,str(Path(__file__).with_name("learned_probe.py")),"--root",str(root),"--bundle",str(bundle),"--manifest",str(manifest),"--out",str(out),"--work",str(work),"--report",str(report)],capture_output=True,text=True,timeout=120)
 if q.returncode:raise RuntimeError(q.stderr[-4000:])
 result=json.loads((work/"results-report-1.json").read_text())
 ck("actual learned CLI all 23 variants",len(result["results"])==23 and all(x["result"]["f1"]==1 for x in result["results"]))
 ck("all validation cases same count",all(x["cases"]==12 for x in result["results"]) and result["fit_cases"]==12)
 wr(val,cases(0,12));reject("changed validation truth rejected by pin",lambda:inspect(root,bundle,manifest))
print(json.dumps({"status":"PASS_SYNTHETIC_LEARNED_HEAD_CONTROLS","count":len(checks),"checks":checks,"scope":"Generated vectors and metadata only, no actual model forward or real corpus admission."}))
