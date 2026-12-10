import argparse, hashlib, json, os, resource, time, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps
ROOT=Path("landmark27")
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def get_rows():
    rows=json.loads((ROOT/"manifest.json").read_text())["rows"]
    assert len({x["id"] for x in rows})==len(rows)
    for x in rows:assert sha(Path(x["path"]))==x["sha256"]
    return rows
def images(rows):
    for x in rows:
        with Image.open(x["path"]) as im:
            yield ImageOps.exif_transpose(im).convert("RGB")
def normalize(x):
    x=np.array(x,np.float32);assert x.ndim==2 and np.isfinite(x).all()
    n=np.linalg.norm(x,axis=1,keepdims=True);assert (n>0).all()
    return x/n
def model_features(model,rows):
    import torch
    torch.set_num_threads(2)
    torch.manual_seed(27)
    os.environ.update({"HF_HUB_OFFLINE":"1","TRANSFORMERS_OFFLINE":"1","HF_HUB_DISABLE_TELEMETRY":"1"})
    t=time.monotonic()
    if model in ["dinov2","siglip2"]:
        from transformers import AutoModel,AutoImageProcessor
        p=Path("public_runtime_preflight")/model
        pins={"dinov2":"ae1e99fcefd534ed978cdeb8326f08030c96e28b7a81ffcbc98a857c84d14be1","siglip2":"612923381c76ec5a9bed335d1c48827e3f2e506ac31b044b63b2031fadee6a0b"}
        pin=sha(p/"model.safetensors");assert pin==pins[model]
        m=AutoModel.from_pretrained(p,local_files_only=True,trust_remote_code=False,use_safetensors=True).eval()
        pr=AutoImageProcessor.from_pretrained(p,local_files_only=True,trust_remote_code=False,use_fast=False)
        def infer(ims):
            z=pr(images=ims,return_tensors="pt")
            if model=="dinov2":return m(**z).last_hidden_state[:,0,:]
            return m.get_image_features(**z)
    elif model=="resnet50":
        from torchvision.models import resnet50,ResNet50_Weights
        w=ResNet50_Weights.IMAGENET1K_V2
        p=ROOT/"resnet50-11ad3fa6.pth"
        assert w.url=="https://download.pytorch.org/models/resnet50-11ad3fa6.pth"
        if not p.exists():
            tmp=p.with_suffix(".partial")
            with urllib.request.urlopen(w.url,timeout=40) as f,tmp.open("wb") as out:
                n=0
                while b:=f.read(1024*1024):
                    n+=len(b);assert n<150*1024*1024
                    out.write(b)
            tmp.replace(p)
        pin=sha(p);assert pin.startswith("11ad3fa6")
        m=resnet50(weights=None);m.load_state_dict(torch.load(p,weights_only=True,map_location="cpu"));m.fc=torch.nn.Identity();m.eval()
        pr=w.transforms()
        def infer(ims):return m(torch.stack([pr(im) for im in ims]))
    else:raise ValueError(model)
    load=time.monotonic()-t; out=[];t=time.monotonic()
    with torch.inference_mode():
        for i in range(0,len(rows),4):
            z=infer(list(images(rows[i:i+4])))
            assert isinstance(z,torch.Tensor) and z.ndim==2 and z.shape[0]==len(rows[i:i+4])
            out.extend(z.detach().float().cpu().numpy())
    a=normalize(out)
    np.save(ROOT/(model+".npy"),a,allow_pickle=False)
    return {"arm":model,"shape":list(a.shape),"weights_sha256":pin,"feature_sha256":sha(ROOT/(model+".npy")),"torch":torch.__version__,"load_seconds":load,"forward_and_preprocess_seconds":time.monotonic()-t,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
def classical(rows):
    import cv2
    cv2.setNumThreads(2);cv2.setRNGSeed(27)
    t=time.monotonic();h=[];desc=[];pts=[];orb=cv2.ORB_create(nfeatures=320)
    for im in images(rows):
        im.thumbnail((640,640));a=np.array(im)
        hist=np.histogramdd(a.reshape(-1,3),bins=(8,8,8),range=((0,256),(0,256),(0,256)))[0]
        h.append(np.sqrt(hist.flatten()))
        k,d=orb.detectAndCompute(cv2.cvtColor(a,cv2.COLOR_RGB2GRAY),None)
        desc.append(d);pts.append(np.float32([x.pt for x in k]))
    a=normalize(h);np.save(ROOT/"rgb.npy",a,allow_pickle=False)
    n=len(rows); geo=np.zeros((n,n),np.float32);matcher=cv2.BFMatcher(cv2.NORM_HAMMING)
    def good(a,b):
        if a is None or b is None or len(a)<2 or len(b)<2:return {}
        return {x.queryIdx:x.trainIdx for pair in matcher.knnMatch(a,b,k=2) if len(pair)==2 for x,y in [pair] if x.distance<.8*y.distance}
    attempts=0
    for i in range(n):
        for j in range(i):
            if rows[i]["split"]!=rows[j]["split"]:continue
            u,v=good(desc[i],desc[j]),good(desc[j],desc[i])
            p=[(x,y) for x,y in u.items() if v.get(y)==x];attempts+=1
            if len(p)>=4:
                _,mask=cv2.findHomography(np.float32([pts[i][x] for x,y in p]),np.float32([pts[j][y] for x,y in p]),cv2.RANSAC,4.0,maxIters=1000,confidence=.99)
                if mask is not None:geo[i,j]=geo[j,i]=float(mask.sum())/max(1,min(len(desc[i]),len(desc[j])))
    np.save(ROOT/"orb_geometry.npy",geo,allow_pickle=False)
    return {"arm":"classical","shape":list(a.shape),"geometry_pairs":attempts,"keypoints":sum(len(x) for x in pts),"cv2":cv2.__version__,"seconds":time.monotonic()-t,"rgb_sha256":sha(ROOT/"rgb.npy"),"geometry_sha256":sha(ROOT/"orb_geometry.npy")}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("arm",choices=["dinov2","siglip2","resnet50","classical"]);a=p.parse_args()
    rows=get_rows();r=classical(rows) if a.arm=="classical" else model_features(a.arm,rows)
    (ROOT/(a.arm+"_evidence.json")).write_text(json.dumps(r,indent=2));print(json.dumps(r))
