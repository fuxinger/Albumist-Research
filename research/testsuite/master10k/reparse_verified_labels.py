#!/usr/bin/env python3
"""Repair annotation parsing from original human-verification CSV, never infer negatives.
Preserve acquisition journals and image bytes; output separately pinned overlay."""
import csv,json,hashlib,collections
from pathlib import Path
ROOT=Path.cwd();OUT=ROOT/"master10k_verified_label_overlay";OUT.mkdir(exist_ok=True)
DIRS=["openimages33","openimages33_shard_1500_4000","openimages33_shard_4000_6500","openimages33_shard_6500_9000","openimages33_parallel_tail"]
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def main():
 rows={};pins={}
 for d in DIRS:
  f=ROOT/d/"rows.jsonl";pins[str(f)]=sha(f)
  for line in f.read_text().splitlines():
   x=json.loads(line);i=x["id"]
   if i in rows and rows[i]["sha256"]!=x["sha256"]:raise ValueError("identity drift")
   rows[i]=x
 f=ROOT/"openimages33/labels.csv";pins[str(f)]=sha(f);lab=collections.defaultdict(dict);conflicts=set();raw=collections.Counter();sources=collections.Counter()
 with f.open(newline="",encoding="utf-8-sig") as h:
  for x in csv.DictReader(h):
   i=x["ImageID"]
   if i not in rows:continue
   v=x["Confidence"].strip();raw[v]+=1;sources[x["Source"]]+=1
   if v not in ("0","0.0","1","1.0"):continue
   k=x["LabelName"];v=int(float(v))
   if k in lab[i] and lab[i][k]!=v:conflicts.add((i,k))
   lab[i][k]=v
 for i,k in conflicts:del lab[i][k]
 old=collections.Counter();new=collections.Counter();added=collections.Counter();changed=collections.Counter();missing=collections.Counter()
 out=OUT/"labels.jsonl"
 with out.open("w") as w:
  for i,x in sorted(rows.items()):
   a=x["labels"];b=lab[i]
   old.update(str(v) for v in a.values());new.update(str(v) for v in b.values())
   added.update(str(v) for k,v in b.items() if k not in a);changed.update(str(v) for k,v in b.items() if k in a and a[k]!=v);missing.update(str(v) for k,v in a.items() if k not in b)
   w.write(json.dumps({"id":i,"sha256":x["sha256"],"labels":b,"source_csv_sha256":pins[str(f)]})+"\n")
 s={"status":"VERIFIED_LABEL_SOURCE_OVERLAY_ONLY","images":len(rows),"images_with_labels":sum(bool(v) for v in lab.values()),"raw_confidence_values":dict(raw),"annotation_sources":dict(sources),"prior_journal_labels":dict(old),"reparsed_labels":dict(new),"added":dict(added),"changed":dict(changed),"journal_only":dict(missing),"conflicting_pairs_excluded":len(conflicts),"overlay_sha256":sha(out),"source_pins":pins,"scope":"Source CSV parse only; no inferred labels, no final review or model inference. Missing labels unknown. Journal-only discrepancies must be investigated."}
 (OUT/"summary.json").write_text(json.dumps(s,indent=2));print(json.dumps(s),flush=True)
if __name__=="__main__":main()
