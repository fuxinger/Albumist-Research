#!/usr/bin/env python3
"""Download two public detector weight artifacts only; never instantiate or run models."""
import hashlib,json,os,urllib.request
from pathlib import Path
OUT=Path("master10k_detector_assets");OUT.mkdir(exist_ok=True)
MODELS={
 "ssdlite320":{"url":"https://download.pytorch.org/models/ssdlite320_mobilenet_v3_large_coco-a79551df.pth","prefix":"a79551df","max_bytes":20*1024*1024},
 "fasterrcnn320":{"url":"https://download.pytorch.org/models/fasterrcnn_mobilenet_v3_large_320_fpn-907ea3f9.pth","prefix":"907ea3f9","max_bytes":100*1024*1024}
}
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def main():
 receipts={};errors={}
 for name,spec in MODELS.items():
  try:
   p=OUT/(name+".pth");t=p.with_suffix(".part")
   if not p.exists() or not sha(p).startswith(spec["prefix"]):
    n=0
    with urllib.request.urlopen(spec["url"],timeout=45) as q,t.open("wb") as w:
     if q.status!=200:raise ValueError("HTTP "+str(q.status))
     for b in iter(lambda:q.read(1024*1024),b""):
      n+=len(b)
      if n>spec["max_bytes"]:raise ValueError("weight size limit")
      w.write(b)
    if not sha(t).startswith(spec["prefix"]):raise ValueError("publisher hash prefix mismatch")
    os.replace(t,p)
   receipts[name]={"url":spec["url"],"path":str(p),"sha256":sha(p),"bytes":p.stat().st_size,"publisher_prefix":spec["prefix"],"rights_status":"pending review","forward_executed":False}
  except Exception as e:errors[name]=str(e)
 result={"scope":"Physical model weights only, no inference, no product license or device compatibility approval.","weights":receipts,"errors":errors}
 (OUT/"summary.json").write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
if __name__=="__main__":main()
