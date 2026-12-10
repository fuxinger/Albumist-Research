#!/usr/bin/env python3
"""Actual candidate metadata feasibility after group quarantine.
No model execution, no holdout label inspection, no rights/privacy approval."""
import json,hashlib,collections
from pathlib import Path
P=Path("master10k_admission/candidate_manifest.json")
OUT=Path("master10k_admission_feasibility");OUT.mkdir(exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
raw=P.read_bytes();mh=sha(raw)
assert mh=="52cd0c531bc17cf1d83cd1455e5917ddf96687061b161b7f989d4f4669efcb9d"
m=json.loads(raw);assert m["frozen"] is False
rows=m["rows"];assert len(rows)==10748
groups={};cnt=collections.Counter();privacy=collections.Counter();priority=collections.Counter();source_groups=collections.defaultdict(set);support=collections.defaultdict(set);num=collections.Counter();seen=set()
for x in rows:
 i=x["id"];assert i not in seen;seen.add(i)
 s=x["source"];split=x["split"];gs=x["groups"];g=[v for v in gs if v.startswith("component:")];assert len(g)==1;g=g[0]
 for v in gs:assert groups.setdefault(v,split)==split
 cnt[s,split]+=1;source_groups[s,split].add(g)
 tags=set(x["privacy_review_queue"])
 for t in tags:privacy[t]+=1
 p="sensitive_or_identifier" if tags&{"medical_or_intimate","document_or_identifier"} else "human_presence" if "human_presence" in tags else "unflagged_not_cleared"
 priority[p]+=1
 assert x["rights_status"]=="pending" and x["privacy_status"]=="pending"
 if s=="openimages-v7" and split in ("dev","validation"):
  for c,v in x["labels"].items():
   assert type(v)==int and v in (0,1)
   support[c,split,v].add(g);num[c,split,v]+=1
classes={c for c,s,v in support}
def eligible(c,s):return all(len(support[c,s,v])>=5 for v in (0,1))
dev={c for c in classes if eligible(c,"dev")};val={c for c in dev if eligible(c,"validation")}
report={"status":"CANDIDATE_FEASIBILITY_ONLY","manifest_sha256":mh,"rows":len(rows),"source_split":[{"source":s,"split":p,"rows":n,"component_groups":len(source_groups[s,p])} for (s,p),n in sorted(cnt.items())],"privacy_flags":dict(privacy),"review_queue_exclusive":dict(priority),"max_exclusions_before_below_10000":len(rows)-10000,"source_exclusive_holdout":{"existing_commons_holdout_rows":cnt["commons-quality","holdout"],"existing_commons_holdout_groups":len(source_groups["commons-quality","holdout"]),"commons_dev_validation_rows":cnt["commons-quality","dev"]+cnt["commons-quality","validation"],"scope":"A source-exclusive auxiliary holdout can reserve the existing Commons holdout only if all Commons data is excluded from fitting and selection for that comparison. Reference labels absent; no claim of independence across unknown pretrained sources. No split reassignment."},"semantic_dev_supported_classes":len(dev),"semantic_dev_validation_supported_classes":len(val),"semantic_min_groups_per_value":5,"holdout_labels_inspected":False,"rights_review_complete":False,"privacy_review_complete":False,"model_tests_authorized":False}
d={"scope":"Dev/validation group support only. No holdout labels inspected. No reference approval.","manifest_sha256":mh,"rows":[{"class":c,"split":s,"value":v,"images":n,"groups":len(support[c,s,v])} for (c,s,v),n in sorted(num.items())]}
q=OUT/"dev_validation_support.json";q.write_text(json.dumps(d,indent=2));report["support_sha256"]=sha(q.read_bytes())
(OUT/"summary.json").write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
