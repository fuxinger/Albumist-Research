#!/usr/bin/env python3
"""Actual Open Images/COCO overlap inventory, no inference or ground-truth approval.
Only exact unique class names; no guessed synonyms or hierarchy propagation.
"""
import csv,json,hashlib,collections
from pathlib import Path
ROOT=Path.cwd();OUT=ROOT/"master10k_detection_reference";OUT.mkdir(exist_ok=True)
COCO=("person bicycle car motorcycle airplane bus train truck boat traffic_light fire_hydrant stop_sign parking_meter bench bird cat dog horse sheep cow elephant bear zebra giraffe backpack umbrella handbag tie suitcase frisbee skis snowboard sports_ball kite baseball_bat baseball_glove skateboard surfboard tennis_racket bottle wine_glass cup fork knife spoon bowl banana apple sandwich orange broccoli carrot hot_dog pizza donut cake chair couch potted_plant bed dining_table toilet tv laptop mouse remote keyboard cell_phone microwave oven toaster sink refrigerator book clock vase scissors teddy_bear hair_drier toothbrush").split()
DIRS=["openimages33","openimages33_shard_1500_4000","openimages33_shard_4000_6500","openimages33_shard_6500_9000","openimages33_parallel_tail"]
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(x):return " ".join(x.replace("_"," ").casefold().split())
def main():
 rows={};pins={}
 for d in DIRS:
  f=ROOT/d/"rows.jsonl";raw=f.read_bytes()
  if raw and not raw.endswith(b"\n"):raw=raw[:raw.rfind(b"\n")+1]
  pins[str(f.relative_to(ROOT))]=sha(raw)
  for line in raw.splitlines():
   x=json.loads(line);i=x["id"]
   if i in rows and rows[i]["sha256"]!=x["sha256"]:raise ValueError("source ID drift")
   rows[i]=x
 overlay=ROOT/"master10k_verified_label_overlay/labels.jsonl";raw=overlay.read_bytes();pins[str(overlay.relative_to(ROOT))]=sha(raw);seen=set()
 for line in raw.splitlines():
  x=json.loads(line);i=x["id"]
  if i not in rows or i in seen or x["sha256"]!=rows[i]["sha256"]:raise ValueError("label overlay identity mismatch")
  seen.add(i);rows[i]["labels"]=x["labels"]
 if seen!=set(rows):raise ValueError("incomplete verified label overlay")
 base=ROOT/"master10k_reference_sources";f=base/"classes.csv";pins[str(f.relative_to(ROOT))]=sha(f.read_bytes());byname=collections.defaultdict(list)
 with f.open(encoding="utf-8-sig",newline="") as s:
  for x in csv.DictReader(s):byname[norm(x["DisplayName"])].append(x["LabelName"])
 mapping={x.replace("_"," "):byname[norm(x)][0] for x in COCO if len(byname[norm(x)])==1};inv={v:k for k,v in mapping.items()}
 f=base/"boxes.csv";pins[str(f.relative_to(ROOT))]=sha(f.read_bytes());boxes=collections.defaultdict(list)
 with f.open(encoding="utf-8-sig",newline="") as s:
  for x in csv.DictReader(s):
   if x["ImageID"] not in rows or x["LabelName"] not in inv:continue
   b=[float(x[k]) for k in ("XMin","YMin","XMax","YMax")]
   if not (0<=b[0]<b[2]<=1 and 0<=b[1]<b[3]<=1):raise ValueError("invalid box")
   boxes[(x["ImageID"],x["LabelName"])].append({"xyxy":b,"flags":{k:x[k] for k in ("IsOccluded","IsTruncated","IsGroupOf","IsDepiction","IsInside")},"source":x["Source"]})
 counts=collections.Counter();records=[]
 for i,x in rows.items():
  rotation=x.get("attribution",{}).get("Rotation")
  for label,oi in mapping.items():
   b=boxes.get((i,oi),[]);v=x["labels"].get(oi);state=None
   if b:
    if v==0:state="conflicting_label"
    elif any(z["flags"]["IsGroupOf"]!="0" or z["flags"]["IsDepiction"]!="0" for z in b):state="group_or_depiction_review"
    elif rotation not in ("0","0.0",0,0.):state="orientation_review"
    else:state="positive_box_candidate"
   elif v==0:state="verified_negative_candidate"
   elif v==1:state="positive_without_box_unknown"
   else:state="unjudged"
   counts[(label,x["split"],state)]+=1
   if state!="unjudged":records.append({"id":i,"sha256":x["sha256"],"split":x["split"],"group":x["group"],"category":label,"openimages_label":oi,"verified_image_label":v,"rotation":rotation,"boxes":b,"state":state})
 (OUT/"candidate_cases.jsonl").write_text("".join(json.dumps(x)+"\n" for x in records))
 summary={"status":"DETECTION_REFERENCE_INVENTORY_ONLY","source_pins":pins,"images":len(rows),"mapping":mapping,"unmapped_coco":[x.replace("_"," ") for x in COCO if x.replace("_"," ") not in mapping],"counts":[{"category":a,"split":b,"state":c,"count":n} for (a,b,c),n in sorted(counts.items())],"totals":dict(collections.Counter(x["state"] for x in records)),"candidate_file_sha256":sha((OUT/"candidate_cases.jsonl").read_bytes()),"reference_review":"pending","scope":"Exact name overlap only; ontology, annotation completeness, coordinate/EXIF orientation, rights and privacy must be reviewed. Unknowns not negatives. No official Open Images mAP claim."}
 (OUT/"summary.json").write_text(json.dumps(summary,indent=2));print(json.dumps({k:v for k,v in summary.items() if k not in ("counts","source_pins")}),flush=True)
if __name__=="__main__":main()
