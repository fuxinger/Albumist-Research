#!/usr/bin/env python3
"""Actual quality-reference acquisition, matched to original Flickr IDs only.
Never treat source-ID match as verified pixel identity or independent holdout.
No model execution or final corpus approval."""
import csv,hashlib,json,math,os,re,collections,urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path.cwd();OUT=ROOT/"master10k_quality_reference";OUT.mkdir(exist_ok=True)
URLS={
 "koniq_author.csv":"https://raw.githubusercontent.com/subpic/koniq/1c271570ac83aeb6aa8e7ff25449f3299b0d2e53/metadata/koniq10k_distributions_sets.csv",
 "koniqpp.csv":"https://datasets.vqa.mmsp-kn.de/archives/koniq%2B%2B/koniq%2B%2Bdatabase_distributions.csv"
}
DIRS=["openimages33","openimages33_shard_1500_4000","openimages33_shard_4000_6500","openimages33_shard_6500_9000","openimages33_parallel_tail"]
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def get(item):
 name,url=item;p=OUT/name;receipt=p.with_suffix(".receipt.json")
 if p.is_file() and receipt.is_file():
  x=json.loads(receipt.read_text())
  if x["url"]==url and x["sha256"]==sha(p):return name,x,None
 tmp=p.with_suffix(".part")
 try:
  with urllib.request.urlopen(url,timeout=30) as f,tmp.open("wb") as w:
   n=0
   for b in iter(lambda:f.read(1024*1024),b""):
    n+=len(b)
    if n>15*1024*1024:raise ValueError("metadata exceeds size cap")
    w.write(b)
  if n<1000:raise ValueError("unexpected source size")
  with tmp.open(encoding="utf-8-sig",newline="") as f:
   reader=csv.DictReader(f);header=reader.fieldnames or []
   key="image_name" if name=="koniq_author.csv" else "filename"
   if key not in header:raise ValueError("unexpected CSV schema: "+str(header)[:200])
  os.replace(tmp,p);x={"url":url,"sha256":sha(p),"bytes":n,"columns":header};receipt.write_text(json.dumps(x));return name,x,None
 except Exception as e:return name,None,str(e)
 finally:tmp.unlink(missing_ok=True)
def main():
 s={"scope":"Source annotations and same-original-ID overlap only; no verified image-pixel equivalence, ratings transfer or model results.","files":{},"errors":{}}
 with ThreadPoolExecutor(max_workers=2) as ex:
  for name,x,e in ex.map(get,URLS.items()):
   if e:s["errors"][name]=e
   else:s["files"][name]=x
 index=collections.defaultdict(list);pins={}
 for d in DIRS:
  f=ROOT/d/"rows.jsonl";pins[str(f.relative_to(ROOT))]=sha(f)
  for line in f.read_text().splitlines():
   x=json.loads(line);u=x.get("attribution",{}).get("OriginalLandingURL") or ""
   m=re.search(r"^https?://(?:www\.)?flickr\.com/photos/[^/]+/([0-9]+)(?:/|$)",u)
   if m:index[m[1]].append({"id":x["id"],"sha256":x["sha256"],"split":x["split"],"source_group":x["group"]})
 s["source_pins"]=pins;s["indexed_flickr_ids"]=len(index)
 for name,x in s["files"].items():
  p=OUT/name;key="image_name" if name=="koniq_author.csv" else "filename";score="MOS" if name=="koniq_author.csv" else "qmos";rows=[];matches=[];seen=set();invalid=0;groups=collections.Counter()
  with p.open(encoding="utf-8-sig",newline="") as f:
   for row in csv.DictReader(f):
    m=re.fullmatch(r"([0-9]+)\.(?:jpg|jpeg)",row[key],re.I)
    try:v=float(row[score]);assert math.isfinite(v)
    except Exception:invalid+=1;continue
    if not m or row[key] in seen:invalid+=1;continue
    seen.add(row[key]);i=m[1];rows.append(v);groups[row.get("set","unassigned")]+=1
    for target in index.get(i,[]):matches.append({"photo":target,"quality_reference":row,"flickr_id":i,"status":"source_id_candidate_only"})
  o=OUT/(name+".overlap.json");o.write_text(json.dumps(matches,indent=2))
  s[name]={"valid_rows":len(rows),"invalid_rows":invalid,"score_range":[min(rows),max(rows)] if rows else None,"original_published_splits":dict(groups),"matching_source_ids":len({x["flickr_id"] for x in matches}),"matching_records":len(matches),"overlap_sha256":sha(o),"warning":"Original source ID alone does not establish exact crop/resolution/edit or transferability of technical ratings. Source dataset training membership must be screened per model."}
 (OUT/"summary.json").write_text(json.dumps(s,indent=2));print(json.dumps(s),flush=True)
if __name__=="__main__":main()
