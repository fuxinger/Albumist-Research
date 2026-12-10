#!/usr/bin/env python3
"""Full-corpus specialist geometry/copy features, gated, offline and restartable.
XFeat, ORB and SSCD are complementary, not interchangeable relation labels.
"""
import argparse,json,math,os,platform,sys,time
from pathlib import Path
import numpy as np
from PIL import Image
from specialist_candidates import Media,need,file_sha
from specialist_run import gate
from campaign_runner import atomic,contained
ARMS=("orb","xfeat","sscd")
KINDS={"natural_photo","catalog","document_photo","document_scan","screenshot","synthetic"}
def inspect(policy,manifest):
 p=json.loads(policy.read_text());m=json.loads(manifest.read_text())
 need(p["schema"]=="albumist-geometry-policy-v1" and p["frozen"] is True and p["manifest_sha256"]==file_sha(manifest),"unreviewed geometry policy")
 need(m["schema"]=="albumist-master10k-v1" and m["frozen"] is True and sum(x["kind"]=="natural_photo" for x in m["rows"])>=10000,"unapproved corpus")
 need(set(p["arms"])==set(ARMS) and p["top_k"]==512 and p["max_side"]==768,"geometry policy mismatch")
 for a in ("xfeat","sscd"):
  x=p["arms"][a];need(x["rights_review"]=="approved" and x["execution_review"]=="approved" and x["assets"] and all(len(h)==64 for h in x["assets"].values()),"missing model artifact approval")
 return p,[x for x in m["rows"] if x["kind"] in KINDS]
def pinned_assets(spec):
 root=Path(spec["root"]).resolve()
 for name,h in spec["assets"].items():
  p=contained(root,name);need(p.is_file() and file_sha(p)==h,"asset mismatch "+name)
 return root
def resize(im,side):
 w,h=im.size;s=min(1.,side/max(w,h))
 return im.resize((max(1,round(w*s)),max(1,round(h*s))),Image.Resampling.BILINEAR) if s<1 else im
def make_extractor(arm,policy):
 spec=policy["arms"][arm]
 if arm=="orb":
  import cv2
  need(cv2.__version__==spec["opencv"],"OpenCV version drift")
  cv2.setNumThreads(1);cv2.setRNGSeed(32);orb=cv2.ORB_create(nfeatures=policy["top_k"])
  def infer(im):
   a=np.asarray(resize(im,policy["max_side"]).convert("L"));k,d=orb.detectAndCompute(a,None)
   if d is None:return np.empty((0,2),np.float32),np.empty((0,32),np.uint8)
   idx=sorted(range(len(k)),key=lambda i:(-k[i].response,k[i].pt[0],k[i].pt[1]))[:policy["top_k"]]
   return np.array([k[i].pt for i in idx],np.float32)/np.array([a.shape[1],a.shape[0]],np.float32),d[idx]
  return infer,{"opencv":cv2.__version__},32
 os.environ.update({"HF_HUB_OFFLINE":"1","TRANSFORMERS_OFFLINE":"1","HF_HUB_DISABLE_TELEMETRY":"1","CUDA_VISIBLE_DEVICES":""})
 import torch
 torch.set_num_threads(2);torch.manual_seed(32)
 need(str(torch.__version__)==spec["torch"],"torch version drift")
 root=pinned_assets(spec)
 if arm=="xfeat":
  need(set(spec["assets"])>={"modules/xfeat.py","modules/model.py","modules/interpolator.py","weights/xfeat.pt"},"missing pinned XFeat code")
  # Dedicated subprocess, only reviewed local source; no torch.hub/network calls.
  need(not any(k=="modules" or k.startswith("modules.") for k in sys.modules),"module collision")
  sys.path.insert(0,str(root))
  from modules.xfeat import XFeat
  weights=torch.load(root/"weights/xfeat.pt",map_location="cpu",weights_only=True)
  m=XFeat(weights=weights,top_k=policy["top_k"],detection_threshold=.05).eval()
  def infer(im):
   im=resize(im,policy["max_side"])
   if min(im.size)<32:return np.empty((0,2),np.float32),np.empty((0,64),np.float16)
   a=torch.from_numpy(np.array(im,dtype=np.float32)).permute(2,0,1).unsqueeze(0)/255.
   with torch.inference_mode():z=m.detectAndCompute(a)[0]
   k=z["keypoints"].detach().cpu().numpy().astype(np.float32)/np.array(im.size,np.float32)
   d=z["descriptors"].detach().cpu().numpy().astype(np.float16)
   return k,d
  return infer,{"torch":str(torch.__version__)},64
 need("sscd_disc_mixup.torchscript.pt" in spec["assets"],"missing pinned SSCD weight")
 import torchvision
 need(str(torchvision.__version__)==spec["torchvision"],"torchvision version drift")
 from torchvision import transforms
 m=torch.jit.load(str(root/"sscd_disc_mixup.torchscript.pt"),map_location="cpu").eval()
 # Publisher skew_320 preprocessing. No cropping.
 tr=transforms.Compose([transforms.Resize([320,320]),transforms.ToTensor(),transforms.Normalize(mean=[.485,.456,.406],std=[.229,.224,.225])])
 def infer(im):
  with torch.inference_mode():v=m(tr(im).unsqueeze(0)).detach().float().cpu().numpy()
  need(v.shape==(1,512) and np.isfinite(v).all() and np.linalg.norm(v)>0,"invalid SSCD descriptor")
  return np.empty((1,0),np.float32),(v/np.linalg.norm(v)).astype(np.float32)
 return infer,{"torch":str(torch.__version__),"torchvision":str(torchvision.__version__)},512
