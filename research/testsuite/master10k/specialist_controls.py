import tempfile,json,hashlib,subprocess,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
from specialist_candidates import image_stats,technical,doc,events,album,search,film,predict,ARMS
from specialist_run import inspect,execute
from campaign_runner import digest
checks=[]
def ck(n,x):
 assert x,n
 checks.append(n)
def reject(n,fn):
 try:fn()
 except Exception:checks.append(n);return
 raise AssertionError(n)
im=Image.new("RGB",(256,256),"white");dr=ImageDraw.Draw(im)
for y in range(20,240,12):dr.rectangle((30,y,226,y+3),fill="black")
s=image_stats(im);bl=image_stats(im.filter(ImageFilter.GaussianBlur(6)))
ck("technical sharpness declines with blur",technical(s,"sharpness")>technical(bl,"sharpness"))
ck("document line detector",doc(s,"page-texture")==1)
ck("solid image not document",doc(image_stats(Image.new("RGB",(256,256),"white")),"page-brightness")==0)
ck("composition score finite",np.isfinite(technical(s,"composition-proxy")))
obs={"a":{"timestamp":0,"gps":[0,0],"eligible":True,"tags":["CAFÉ"],"text":"alpine mountain view","duration":5,"quality":.2},"b":{"timestamp":100,"gps":[0,3],"eligible":True,"tags":["café"],"text":"mountain","duration":5,"quality":.8},"c":{"timestamp":10000,"eligible":True,"excluded":True,"text":"beach","duration":5,"quality":1.}}
policy={"gap_seconds":1000,"distance_km":100,"geo_min_gap_seconds":50}
ck("time-only events",events(["a","b","c"],obs,"time-gap",policy)==([10000],["event-0","event-0","event-1"]))
ck("time-geo events",events(["a","b","c"],obs,"time-geo-gap",policy)[0]==[100,10000])
ck("unicode normalized membership",album("a",obs,{"terms":["café"]},"literal-rule")==0 and album("a",obs,{"terms":["café"]},"normalized-rule")==1)
ck("exclusion cannot be overridden",album("c",obs,{},"normalized-rule")==0)
ck("lexical search",search(["a","b","c"],obs,"alpine mountain","token-overlap")[0]=="a")
ck("BM25 search",search(["a","b","c"],obs,"beach","bm25")[0]=="c")
pol={"duration_budget":6,"max_clips":3,"clip_seconds":4}
for arm in ARMS["T13"]:
 v=film(["a","b","c"],obs,arm,pol);ck("film exclusion and budget "+arm,all(x["id"]!="c" for x in v) and sum(x["duration"] for x in v)<=6)
with tempfile.TemporaryDirectory() as d:
 base=Path(d);root=base/"root";root.mkdir();out=base/"out";out.mkdir();corpus=base/"media";corpus.mkdir();work=out/"specialist";work.mkdir()
 def wr(path,x):
  path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(x));return path
 img=corpus/"a.png";im.save(img);b=img.read_bytes()
 # Metadata-only synthetic fixtures: no claim of real 10k corpus or approved rights.
 rows=[{"id":str(i),"kind":"natural_photo","split":"dev","groups":[f"g{i}"],"rights_status":"approved","privacy_status":"approved","path":"a.png","sha256":hashlib.sha256(b).hexdigest(),"bytes":len(b)} for i in range(10000)]
 manifest=wr(root/"manifest.json",{"schema":"albumist-master10k-v1","frozen":True,"rows":rows})
 mh=digest(manifest);cases=wr(root/"cases.json",[{"id":"c","media_ids":["0"]}]);obsf=wr(root/"obs.json",{"0":{}})
 refs=wr(root/"ref.json",[{"id":"c","truth":1,"split":"dev","group":"g0","adjudicated":True,"evidence_sha256":"a"*64,"media_ids":["0"]}])
 policy=wr(root/"policy.json",{"frozen":True,"task":"T04","metric":"binary","thresholds":{"sharpness":.1,"technical-composite":.1}})
 plan=wr(root/"plan.json",{"task":"T04","metric":"binary","split":"dev","frozen":True,"corpus_sha256":mh,"reference_sha256":digest(refs),"case_input_sha256":digest(cases),"observation_sha256":digest(obsf),"policy_sha256":digest(policy),"candidate_arms":list(ARMS["T04"]),"case_ids":["c"]})
 inputs={p.name:digest(p) for p in (cases,obsf,refs,policy,plan)}
 bundle=wr(root/"bundle.json",{"schema":"albumist-specialist-v1","frozen":True,"reference_review":"approved","observation_review":"approved","manifest_sha256":mh,"inputs":inputs,"plan":plan.name,"reference":refs.name,"cases":cases.name,"observations":obsf.name,"policy":policy.name})
 g=wr(out/"gate/gate.json",{"status":"PASS_INPUT_GATE_ONLY","manifest_sha256":mh,"kinds":{"natural_photo":10000}})
 p=wr(out/"gate/report-1.json",{"gate_path":"gate/gate.json"})
 wr(out/"state.json",{"stages":{"corpus-gate":{"status":"COMPLETE","evidence":{"gate/gate.json":digest(g),"gate/report-1.json":digest(p)}}}})
 report=work/"report-1.json"
 ck("actual specialist runner executes both arms",execute(root,bundle,manifest,corpus,out,work,report,30)==0)
 result=json.loads((work/"results-report-1.json").read_text())
 ck("common metric and exact case coverage",result["case_count"]==1 and len(result["results"])==2 and all(x["cases"]==1 for x in result["results"]))
 ck("resume uses verified identity",execute(root,bundle,manifest,corpus,out,work,work/"report-2.json",30)==0)
 wr(cases,[{"id":"c","media_ids":["0"],"truth":1}])
 reject("tampered case input fails closed",lambda:inspect(root,bundle,manifest))
 g.write_text("{}")
 reject("tampered gate receipt fails closed",lambda:__import__("specialist_run").gate(out,mh))
print(json.dumps({"status":"PASS_SYNTHETIC_SPECIALIST_CONTROLS","count":len(checks),"checks":checks,"scope":"Generated pixels/metadata only. No actual natural-photo model tests, OCR/video runtime tests, or real corpus admission."}))
