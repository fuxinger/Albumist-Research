#!/usr/bin/env python3
"""Reconcile terminal acquisition journals, preserve exact duplicates as fixtures.
Metadata/path/size inventory only; no rights, privacy or near-duplicate approval."""
import json,hashlib,collections,os
from pathlib import Path
ROOT=Path.cwd().resolve();OUT=ROOT/"master10k_reconciled_latest";OUT.mkdir(exist_ok=True)
DIRS=["openimages33","openimages33_shard_1500_4000","openimages33_shard_4000_6500","openimages33_shard_6500_9000","openimages33_parallel_tail"]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 f=ROOT/"master10k_reconciled/candidate_manifest.json";raw=f.read_bytes();base=json.loads(raw);pins={str(f.relative_to(ROOT)):sha(raw)};rows={(x["source"],x["id"]):x for x in base["rows"]};old=len(rows);journal_counts={}
 for d in DIRS:
  f=ROOT/d/"rows.jsonl";raw=f.read_bytes()
  if raw and not raw.endswith(b"\n"):raise ValueError("incomplete terminal journal "+d)
  pins[str(f.relative_to(ROOT))]=sha(raw);journal_counts[d]=0
  for line in raw.splitlines():
   x=json.loads(line);k=(x["source"],x["id"]);journal_counts[d]+=1
   if k in rows and rows[k]["sha256"]!=x["sha256"]:raise ValueError("source identity drift")
   rows[k]=dict(x,kind="natural_photo",rights_status="pending",privacy_status="pending",acquisition_evidence="terminal acquisition journal; independent byte audit pending")
 hashes=collections.defaultdict(list);groups=collections.defaultdict(set);errors=[];counts=collections.Counter();licenses=collections.Counter();labels=collections.Counter();split=collections.Counter();eligible=[]
 for x in rows.values():
  try:
   n=x.get("archive_path") or x.get("zip_path") or x["path"];p=(ROOT/n).resolve()
   if not p.is_relative_to(ROOT) or not p.is_file():raise ValueError("missing or outside corpus")
   if not (x.get("archive_path") or x.get("zip_path")) and p.stat().st_size!=x["bytes"]:raise ValueError("size mismatch")
  except Exception as e:errors.append({"id":x["id"],"source":x["source"],"error":str(e)});continue
  hashes[x["sha256"]].append(x);groups[x["group"]].add(x["split"]);counts[x["source"]]+=1;split[(x["source"],x["split"])]+=1
  if x["source"]=="openimages-v7":
   a=x.get("attribution",{});ok=all(a.get(k) for k in ("Author","AuthorProfileURL","Title","OriginalURL","OriginalLandingURL","License","OriginalMD5")) and a["License"]=="https://creativecommons.org/licenses/by/2.0/" and x.get("source_url")
   if ok:licenses["openimages_complete_declared"]+=1
   else:licenses["openimages_incomplete"]+=1
   for v in x["labels"].values():labels[str(v)]+=1
  eligible.append(x)
 dup=[v for v in hashes.values() if len(v)>1];unique=sum(any(x["kind"]=="natural_photo" for x in v) for v in hashes.values())
 # Keep all source rows, including duplicate families; not a frozen gate manifest.
 m={"schema":"albumist-master10k-candidate-v1","frozen":False,"rows":eligible,"source_pins":pins,"scope":"Terminal metadata/path/size inventory only. All rights/privacy and perceptual reviews pending."}
 p=OUT/"candidate_manifest.json";p.write_text(json.dumps(m,indent=2,ensure_ascii=False));(OUT/"exact_duplicate_families.json").write_text(json.dumps(dup,indent=2))
 result={"status":"TERMINAL_METADATA_RECONCILIATION_ONLY","prior_rows":old,"rows":len(eligible),"unique_natural_exact":unique,"sources":dict(counts),"journal_counts":journal_counts,"exact_duplicate_families":len(dup),"group_split_conflicts":sum(len(v)>1 for v in groups.values()),"errors":errors,"openimages_license_inventory":dict(licenses),"openimages_label_values":dict(labels),"source_splits":[{"source":s,"split":k,"count":v} for (s,k),v in split.items()],"manifest_sha256":sha(p.read_bytes()),"source_pins":pins,"model_tests_authorized":False}
 (OUT/"summary.json").write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
if __name__=="__main__":main()
