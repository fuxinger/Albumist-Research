#!/usr/bin/env python3
"""Acquire official XFeat and SSCD artifacts only. Never import or execute model code."""
import hashlib,json,os,urllib.request
from pathlib import Path
OUT=Path("master10k_geometry_assets");OUT.mkdir(exist_ok=True)
X="https://raw.githubusercontent.com/verlab/accelerated_features/e92685f57f8318b18725c5c8c0bd28c7fe188d9a/"
S="https://raw.githubusercontent.com/facebookresearch/sscd-copy-detection/95902662f2217a5f4aa45f2a3fc70a01dfd3b66a/"
FILES={**{"xfeat/"+p:X+p for p in ("LICENSE","README.md","modules/xfeat.py","modules/model.py","modules/interpolator.py","weights/xfeat.pt")},"sscd/LICENSE":S+"LICENSE","sscd/README.md":S+"README.md","sscd/sscd_disc_mixup.torchscript.pt":"https://dl.fbaipublicfiles.com/sscd-copy-detection/sscd_disc_mixup.torchscript.pt"}
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def get(name,url):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);receipt=p.with_name(p.name+".receipt.json")
 if p.is_file() and receipt.is_file():
  x=json.loads(receipt.read_text())
  if x["url"]==url and x["sha256"]==sha(p) and x["bytes"]==p.stat().st_size:return x
 t=p.with_name(p.name+".part");h=hashlib.sha256();n=0
 try:
  with urllib.request.urlopen(url,timeout=45) as q,t.open("wb") as w:
   if q.status!=200:raise ValueError("HTTP "+str(q.status))
   for b in iter(lambda:q.read(1024*1024),b""):
    n+=len(b)
    if n>180*1024*1024:raise ValueError("asset size limit")
    h.update(b);w.write(b)
  if n==0:raise ValueError("empty file")
  if name.endswith(".pt") and n<10000:raise ValueError("unexpected weight size")
  os.replace(t,p);x={"url":url,"path":str(p),"sha256":h.hexdigest(),"bytes":n,"forward_executed":False,"weight_rights_review":"pending"};receipt.write_text(json.dumps(x));return x
 finally:
  if t.exists():t.unlink()
def main():
 s={"scope":"Physical public code/weight acquisition only. Code license is not blanket model-weight/product approval.","sources":{"xfeat":{"commit":"e92685f57f8318b18725c5c8c0bd28c7fe188d9a","code_license":"Apache-2.0"},"sscd":{"commit":"95902662f2217a5f4aa45f2a3fc70a01dfd3b66a","code_license":"MIT"}},"files":{},"errors":{}}
 for name,url in FILES.items():
  try:s["files"][name]=get(name,url)
  except Exception as e:s["errors"][name]=str(e)
  (OUT/"summary.json").write_text(json.dumps(s,indent=2))
 print(json.dumps(s),flush=True)
if __name__=="__main__":main()
