#!/usr/bin/env python3
"""Full-corpus local detector extraction, resumable and evidence-pinned.
No quality verdict; model weights and execution require reviewed policy and real corpus gate.
"""
import argparse,json,math,sys,os,time,platform
from pathlib import Path
import numpy as np
from PIL import Image
from specialist_candidates import Media,need,file_sha
from specialist_run import gate
from campaign_runner import atomic,contained
ARMS=("ssdlite320","fasterrcnn320")
KINDS={"natural_photo","catalog","document_photo","document_scan","screenshot","synthetic"}
def inspect(policy,manifest):
 p=json.loads(policy.read_text());m=json.loads(manifest.read_text())
 need(p["schema"]=="albumist-detector-policy-v1" and p["frozen"] is True and p["manifest_sha256"]==file_sha(manifest),"unapproved detector policy")
 need(set(p["arms"])==set(ARMS),"both candidate arms required")
 need(m["schema"]=="albumist-master10k-v1" and m["frozen"] is True and sum(x["kind"]=="natural_photo" for x in m["rows"])>=10000,"unapproved corpus")
 need(p["max_detections"]==100 and p["score_floor"]==.01,"fixed extraction policy mismatch")
 for a in ARMS:
  z=p["arms"][a];need(z["rights_review"]=="approved" and len(z["sha256"])==64 and z["path"],"weight rights/pin missing")
 return p,[x for x in m["rows"] if x["kind"] in KINDS]
def execute(a):
 p,rows=inspect(a.policy,a.manifest);mh=file_sha(a.manifest);gate(a.out,mh)
 os.environ.update({"HF_HUB_OFFLINE":"1","TRANSFORMERS_OFFLINE":"1","HF_HUB_DISABLE_TELEMETRY":"1"})
 import torch,torchvision
 from torchvision.models.detection import ssdlite320_mobilenet_v3_large,SSDLite320_MobileNet_V3_Large_Weights,fasterrcnn_mobilenet_v3_large_320_fpn,FasterRCNN_MobileNet_V3_Large_320_FPN_Weights
 torch.set_num_threads(2);torch.manual_seed(32)
 spec=p["arms"][a.arm];w=Path(spec["path"]).resolve();need(w.is_file() and file_sha(w)==spec["sha256"],"weight hash changed")
 need(str(torch.__version__)==p["torch"] and str(torchvision.__version__)==p["torchvision"],"runtime version drift")
 enum=SSDLite320_MobileNet_V3_Large_Weights.COCO_V1 if a.arm=="ssdlite320" else FasterRCNN_MobileNet_V3_Large_320_FPN_Weights.COCO_V1
 categories=enum.meta["categories"]
 need(enum.url==spec["url"],"publisher weight identity changed")
 identity={"arm":a.arm,"manifest":mh,"policy":file_sha(a.policy),"code":file_sha(Path(__file__)),"media_reader":file_sha(Path(__file__).with_name("specialist_candidates.py")),"torch":str(torch.__version__),"torchvision":str(torchvision.__version__),"pillow":Image.__version__,"numpy":np.__version__,"python":platform.python_version(),"weights":spec["sha256"],"categories":categories}
 ip=a.work/"identity.json"
 if ip.exists():need(json.loads(ip.read_text())==identity,"checkpoint identity changed")
 else:atomic(ip,identity)
 # Both models are built with no automatic weight/backbone download.
 if a.arm=="ssdlite320":
  model=ssdlite320_mobilenet_v3_large(weights=None,weights_backbone=None,num_classes=len(categories),score_thresh=p["score_floor"],detections_per_img=p["max_detections"])
 else:
  model=fasterrcnn_mobilenet_v3_large_320_fpn(weights=None,weights_backbone=None,num_classes=len(categories),box_score_thresh=p["score_floor"],box_detections_per_img=p["max_detections"])
 model.load_state_dict(torch.load(w,map_location="cpu",weights_only=True));model.eval();transform=enum.transforms()
 media=Media(a.corpus_root,{x["id"]:x for x in rows});start=time.monotonic();artifacts={str(ip.relative_to(a.out)):file_sha(ip)}
 try:
  for i in range(0,len(rows),16):
   batch=rows[i:i+16];f=a.work/f"{i:06d}.json";receipt=f.with_suffix(".sha.json")
   ids=[{"id":x["id"],"sha256":x["sha256"]} for x in batch]
   if f.exists() and receipt.exists():
    z=json.loads(receipt.read_text());need(z["sha256"]==file_sha(f) and z["inputs"]==ids,"detector chunk drift")
    obj=json.loads(f.read_text());need(obj["identity"]==identity and obj["inputs"]==ids and len(obj["predictions"])==len(ids),"checkpoint coverage mismatch")
   else:
    if time.monotonic()-start>a.phase_seconds:return 75
    pred=[]
    with torch.inference_mode():
     for x in batch:
      im=media.image(x["id"]);width,height=im.size
      z=model([transform(im)])[0];boxes=z["boxes"].cpu().tolist();scores=z["scores"].cpu().tolist();labels=z["labels"].cpu().tolist()
      need(len(boxes)==len(scores)==len(labels),"invalid output")
      det=[]
      for b,s,l in zip(boxes,scores,labels):
       need(0<=l<len(categories) and math.isfinite(s) and 0<=s<=1 and all(map(math.isfinite,b)),"invalid detection")
       q=[max(0.,min(1.,b[0]/width)),max(0.,min(1.,b[1]/height)),max(0.,min(1.,b[2]/width)),max(0.,min(1.,b[3]/height))]
       if q[2]>q[0] and q[3]>q[1] and s>=p["score_floor"] and categories[l] not in ("N/A","__background__"):det.append({"category":categories[l],"xyxy":q,"score":s})
      det.sort(key=lambda x:(-x["score"],x["category"],x["xyxy"]))
      pred.append({"id":x["id"],"sha256":x["sha256"],"width":width,"height":height,"detections":det[:p["max_detections"]]})
    atomic(f,{"identity":identity,"inputs":ids,"predictions":pred});atomic(receipt,{"sha256":file_sha(f),"inputs":ids})
   for q in (f,receipt):artifacts[str(q.relative_to(a.out))]=file_sha(q)
 finally:media.close()
 result=a.work/"complete.json";atomic(result,{"status":"DETECTOR_FEATURES_COMPLETE_ONLY","identity":identity,"images":len(rows),"chunks":len(range(0,len(rows),16)),"scope":"All eligible image rows, not localization quality or model selection."});artifacts[str(result.relative_to(a.out))]=file_sha(result)
 with a.report.open("x") as f:json.dump({"status":"DETECTOR_FEATURES_COMPLETE_ONLY","complete":True,"artifacts":artifacts},f)
 return 0
def main():
 p=argparse.ArgumentParser();p.add_argument("--arm",choices=ARMS,required=True);p.add_argument("--policy",type=Path,required=True);p.add_argument("--manifest",type=Path,required=True);p.add_argument("--corpus-root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--work",type=Path,required=True);p.add_argument("--report",type=Path,required=True);p.add_argument("--phase-seconds",type=int,default=540);a=p.parse_args()
 need(1<=a.phase_seconds<=650 and a.work.resolve().is_relative_to(a.out.resolve()),"invalid phase/output")
 return execute(a)
if __name__=="__main__":sys.exit(main())