def execute(a):
 p,rows=inspect(a.policy,a.manifest);mh=file_sha(a.manifest);gate(a.out,mh)
 infer,runtime,dim=make_extractor(a.arm,p)
 identity={"arm":a.arm,"manifest":mh,"policy":file_sha(a.policy),"code":file_sha(Path(__file__)),"media_reader":file_sha(Path(__file__).with_name("specialist_candidates.py")),"runtime":{**runtime,"python":platform.python_version(),"numpy":np.__version__,"pillow":Image.__version__},"dim":dim}
 ip=a.work/"identity.json"
 if ip.exists():need(json.loads(ip.read_text())==identity,"checkpoint identity drift")
 else:atomic(ip,identity)
 artifacts={str(ip.relative_to(a.out)):file_sha(ip)};start=time.monotonic();media=Media(a.corpus_root,{x["id"]:x for x in rows})
 try:
  for i in range(0,len(rows),32):
   batch=rows[i:i+32];ids=[{"id":x["id"],"sha256":x["sha256"]} for x in batch]
   f=a.work/f"{i:06d}.npz";receipt=f.with_suffix(".json")
   if f.exists() and receipt.exists():
    z=json.loads(receipt.read_text());need(z["identity"]==identity and z["inputs"]==ids and z["sha256"]==file_sha(f),"chunk drift")
    with np.load(f,allow_pickle=False) as n:need(len(n["offsets"])==len(ids)+1 and n["offsets"][-1]==len(n["descriptors"]),"chunk coverage")
   else:
    if time.monotonic()-start>a.phase_seconds:return 75
    points=[];desc=[];offset=[0]
    for x in batch:
     k,d=infer(media.image(x["id"]))
     need(k.shape==(len(d),0 if a.arm=="sscd" else 2) and d.ndim==2 and d.shape[1]==dim and np.isfinite(k).all() and np.isfinite(d).all(),"invalid geometry features")
     points.append(k);desc.append(d);offset.append(offset[-1]+len(d))
    tmp=f.with_suffix(".tmp")
    with tmp.open("wb") as w:np.savez_compressed(w,points=np.concatenate(points),descriptors=np.concatenate(desc),offsets=np.array(offset,dtype=np.int64))
    os.replace(tmp,f);atomic(receipt,{"identity":identity,"inputs":ids,"sha256":file_sha(f)})
   for q in (f,receipt):artifacts[str(q.relative_to(a.out))]=file_sha(q)
 finally:media.close()
 result=a.work/"complete.json";atomic(result,{"status":"GEOMETRY_FEATURES_COMPLETE_ONLY","identity":identity,"images":len(rows),"chunks":len(range(0,len(rows),32)),"scope":"All eligible images, no relation labels or quality verdict."});artifacts[str(result.relative_to(a.out))]=file_sha(result)
 with a.report.open("x") as f:json.dump({"status":"GEOMETRY_FEATURES_COMPLETE_ONLY","complete":True,"artifacts":artifacts},f)
 return 0
def main():
 p=argparse.ArgumentParser();p.add_argument("--arm",choices=ARMS,required=True);p.add_argument("--policy",type=Path,required=True);p.add_argument("--manifest",type=Path,required=True);p.add_argument("--corpus-root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--work",type=Path,required=True);p.add_argument("--report",type=Path,required=True);p.add_argument("--phase-seconds",type=int,default=540);a=p.parse_args()
 need(1<=a.phase_seconds<=650 and a.work.resolve().is_relative_to(a.out.resolve()),"invalid phase/output")
 return execute(a)
if __name__=="__main__":sys.exit(main())
