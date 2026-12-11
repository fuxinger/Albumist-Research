"""Restartable pretrained feature extraction; no ranking or holdout tuning."""
import argparse,hashlib,io,json,os,resource,shutil,time,zipfile,fcntl,importlib.metadata,sys
from pathlib import Path
from sample_plan import validate_gate
from frozen_media_reader import FrozenMediaReader
import numpy as np
from PIL import Image,ImageOps
import torch
torch.set_num_threads(2)
torch.manual_seed(32)
os.environ.update({"HF_HUB_OFFLINE":"1","TRANSFORMERS_OFFLINE":"1","HF_HUB_DISABLE_TELEMETRY":"1","TOKENIZERS_PARALLELISM":"false"})
if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):raise RuntimeError("assertions required")
p=argparse.ArgumentParser();p.add_argument("arm",choices=["resnet50","dinov2","siglip2","tinyclip"]);p.add_argument("--manifest",type=Path,required=True);p.add_argument("--gate",type=Path,required=True);p.add_argument("--root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--phase-seconds",type=int,default=650);p.add_argument("--model-policy",type=Path);args=p.parse_args();a=args.arm;R=args.out.resolve();R.mkdir(parents=True,exist_ok=True)
assert 1<=args.phase_seconds<=720
root=args.root.resolve()
def media_path(s):
    p=(root/s).resolve();assert p.is_relative_to(root);return p
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
manifest=args.manifest.resolve();mh=sha(manifest);full=json.loads(manifest.read_text());gate=json.loads(args.gate.read_text());assert full["schema"]=="albumist-master10k-v1" and full["frozen"] is True
plan=validate_gate(full,gate,mh)
assert full["cross_corpus_near_duplicate_review"]=="approved" and full["independent_group_split_review"]=="approved"
rows=[x for x in full["rows"] if x["kind"] in ("natural_photo","catalog","document_photo","document_scan","screenshot","synthetic")]
assert sum(x["kind"]=="natural_photo" for x in rows)==plan["natural_rows"] and len({x["sha256"] for x in rows})==len(rows)
assert all(x["rights_status"]=="approved" and x["privacy_status"]=="approved" for x in rows)
# Image-only features. PDF/video and deliberate duplicate variants have separate suites.
codehash=sha(Path(__file__));runtime={"python":sys.version,"torch":torch.__version__,"numpy":np.__version__,"Pillow":importlib.metadata.version("Pillow")}
if a=="resnet50":runtime["torchvision"]=importlib.metadata.version("torchvision")
else:runtime["transformers"]=importlib.metadata.version("transformers")
tiny=None
if a=="tinyclip":
    assert args.model_policy is not None
    tiny=json.loads(args.model_policy.read_text())
    assert tiny["schema"]=="albumist-tinyclip-policy-v1" and tiny["frozen"] is True and tiny["manifest_sha256"]==mh
    assert tiny["model_rights_review"]=="approved" and tiny["execution_review"]=="approved"
    assert tiny["revision"]=="a2a8c6eaa2549ad66eb7c31b85022bf58273a26c"
    assert tiny["torch"]==runtime["torch"] and tiny["transformers"]==runtime["transformers"]
    base=media_path(tiny["model_dir"])
else:
    assert args.model_policy is None
    base=media_path("landmark27/resnet50-11ad3fa6.pth") if a=="resnet50" else media_path("public_runtime_preflight/"+a)
asset_pins={base.name:sha(base)} if base.is_file() else {str(x.relative_to(base)):sha(x) for x in sorted(base.rglob("*")) if x.is_file()}
if tiny:
    # Only the fixed model files are relevant; unrelated acquisition inventories are not model inputs.
    expected={"model.safetensors":"9339ee3d736344d0ddcaa6c03edc9f89688f08caaea5401220885233da726fcc","config.json":"c586d856dbd5589b67525db9e791ee0917402405672c7773aead373efb7d7bca","preprocessor_config.json":"910e70b3956ac9879ebc90b22fb3bc8a75b6a0677814500101a4c072bd7857bd","tokenizer.json":"b556ac8c99757ffb677208af34bc8c6721572114111a6e0aaf5fa69ff0b8d842"}
    assert tiny["asset_sha256"]==expected
    assert all(asset_pins.get(k)==v for k,v in expected.items())
    asset_pins=expected
identity={"arm":a,"manifest":mh,"code":codehash,"reader":sha(Path(__file__).with_name("frozen_media_reader.py")),"runtime":runtime,"assets":asset_pins,"normalization":"EXIF RGB, L2, float32","batch":4,"chunk":64,"threads":2}
if tiny:identity["model_policy_sha256"]=sha(args.model_policy)
key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
out=R/(a+"-"+key);out.mkdir(exist_ok=True)
lock=(out/"writer.lock").open("a");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
identity_file=out/"identity.json"
if identity_file.exists():assert json.loads(identity_file.read_text())==identity
else:identity_file.write_text(json.dumps(identity,sort_keys=True,indent=2))
t0=time.monotonic()
reader=FrozenMediaReader(root)
def image(x):
    with Image.open(io.BytesIO(reader.bytes(x))) as im:return ImageOps.exif_transpose(im).convert("RGB")
