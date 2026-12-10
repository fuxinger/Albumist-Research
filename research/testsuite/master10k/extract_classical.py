#!/usr/bin/env python3
"""CPU classical baseline on every approved image. Same checkpoint contract as AI arms.
RGB histogram, spatial RGB moments, gradient histogram, grayscale thumbnail.
No trainable or pretrained network. No product claims.
"""
import argparse,hashlib,io,json,os,sys,time,zipfile,fcntl
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(x,msg):
 if not x:raise ValueError(msg)
def atomic(p,x):
 t=p.with_suffix(".tmp");t.write_text(json.dumps(x,indent=2));os.replace(t,p)
def descriptor(im):
 a=np.asarray(ImageOps.exif_transpose(im).convert("RGB").resize((64,64),Image.Resampling.BILINEAR),dtype=np.float32)/255
 blocks=[]
 for y in range(0,64,16):
  for x in range(0,64,16):
   v=a[y:y+16,x:x+16];blocks.extend([v.mean((0,1)),v.std((0,1))])
 spatial=np.concatenate(blocks)
 hist=np.concatenate([np.histogram(a[:,:,i],bins=16,range=(0,1))[0] for i in range(3)]).astype(np.float32)
 g=a@np.array([.299,.587,.114],dtype=np.float32);dy,dx=np.gradient(g)
 angle=(np.arctan2(dy,dx)+np.pi)%(2*np.pi);mag=np.hypot(dx,dy)
 grad=np.concatenate([np.histogram(angle[y:y+16,x:x+16],bins=8,range=(0,2*np.pi),weights=mag[y:y+16,x:x+16])[0] for y in range(0,64,16) for x in range(0,64,16)])
 thumb=g.reshape(8,8,8,8).mean((1,3)).ravel()
 v=np.concatenate([b/(np.linalg.norm(b)+1e-12) for b in (spatial,hist,grad,thumb)]).astype(np.float32)
 n=np.linalg.norm(v);need(n>0 and np.isfinite(v).all(),"invalid descriptor");return v/n
def main():
 p=argparse.ArgumentParser();p.add_argument("--manifest",type=Path,required=True);p.add_argument("--gate",type=Path,required=True);p.add_argument("--root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--phase-seconds",type=int,default=540);a=p.parse_args()
 mh=sha(a.manifest);m=json.loads(a.manifest.read_text());g=json.loads(a.gate.read_text());need(m["frozen"] is True and m["schema"]=="albumist-master10k-v1" and g["status"]=="PASS_INPUT_GATE_ONLY" and g["manifest_sha256"]==mh and g["kinds"]["natural_photo"]>=10000,"unapproved corpus")
 rows=[x for x in m["rows"] if x["kind"] in ("natural_photo","catalog","document_photo","document_scan","screenshot","synthetic")]
 need(sum(x["kind"]=="natural_photo" for x in rows)>=10000,"insufficient natural photos")
 need(1<=a.phase_seconds<=720,"phase limit")
 ident={"manifest":mh,"code":sha(Path(__file__)),"numpy":np.__version__,"pillow":Image.__version__,"descriptor":"spatial/hist/grad/thumb-v1"}
 key=hashlib.sha256(json.dumps(ident,sort_keys=True).encode()).hexdigest();out=a.out/("classical-"+key);out.mkdir(parents=True,exist_ok=True)
 lock=(out/"writer.lock").open("a");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 t0=time.monotonic();zips={};records=[]
 def media(n):
  p=(a.root.resolve()/n).resolve();need(p.is_relative_to(a.root.resolve()),"path escape");return p
 def image(x):
  if x.get("archive_path"):
   p=media(x["archive_path"])
   if p not in zips:
    need(sha(p)==x["archive_sha256"],"archive changed");zips[p]=zipfile.ZipFile(p)
   b=zips[p].read(x["member"])
  else:b=media(x["path"]).read_bytes()
  need(hashlib.sha256(b).hexdigest()==x["sha256"],"image changed")
  with Image.open(io.BytesIO(b)) as im:return descriptor(im)
 try:
  for i in range(0,len(rows),64):
   batch=rows[i:i+64];ids=[x["sha256"] for x in batch];p=out/f"{i:06d}.npy";q=out/f"{i:06d}.json"
   if p.exists() and q.exists():
    c=json.loads(q.read_text());need(c["input_sha256"]==ids and c["feature_sha256"]==sha(p),"checkpoint changed")
    z=np.load(p,allow_pickle=False);need(z.shape==(len(batch),336) and np.isfinite(z).all(),"bad feature shape")
   else:
    if time.monotonic()-t0>a.phase_seconds:break
    z=np.stack([image(x) for x in batch]);need(z.shape==(len(batch),336),"descriptor dimension")
    tmp=p.with_suffix(".tmp")
    with tmp.open("wb") as f:np.save(f,z,allow_pickle=False)
    os.replace(tmp,p);c={"start":i,"count":len(batch),"input_sha256":ids,"feature_sha256":sha(p)};atomic(q,c)
   records.append(c)
   atomic(out/"checkpoint.json",{"arm":"classical","manifest_sha256":mh,"total":len(rows),"processed":sum(x["count"] for x in records),"dim":336,"chunks":records,"execution_identity":key,"complete":sum(x["count"] for x in records)==len(rows)})
 finally:
  for z in zips.values():z.close()
 return 0 if sum(x["count"] for x in records)==len(rows) else 75
if __name__=="__main__":sys.exit(main())
