#!/usr/bin/env python3
"""Small, license-documented TinyCLIP replacement candidate; acquire only.
Also inventory actual corrected human-label group support, no model execution."""
import csv,json,hashlib,collections,urllib.request,re,os
from pathlib import Path
ROOT=Path.cwd();OUT=ROOT/"master10k_tinyclip_assets";OUT.mkdir(exist_ok=True)
MODEL="wkcn/TinyCLIP-ViT-8M-16-Text-3M-YFCC15M"
DIRS=["openimages33","openimages33_shard_1500_4000","openimages33_shard_4000_6500","openimages33_shard_6500_9000","openimages33_parallel_tail"]
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def get(name,url,limit):
 p=OUT/name;tmp=p.with_suffix(p.suffix+".part")
 try:
  with urllib.request.urlopen(url,timeout=40) as f,tmp.open("wb") as w:
   n=0
   for b in iter(lambda:f.read(1024*1024),b""):
    n+=len(b)
    if n>limit:raise ValueError("asset size cap")
    w.write(b)
  if not n:raise ValueError("empty artifact")
  os.replace(tmp,p)
  return {"url":url,"sha256":sha(p),"bytes":n}
 finally:tmp.unlink(missing_ok=True)
def labels():
 rows={}
 for d in DIRS:
  for line in (ROOT/d/"rows.jsonl").read_text().splitlines():
   x=json.loads(line);i=x["id"]
   if i in rows and rows[i]["sha256"]!=x["sha256"]:raise ValueError("source identity drift")
   rows[i]=x
 path=ROOT/"master10k_verified_label_overlay/labels.jsonl";seen=set();groups=collections.defaultdict(set);counts=collections.Counter();labelvalues=collections.Counter()
 for line in path.read_text().splitlines():
  x=json.loads(line);i=x["id"];r=rows[i]
  if i in seen or x["sha256"]!=r["sha256"]:raise ValueError("overlay drift")
  seen.add(i)
  for c,v in x["labels"].items():
   if type(v)!=int or v not in (0,1):raise ValueError("invalid verified label")
   k=(c,r["split"],v);groups[k].add(r["group"]);counts[k]+=1;labelvalues[v]+=1
 if seen!=set(rows):raise ValueError("incomplete label overlay")
 classes={c for c,s,v in counts}
 def eligible(c,s):return all(len(groups[(c,s,v)])>=5 for v in (0,1))
 dev=sorted(c for c in classes if eligible(c,"dev"))
 val=sorted(c for c in dev if eligible(c,"validation"))
 hold=sorted(c for c in val if eligible(c,"holdout"))
 p=OUT/"semantic_support.json";p.write_text(json.dumps({"scope":"Descriptive preadmission support by source-author group, not independent final component groups; no performance or selection based on holdout.","rows": [{"class":c,"split":s,"value":v,"images":counts[(c,s,v)],"source_groups":len(gs)} for (c,s,v),gs in sorted(groups.items())]},indent=2))
 return {"images":len(rows),"classes":len(classes),"label_values":dict(labelvalues),"dev_supported_classes":len(dev),"dev_validation_supported_classes":len(val),"all_three_supported_classes":len(hold),"minimum_groups_each_value":5,"overlay_sha256":sha(path),"support_sha256":sha(p),"final_group_review":"pending"}
def main():
 s={"scope":"Physical public asset acquisition and actual label-support inventory only. No inference, final rights or corpus approval.","model":MODEL,"files":{},"errors":{}}
 try:s["semantic_label_support"]=labels()
 except Exception as e:s["errors"]["labels"]=str(e)
 try:
  s["files"]["hf_model_api.json"]=get("hf_model_api.json","https://huggingface.co/api/models/"+MODEL,4*1024*1024)
  m=json.loads((OUT/"hf_model_api.json").read_text());rev=m["sha"];license=m.get("cardData",{}).get("license");s["revision"]=rev;s["declared_license"]=license
  if not re.fullmatch("[0-9a-f]{40}",rev) or license!="mit":raise ValueError("unapproved/changed model revision or license")
  names={x["rfilename"] for x in m["siblings"]};s["available_files"]=sorted(names)
  base="https://huggingface.co/"+MODEL+"/resolve/"+rev+"/"
  for name in ("README.md","config.json","preprocessor_config.json","tokenizer.json","tokenizer_config.json","special_tokens_map.json","vocab.json","merges.txt","model.safetensors"):
   if name not in names:continue
   try:s["files"][name]=get(name,base+name,120*1024*1024 if name.endswith(".safetensors") else 15*1024*1024)
   except Exception as e:s["errors"][name]=str(e)
  s["safetensors_acquired"]="model.safetensors" in s["files"];s["product_rights_review"]="pending exact weight and upstream dependencies review"
  if not s["safetensors_acquired"]:s["errors"]["weight"]="No safe checkpoint acquired; no pickle execution or automatic model-code trust."
 except Exception as e:s["errors"]["model"]=str(e)
 (OUT/"summary.json").write_text(json.dumps(s,indent=2));print(json.dumps(s),flush=True)
if __name__=="__main__":main()
