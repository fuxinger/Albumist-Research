#!/usr/bin/env python3
"""Real verified label-derived T10/T11 reference candidates, dev/validation only.
No inference, no adjudication, no holdout-label inspection, no user-preference truth."""
import csv,json,hashlib,collections,unicodedata
from pathlib import Path
ROOT=Path.cwd();OUT=ROOT/"master10k_reference_candidates_devval";OUT.mkdir(exist_ok=True)
PIN="52cd0c531bc17cf1d83cd1455e5917ddf96687061b161b7f989d4f4669efcb9d"
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(s):return " ".join(unicodedata.normalize("NFKC",s).casefold().split())
def main():
 raw=(ROOT/"master10k_admission/candidate_manifest.json").read_bytes()
 if sha(raw)!=PIN:raise ValueError("candidate pin drift")
 m=json.loads(raw);assert m["frozen"] is False
 # Only development/validation image labels accessed; no holdout label inventory or query selection.
 rows=[x for x in m["rows"] if x["split"] in ("dev","validation") and x["source"]=="openimages-v7"]
 base=ROOT/"master10k_reference_sources";f=base/"classes.csv";craw=f.read_bytes();names={}
 with f.open(encoding="utf-8-sig",newline="") as s:
  for x in csv.DictReader(s):
   if x["LabelName"] in names:raise ValueError("duplicate ontology id")
   names[x["LabelName"]]=x["DisplayName"]
 inverse=collections.defaultdict(list)
 for c,n in names.items():inverse[norm(n)].append(c)
 # Keep source labels only. No expansion through class hierarchy, captions or synonyms.
 by=collections.defaultdict(list);groups=collections.defaultdict(set)
 for x in rows:
  g=[a for a in x["groups"] if a.startswith("component:")];assert len(g)==1
  for c,v in x["labels"].items():
   assert type(v)==int and v in (0,1)
   k=(c,x["split"],v);by[k].append(x["id"]);groups[k].add(g[0])
 supported=sorted(c for c in {k[0] for k in by} if all(len(groups[c,p,v])>=5 for p in ("dev","validation") for v in (0,1)))
 eligible=[c for c in supported if c in names and len(inverse[norm(names[c])])==1 and norm(names[c])]
 records=[];totals=collections.Counter();gallery_sizes=[];group_counts=[]
 for c in eligible:
  for p in ("dev","validation"):
   pos=sorted(by[c,p,1]);neg=sorted(by[c,p,0]);assert not set(pos)&set(neg)
   records.append({"id":"label:"+c+":"+p,"class":c,"concept_en":names[c],"split":p,"positive_ids":pos,"negative_ids":neg,"positive_groups":len(groups[c,p,1]),"negative_groups":len(groups[c,p,0]),"scope":"exact human-verified concept membership; search/album proxy only","reference_review":"pending"})
   totals[p,"positive"]+=len(pos);totals[p,"negative"]+=len(neg);gallery_sizes.append(len(pos)+len(neg));group_counts.extend([len(groups[c,p,1]),len(groups[c,p,0])])
 p=OUT/"verified_concept_galleries.jsonl";p.write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in records))
 # Actual independent human caption inventory, held apart from observations and query truth.
 ids={x["id"]:x for x in rows};caps=collections.defaultdict(list);cp=base/"captions.jsonl";total=0
 with cp.open(encoding="utf-8") as f:
  for l in f:
   x=json.loads(l);i=str(x["image_id"])
   if i in ids and isinstance(x.get("caption"),str) and x["caption"].strip():
    caps[i].append(x["caption"]);total+=1
 d=OUT/"reference_captions_devval.jsonl";d.write_text("".join(json.dumps({"id":i,"sha256":ids[i]["sha256"],"split":ids[i]["split"],"captions":v,"reference_only":True,"privacy_review":"pending"},ensure_ascii=False)+"\n" for i,v in sorted(caps.items())))
 result={"status":"DEVVAL_REFERENCE_CANDIDATES_ONLY","manifest_sha256":PIN,"ontology_sha256":sha(craw),"caption_source_sha256":sha(cp.read_bytes()),"eligible_input_images":len(rows),"supported_concepts":len(supported),"unambiguous_exact_name_concepts":len(eligible),"excluded_ambiguous_or_missing_names":len(supported)-len(eligible),"gallery_candidates":len(records),"judged_label_assignments":[{"split":p,"value":v,"count":n} for (p,v),n in sorted(totals.items())],"gallery_size_range":[min(gallery_sizes),max(gallery_sizes)],"group_count_range_per_label_value":[min(group_counts),max(group_counts)],"gallery_sha256":sha(p.read_bytes()),"caption_reference_images":len(caps),"caption_reference_count":total,"caption_reference_images_by_split":dict(collections.Counter(ids[i]["split"] for i in caps)),"caption_reference_sha256":sha(d.read_bytes()),"scope":"Every known positive/negative for each exact-name concept in each development/validation partition. Unknown is not negative. Not free-form query relevance, personal preference or independent case-level statistics; correlated galleries share images/groups, use suitable clustered analysis. Captions reference only, never observation text. No rights/privacy/reference review, no model forwards, no holdout label inspection.","model_tests_authorized":False}
 (OUT/"summary.json").write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
if __name__=="__main__":main()
