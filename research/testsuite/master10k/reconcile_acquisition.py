#!/usr/bin/env python3
"""Merge acquisition evidence without re-reading previously verified image bodies.
This is a metadata reconciliation, NOT corpus approval.
"""
import json,hashlib,collections,os,re
from pathlib import Path
ROOT=Path.cwd().resolve();OUT=ROOT/"master10k_reconciled";OUT.mkdir(exist_ok=True)
DIRS=["openimages33","openimages33_shard_1500_4000","openimages33_shard_4000_6500","openimages33_shard_6500_9000","openimages33_parallel_tail"]
def atomic(p,x):
 t=p.with_suffix(".tmp");t.write_text(json.dumps(x,ensure_ascii=False,indent=2));os.replace(t,p)
def digest(b):return hashlib.sha256(b).hexdigest()
def main():
 rows=[];pins={};counts={};problems=[]
 for path in ["full_corpus32/manifest.json"]+[d+"/rows.jsonl" for d in DIRS]:
  f=ROOT/path;b=f.read_bytes();pins[path]=digest(b)
  if path.endswith(".json"):batch=json.loads(b)["rows"]
  else:
   if not b.endswith(b"\n"):raise ValueError("partial journal tail "+path)
   batch=[json.loads(line) for line in b.splitlines()]
  counts[path]=len(batch)
  if path.endswith(".jsonl"):
   summary=json.loads((f.parent/"summary.json").read_text())
   if summary["photos"]!=len(batch):problems.append({"source":path,"reason":"summary/journal mismatch","summary":summary["photos"],"journal":len(batch)})
  for x in batch:
   x=dict(x);x["id"]=x.get("id") or x.get("member")
   x["kind"]="catalog" if x["source"]=="abo-catalog" else "natural_photo"
   if not x["id"] or not re.fullmatch("[0-9a-f]{64}",x["sha256"]) or not x.get("group"):raise ValueError("missing acquisition evidence")
   if "zip_path" in x:
    file=ROOT/x["zip_path"];x["archive_path"]=x["zip_path"];x["archive_sha256"]=x["archive"]
   else:
    file=ROOT/x["path"]
   file=file.resolve()
   if not file.is_relative_to(ROOT) or not file.is_file():problems.append({"source":path,"id":x["id"],"reason":"missing/outside file"});continue
   if "zip_path" not in x and file.stat().st_size!=x["bytes"]:problems.append({"source":path,"id":x["id"],"reason":"size mismatch"});continue
   x["rights_status"]="pending";x["privacy_status"]="pending";x["acquisition_evidence"]="source manifest/journal; earlier integrity checks, not new independent byte audit"
   rows.append(x)
 groups=collections.defaultdict(set);hashes=collections.defaultdict(list);ids=collections.Counter()
 for x in rows:
  ids[(x["source"],x["id"])]+=1;groups[x["group"]].add(x["split"]);hashes[x["sha256"]].append(x)
 dup=[{"sha256":h,"members":[{"source":x["source"],"id":x["id"],"path":x.get("path"),"member":x.get("member"),"split":x["split"]} for x in v]} for h,v in hashes.items() if len(v)>1]
 # Keep every member and assign no final split or rights clearance here.
 result={"scope":"Metadata reconciliation using existing acquisition evidence; not independent byte validation or final approval.","source_counts":counts,"source_pins":pins,"rows_available":len(rows),"unique_natural_exact":sum(any(x["kind"]=="natural_photo" for x in v) for v in hashes.values()),"catalog":sum(x["kind"]=="catalog" for x in rows),"duplicate_families":len(dup),"repeated_source_ids":sum(v>1 for v in ids.values()),"group_split_conflicts":sum(len(v)>1 for v in groups.values()),"problems":problems,"frozen":False,"rights_review_complete":False,"near_duplicate_review_complete":False,"model_tests_authorized":False}
 atomic(OUT/"candidate_manifest.json",{"schema":"albumist-master10k-candidate-v1","frozen":False,"rows":rows})
 atomic(OUT/"exact_duplicate_families.json",dup);atomic(OUT/"summary.json",result);print(json.dumps(result),flush=True)
if __name__=="__main__":main()
