#!/usr/bin/env python3
"""Acquire official public annotations, not image pixels or model predictions.
Retain entire source files locally for future corpus extensions. No private inputs.
"""
import csv,json,hashlib,collections,urllib.request,os
from pathlib import Path
ROOT=Path.cwd();OUT=ROOT/"master10k_reference_sources";OUT.mkdir(exist_ok=True)
URLS={
 "boxes.csv":"https://storage.googleapis.com/openimages/v5/validation-annotations-bbox.csv",
 "captions.jsonl":"https://storage.googleapis.com/localized-narratives/annotations/open_images_validation_captions.jsonl",
 "classes.csv":"https://storage.googleapis.com/openimages/v7/oidv7-class-descriptions.csv"
}
LIMIT=200*1024*1024
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def get(name,url):
 p=OUT/name;receipt=OUT/(name+".receipt.json")
 if p.is_file() and receipt.is_file():
  x=json.loads(receipt.read_text())
  if x["url"]==url and x["sha256"]==sha(p) and x["bytes"]==p.stat().st_size:return x
 t=p.with_suffix(".part");n=0;h=hashlib.sha256()
 with urllib.request.urlopen(url,timeout=45) as q,t.open("wb") as w:
  if q.status!=200:raise ValueError("HTTP "+str(q.status))
  for b in iter(lambda:q.read(1024*1024),b""):
   n+=len(b)
   if n>LIMIT:raise ValueError("annotation size limit")
   h.update(b);w.write(b)
 os.replace(t,p);x={"url":url,"sha256":h.hexdigest(),"bytes":n};receipt.write_text(json.dumps(x));return x
def main():
 m=json.loads((ROOT/"master10k_reconciled/candidate_manifest.json").read_text())
 rows={x["id"]:x for x in m["rows"] if x["source"]=="openimages-v7"}
 result={"scope":"Actual public human annotation inventory, not reviewed task ground truth or corpus approval.","manifest_sha256":sha(ROOT/"master10k_reconciled/candidate_manifest.json"),"image_rows":len(rows),"sources":{},"errors":{}}
 for name,url in URLS.items():
  try:result["sources"][name]=get(name,url)
  except Exception as e:result["errors"][name]=str(e)
 if "boxes.csv" in result["sources"]:
  boxes=collections.defaultdict(list);bad=0;total=0
  with (OUT/"boxes.csv").open(newline="",encoding="utf-8-sig") as f:
   reader=csv.DictReader(f);assert {"ImageID","LabelName","XMin","XMax","YMin","YMax","IsGroupOf"}<=set(reader.fieldnames)
   for x in reader:
    total+=1
    if x["ImageID"] not in rows:continue
    a,b,c,d=map(float,[x["XMin"],x["YMin"],x["XMax"],x["YMax"]])
    if not (0<=a<c<=1 and 0<=b<d<=1):bad+=1;continue
    boxes[x["ImageID"]].append({"label":x["LabelName"],"xyxy":[a,b,c,d],"source":x.get("Source"),"flags":{k:x.get(k) for k in ("IsOccluded","IsTruncated","IsGroupOf","IsDepiction","IsInside")}})
  (OUT/"matched_boxes.json").write_text(json.dumps(boxes))
  result["boxes"]={"source_rows":total,"matched_images":len(boxes),"matched_boxes":sum(map(len,boxes.values())),"classes":len({x["label"] for v in boxes.values() for x in v}),"invalid_matched_boxes":bad,"missing_images":len(rows)-len(boxes),"by_split":dict(collections.Counter(rows[i]["split"] for i in boxes)),"scope":"Coordinates and flags retained; orientation, ontology, group-of and verified-negative review required. Missing boxes are not negatives."}
 if "captions.jsonl" in result["sources"]:
  captions=collections.defaultdict(list);total=0
  with (OUT/"captions.jsonl").open(encoding="utf-8") as f:
   for line in f:
    x=json.loads(line);total+=1;i=x["image_id"]
    if i in rows and isinstance(x.get("caption"),str) and x["caption"].strip():captions[i].append(x["caption"])
  (OUT/"matched_captions.json").write_text(json.dumps(captions,ensure_ascii=False))
  result["captions"]={"source_rows":total,"matched_images":len(captions),"matched_captions":sum(map(len,captions.values())),"by_split":dict(collections.Counter(rows[i]["split"] for i in captions)),"scope":"Human captions retained locally, require privacy review and adjudicated query relevance. Other images cannot automatically be negatives."}
 if "classes.csv" in result["sources"]:
  with (OUT/"classes.csv").open(encoding="utf-8-sig") as f:classes={x[0]:x[1] for x in csv.reader(f) if len(x)==2}
  labels={k for x in rows.values() for k in x["labels"]};result["class_names"]={"matched":len(labels&classes.keys()),"missing":len(labels-classes.keys())}
 (OUT/"summary.json").write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
if __name__=="__main__":main()
