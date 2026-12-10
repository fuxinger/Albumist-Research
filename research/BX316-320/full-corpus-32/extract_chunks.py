"""Restartable pretrained feature extraction; no ranking or holdout tuning."""
import argparse,hashlib,io,json,os,resource,shutil,time,zipfile
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps
import torch
torch.set_num_threads(2)
torch.manual_seed(32)
os.environ.update({"HF_HUB_OFFLINE":"1","TRANSFORMERS_OFFLINE":"1","HF_HUB_DISABLE_TELEMETRY":"1","TOKENIZERS_PARALLELISM":"false"})
R=Path("full_corpus32"); p=argparse.ArgumentParser();p.add_argument("arm",choices=["resnet50","dinov2","siglip2"]);a=p.parse_args().arm
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
manifest=R/"manifest.json";mh=sha(manifest);rows=json.loads(manifest.read_text())["rows"]
assert len(rows)>=1800 and len({x["sha256"] for x in rows})==len(rows)
out=R/(a+"-"+mh[:16]);out.mkdir(exist_ok=True)
t0=time.monotonic();zips={}
if any("zip_path" in x for x in rows):
    for name in sorted({x["zip_path"] for x in rows if "zip_path" in x}):
        temp=Path("/tmp")/("albumist32-"+Path(name).name)
        shutil.copyfile(name,temp)
        assert sha(temp)==next(x["archive"] for x in rows if x.get("zip_path")==name)
        zips[name]=zipfile.ZipFile(temp)
def image(x):
    b=zips[x["zip_path"]].read(x["member"]) if "zip_path" in x else Path(x["path"]).read_bytes()
    assert hashlib.sha256(b).hexdigest()==x["sha256"]
    with Image.open(io.BytesIO(b)) as im:return ImageOps.exif_transpose(im).convert("RGB")
if a=="resnet50":
    from torchvision.models import resnet50,ResNet50_Weights
    w=ResNet50_Weights.IMAGENET1K_V2;weight=Path("landmark27/resnet50-11ad3fa6.pth")
    pin="11ad3fa62ca79e40addfd354a8ec4b7c75143b3038b8d2a807fbc68deab379ca";assert sha(weight)==pin
    m=resnet50(weights=None);m.load_state_dict(torch.load(weight,weights_only=True,map_location="cpu"));m.fc=torch.nn.Identity();m.eval()
    pr=w.transforms();dim=2048
    def infer(ims):return m(torch.stack([pr(im) for im in ims]))
else:
    from transformers import AutoModel,AutoImageProcessor
    weight=Path("public_runtime_preflight")/a
    pin={"dinov2":"ae1e99fcefd534ed978cdeb8326f08030c96e28b7a81ffcbc98a857c84d14be1","siglip2":"612923381c76ec5a9bed335d1c48827e3f2e506ac31b044b63b2031fadee6a0b"}[a]
    assert sha(weight/"model.safetensors")==pin
    m=AutoModel.from_pretrained(weight,local_files_only=True,trust_remote_code=False,use_safetensors=True).eval()
    pr=AutoImageProcessor.from_pretrained(weight,local_files_only=True,trust_remote_code=False,use_fast=False);dim=384 if a=="dinov2" else 768
    def infer(ims):
        z=pr(images=ims,return_tensors="pt")
        return m(**z).last_hidden_state[:,0,:] if a=="dinov2" else m.get_image_features(**z)
records=[]
def save():
    s={"arm":a,"manifest_sha256":mh,"weights_sha256":pin,"total":len(rows),"processed":sum(x["count"] for x in records),"dim":dim,"chunks":records,"torch":torch.__version__,"elapsed_this_run":time.monotonic()-t0,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"scope":"feature extraction only; no task metrics"}
    tmp=out/"checkpoint.tmp";tmp.write_text(json.dumps(s,indent=2));tmp.replace(out/"checkpoint.json")
    tmp=R/(a+"-summary.tmp");tmp.write_text(json.dumps({k:v for k,v in s.items() if k!="chunks"},indent=2));tmp.replace(R/(a+"-summary.json"))
    print(json.dumps({k:v for k,v in s.items() if k!="chunks"}),flush=True)
for start in range(0,len(rows),64):
    end=min(start+64,len(rows));ids=[x["sha256"] for x in rows[start:end]]
    p=out/f"{start:06d}.npy";q=out/f"{start:06d}.json"
    if p.exists() and q.exists():
        rec=json.loads(q.read_text());assert rec["input_sha256"]==ids and rec["feature_sha256"]==sha(p)
        arr=np.load(p,allow_pickle=False);assert arr.shape==(end-start,dim) and np.isfinite(arr).all()
    else:
        if time.monotonic()-t0>720:break
        features=[]
        with torch.inference_mode():
            for i in range(start,end,4):
                z=infer([image(x) for x in rows[i:min(i+4,end)]])
                assert isinstance(z,torch.Tensor) and z.shape==(min(i+4,end)-i,dim)
                features.append(z.detach().float().cpu().numpy())
        arr=np.concatenate(features);n=np.linalg.norm(arr,axis=1,keepdims=True)
        assert np.isfinite(arr).all() and (n>0).all();arr/=n
        tmp=p.with_suffix(".tmp")
        with tmp.open("wb") as f:np.save(f,arr,allow_pickle=False)
        tmp.replace(p)
        rec={"start":start,"count":end-start,"input_sha256":ids,"feature_sha256":sha(p)}
        tmp=q.with_suffix(".tmp");tmp.write_text(json.dumps(rec));tmp.replace(q)
    records.append(rec);save()
assert records
save()
