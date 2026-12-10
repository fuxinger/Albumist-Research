#!/usr/bin/env python3
"""Real perceptual candidate audit (not a model benchmark). Keep all media.
Read each image once for hashes, checkpoint, compare all pairs within fixed radii.
No automatic duplicate verdict or split/rights approval.
"""
import csv,hashlib,io,json,os,time,zipfile,threading,collections,concurrent.futures,shutil
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps,ImageFile
from scipy.fft import dctn
ImageFile.LOAD_TRUNCATED_IMAGES=False
ROOT=Path.cwd().resolve();OUT=ROOT/"master10k_perceptual";OUT.mkdir(exist_ok=True)
VERSION="phash-dct32-low8-median-noDC-dhash9x8-exif-v1"
def sha(b):return hashlib.sha256(b).hexdigest()
def fs(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def safe(n):
 p=(ROOT/n).resolve()
 if not p.is_relative_to(ROOT):raise ValueError("outside project")
 return p
def atomic(p,x):
 t=p.with_suffix(".tmp");t.write_text(json.dumps(x,ensure_ascii=False,indent=2));os.replace(t,p)
def bitstr(v):
 return format(sum(int(x)<<i for i,x in enumerate(v)),"016x")
def descriptor(b):
 with Image.open(io.BytesIO(b)) as im:
  g=ImageOps.exif_transpose(im).convert("L");a=np.asarray(g.resize((32,32),Image.Resampling.LANCZOS),dtype=np.float64)
  z=dctn(a,norm="ortho")[:8,:8].ravel();p=z>np.median(z[1:]);p[0]=False
  d=np.asarray(g.resize((9,8),Image.Resampling.LANCZOS),dtype=np.int16)
  return bitstr(p),bitstr((d[:,1:]>d[:,:-1]).ravel())
def snapshot():
 # Existing candidate inventory plus append-only acquisition journal; exact duplicate bytes remain represented.
 f=ROOT/"master10k_reconciled/candidate_manifest.json";base=json.loads(f.read_text());rows={(x["source"],x["id"]):x for x in base["rows"]};pins={str(f.relative_to(ROOT)):fs(f)}
 for d in ["openimages33","openimages33_shard_1500_4000","openimages33_shard_4000_6500","openimages33_shard_6500_9000","openimages33_parallel_tail"]:
  f=ROOT/d/"rows.jsonl";raw=f.read_bytes()
  if raw and not raw.endswith(b"\n"):raw=raw[:raw.rfind(b"\n")+1]
  pins[str(f.relative_to(ROOT))]=sha(raw)
  for line in raw.splitlines():
   x=json.loads(line);k=(x["source"],x["id"])
   if k in rows and rows[k]["sha256"]!=x["sha256"]:raise ValueError("acquisition journal identity drift")
   rows[k]=dict(x,kind="natural_photo")
 return list(rows.values()),pins
def main():
 t=time.monotonic();rows,pins=snapshot();j=OUT/"hashes.jsonl";cache={}
 if j.exists():
  for line in j.read_text().splitlines():
   x=json.loads(line)
   if x["version"]==VERSION:cache[x["sha256"]]=x
 # Copy each previously pinned archive once into local scratch; open independently per thread.
 archives={}
 for x in rows:
  if x.get("archive_path") or x.get("zip_path"):
   n=x.get("archive_path") or x["zip_path"];h=x.get("archive_sha256") or x["archive"]
   if n in archives:continue
   p=Path("/tmp")/("albumist-perceptual-"+h+".zip")
   if not p.exists():shutil.copyfile(safe(n),p)
   if fs(p)!=h:raise ValueError("archive hash mismatch")
   archives[n]=p
 tls=threading.local()
 def worker(x):
  try:
   n=x.get("archive_path") or x.get("zip_path")
   if n:
    if not hasattr(tls,"zips"):tls.zips={}
    if n not in tls.zips:tls.zips[n]=zipfile.ZipFile(archives[n])
    b=tls.zips[n].read(x["member"])
   else:b=safe(x["path"]).read_bytes()
   if len(b)!=x["bytes"] or sha(b)!=x["sha256"]:raise ValueError("size/hash mismatch")
   p,d=descriptor(b);return {"version":VERSION,"sha256":x["sha256"],"phash":p,"dhash":d},None
  except Exception as e:return None,{"source":x["source"],"id":x["id"],"error":str(e)}
 missing=[x for x in rows if x["sha256"] not in cache];errors=[]
 with j.open("a") as out,concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
  for i in range(0,len(missing),64):
   if time.monotonic()-t>540:break
   for rec,err in ex.map(worker,missing[i:i+64]):
    if err:errors.append(err)
    else:
     cache[rec["sha256"]]=rec;out.write(json.dumps(rec)+"\n")
   out.flush()
   if i%512==0:print(json.dumps({"hashed":len(cache),"remaining_snapshot":sum(x["sha256"] not in cache for x in rows)}),flush=True)
 valid=[x for x in rows if x["sha256"] in cache];pending=len(rows)-len(valid)
 result={"scope":"Perceptual duplicate candidate audit only; no model inference, rights approval, or automatic near-duplicate decision.","algorithm":VERSION,"snapshot_pins":pins,"rows":len(rows),"hashed_rows":len(valid),"pending":pending,"errors":errors,"complete_snapshot":pending==0,"model_tests_authorized":False}
 if not pending:
  # Exact all-pairs compare, blockwise. Retain all candidates, including same-split pairs.
  p=np.array([int(cache[x["sha256"]]["phash"],16) for x in valid],dtype=np.uint64);d=np.array([int(cache[x["sha256"]]["dhash"],16) for x in valid],dtype=np.uint64)
  count=cross=exact=0;limit=250000;overflow=False
  with (OUT/"candidate_pairs.jsonl").open("w") as w:
   for i in range(0,len(valid),128):
    if time.monotonic()-t>630:overflow=True;break
    j2=min(i+128,len(valid));pp=np.bitwise_count(p[i:j2,None]^p[None,:]);dd=np.bitwise_count(d[i:j2,None]^d[None,:])
    a,b=np.nonzero((pp<=6)|(dd<=4))
    for k,l in zip(a,b):
     k=int(k)+i;l=int(l)
     if l<=k:continue
     x,y=valid[k],valid[l];count+=1;cross+=x["split"]!=y["split"];exact+=x["sha256"]==y["sha256"]
     if count<=limit:w.write(json.dumps({"a":{"source":x["source"],"id":x["id"],"sha256":x["sha256"],"split":x["split"]},"b":{"source":y["source"],"id":y["id"],"sha256":y["sha256"],"split":y["split"]},"phash_distance":int(pp[k-i,l]),"dhash_distance":int(dd[k-i,l])})+"\n")
    if count>limit:overflow=True;break
  result.update(candidate_pairs=count,cross_split_candidates=cross,exact_pairs=exact,pair_scan_complete=not overflow,phash_radius=6,dhash_radius=4,pair_output_sha256=fs(OUT/"candidate_pairs.jsonl"))
 else:result["pair_scan_complete"]=False
 result["elapsed_seconds"]=round(time.monotonic()-t,1);atomic(OUT/"summary.json",result);print(json.dumps({k:v for k,v in result.items() if k not in ("snapshot_pins","errors")}),flush=True)
if __name__=="__main__":main()