# Pin the exact expected weights and dimensions even if no forward is needed.
dim={"resnet50":2048,"tinyclip":512,"dinov2":384,"siglip2":768}[a]
pin={"resnet50":"11ad3fa62ca79e40addfd354a8ec4b7c75143b3038b8d2a807fbc68deab379ca",
     "tinyclip":"9339ee3d736344d0ddcaa6c03edc9f89688f08caaea5401220885233da726fcc",
     "dinov2":"ae1e99fcefd534ed978cdeb8326f08030c96e28b7a81ffcbc98a857c84d14be1",
     "siglip2":"612923381c76ec5a9bed335d1c48827e3f2e506ac31b044b63b2031fadee6a0b"}[a]
assert asset_pins[base.name if a=="resnet50" else "model.safetensors"]==pin
def load_model():
    # Weight loading is only necessary for a genuinely missing chunk. Exact
    # asset identity was already checked; the complete-cache path never forwards.
    if a=="resnet50":
        from torchvision.models import resnet50,ResNet50_Weights
        w=ResNet50_Weights.IMAGENET1K_V2;weight=base
        m=resnet50(weights=None);m.load_state_dict(torch.load(weight,weights_only=True,map_location="cpu"));m.fc=torch.nn.Identity();m.eval()
        pr=w.transforms()
        def infer(ims):return m(torch.stack([pr(im) for im in ims]))
    elif a=="tinyclip":
        from transformers import CLIPModel,AutoImageProcessor
        m=CLIPModel.from_pretrained(base,local_files_only=True,use_safetensors=True).eval()
        pr=AutoImageProcessor.from_pretrained(base,local_files_only=True,trust_remote_code=False,use_fast=False)
        assert m.config.projection_dim==dim
        def infer(ims):
            z=pr(images=ims,return_tensors="pt")
            return m.visual_projection(m.vision_model(pixel_values=z["pixel_values"]).pooler_output)
    else:
        from transformers import AutoModel,AutoImageProcessor
        m=AutoModel.from_pretrained(base,local_files_only=True,trust_remote_code=False,use_safetensors=True).eval()
        pr=AutoImageProcessor.from_pretrained(base,local_files_only=True,trust_remote_code=False,use_fast=False)
        def infer(ims):
            z=pr(images=ims,return_tensors="pt")
            return m(**z).last_hidden_state[:,0,:] if a=="dinov2" else m.get_image_features(**z)
    return infer
infer=None
model_initializations=0
new_chunks=0
reused_chunks=0
records=[]
processed=0
def save():
    s={"arm":a,"manifest_sha256":mh,"weights_sha256":pin,"total":len(rows),"processed":processed,"dim":dim,"chunks":records,"torch":torch.__version__,"elapsed_this_run":time.monotonic()-t0,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"scope":"feature extraction only; no task metrics","execution_identity":key,"complete":processed==len(rows),"model_initializations":model_initializations,"new_chunks":new_chunks,"reused_chunks":reused_chunks}
    tmp=out/"checkpoint.tmp";tmp.write_text(json.dumps(s,indent=2));tmp.replace(out/"checkpoint.json")
    tmp=out/"summary.tmp";tmp.write_text(json.dumps({k:v for k,v in s.items() if k!="chunks"},indent=2));tmp.replace(out/"summary.json")
    print(json.dumps({k:v for k,v in s.items() if k!="chunks"}),flush=True)
for start in range(0,len(rows),64):
    end=min(start+64,len(rows));ids=[x["sha256"] for x in rows[start:end]]
    p=out/f"{start:06d}.npy";q=out/f"{start:06d}.json"
    fresh=False
    if p.exists() and q.exists():
        rec=json.loads(q.read_text());assert rec["input_sha256"]==ids and rec["feature_sha256"]==sha(p)
        arr=np.load(p,allow_pickle=False);assert arr.shape==(end-start,dim) and arr.dtype==np.float32 and np.isfinite(arr).all()
        reused_chunks+=1
    else:
        if time.monotonic()-t0>args.phase_seconds:break
        if infer is None:
            infer=load_model();model_initializations+=1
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
        new_chunks+=1;fresh=True
    records.append(rec);processed+=rec["count"]
    # Each chunk receipt remains independently atomic. Full aggregate snapshot
    # only at bounded intervals or phase end; resume scans exact chunk receipts.
    if fresh and new_chunks%16==0:save()
save()
reader.close()
# Exit 75: resumable incomplete phase, not successful complete coverage.
sys.exit(0 if processed==len(rows) else 75)
