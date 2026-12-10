import json
import numpy as np
from retrieval_probe import rank_scores,ap_and_recall,selection,confirm,landmark_cases,relation_cases
from semantic_probe import ARMS,component_ids
checks=[]
def ck(n,x):assert x,n;checks.append(n)
ck("tie midrank",np.allclose(rank_scores(np.array([1.,1.,0.])),[.75,.75,0]))
ck("ranking AP",ap_and_recall(np.array([.5,.9,.1]),np.array([True,False,True]),np.array(["a","b","c"]),2)==((.5+2/3)/2,.5))
ck("undefined singleton",ap_and_recall(np.array([.5,.9]),np.array([False,False]),np.array(["a","b"]),1)==(None,None))
rows=[];vectors=[]
for split in ["dev","validation","holdout"]:
 for i in range(6):
  label=split+str(i//2)
  rows.append({"id":split+str(i),"source":"gldv2","kind":"natural_photo","split":split,"label":label,"groups":["landmark:"+label]})
  vectors.append(np.eye(3)[i//2])
f=[np.array(vectors)]*len(ARMS);global_groups=component_ids(rows,np.arange(len(rows)))
def cases(s):
 cs=landmark_cases(rows,s)
 for c in cs:c["group"]=str(global_groups[c["query"]])
 return cs
dev,val,hold=[cases(s) for s in ("dev","validation","holdout")]
ck("all labelled queries",len(dev)==6 and all(len(c["gallery"])==5 for c in dev))
ck("exclude self",all(c["query"] not in c["gallery"] for c in dev))
ck("no unknown negatives",all(c["relevance"].sum()==1 for c in dev))
lock=selection(dev,val,f,rows,3,4)
ck("selection perfect",lock["validation"][lock["finalist"]]["mAP"]==1)
ck("all dev arms",len(lock["dev"])==23)
result=confirm(hold,f,rows,lock,.01,32,1000)
ck("paired grouped tie",result["ci95"]==[0.,0.] and result["groups"]==3 and result["verdict"]=="INCONCLUSIVE")
def reject(n,fn):
 try:fn()
 except Exception:checks.append(n);return
 raise AssertionError(n)
reject("holdout leakage",lambda:confirm(dev,f,rows,lock,.01,32,1000))
r={"frozen":True,"adjudicated":True,"task":"T03","cases":[{"id":"case","query":"dev0","relevance":{"dev1":1,"dev2":0},"split":"dev","group":"landmark:dev0","adjudicated":True,"evidence_sha256":"a"*64}]}
ck("explicit relation reference",len(relation_cases(rows,r,"dev"))==1)
r["cases"][0]["relevance"]["holdout0"]=0
reject("relation cross split",lambda:relation_cases(rows,r,"dev"))
print(json.dumps({"status":"PASS_SYNTHETIC_RETRIEVAL_CONTROLS","count":len(checks),"checks":checks,"scope":"Generated vectors and reference relations only; no real inference or quality claims."}))
