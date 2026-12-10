import tempfile,sys,json,subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from extract_classical import descriptor
from semantic_probe import labelled,component_ids,eligible,select,confirm,counts,candidates,ARMS
checks=[]
def ck(n,x):
 assert x,n
 checks.append(n)
a=descriptor(Image.new("RGB",(32,32),(255,0,0)));b=descriptor(Image.new("RGB",(32,32),(0,0,255)))
ck("classical dimension and finite",a.shape==(336,) and np.isfinite(a).all())
ck("L2 norm",abs(np.linalg.norm(a)-1)<1e-6)
ck("color differences",float(a@b)<.99)
ck("deterministic",np.array_equal(a,descriptor(Image.new("RGB",(32,32),(255,0,0)))))
rows=[];vectors=[]
for split in ["dev","validation","holdout"]:
 for i in range(12):
  rows.append({"split":split,"source":"openimages-v7","kind":"natural_photo","groups":[split+str(i)],"labels":{"a":i%2,"b":1} if i%3==0 else {"a":i%2}})
  vectors.append([1.,0.] if i%2 else [0.,1.])
v=np.array(vectors);f=[v.copy() for _ in ARMS]
di,dy,classes=labelled(rows,"dev");g=component_ids(rows,di)
ck("unknown is masked",int(np.sum(dy==-1))==8)
ck("unsupported class excluded",eligible(dy,g,5)==[0])
ck("bounded hybrid family",len(candidates())==23)
lock=select(rows,f)
ck("perfect validation",lock["validation"][lock["finalist"]]["micro_f1"]==1.)
ck("all eligible validation rows",lock["validation_rows"]==12)
ck("class coverage explicit",lock["classes"]==["a"] and lock["excluded_dev_classes"]==["b"])
changed=[dict(x) for x in rows]
for x in changed:
 if x["split"]=="holdout":x["labels"]={"a":0}
ck("selection ignores holdout labels",select(changed,f)==lock)
result=confirm(rows,f,lock,.01,reps=1000)
ck("paired grouped holdout",result["groups"]==12 and result["ci95"]==[0.,0.])
ck("no winner on tie",result["verdict"]=="INCONCLUSIVE")
ck("unknown not negative",counts(np.array([[1,-1,0]]),np.array([[.9,.9,.9]])).tolist()==[1,1,0,0])
rows[1]["groups"]=rows[0]["groups"]
ck("group components merge",len(set(component_ids(rows,di)))==11)
print(json.dumps({"status":"PASS_SYNTHETIC_CLASSICAL_SEMANTIC_CONTROLS","count":len(checks),"checks":checks,"scope":"Generated pixels and vectors only, no real model test."}))
