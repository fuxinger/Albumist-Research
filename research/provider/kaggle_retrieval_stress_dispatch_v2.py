"""R-FORSCHUNG/r1: one private free T4 retrieval pilot; generated inputs; pinned public weights only. Internet required for exact model downloads, no private data. 1200s provider cap."""
import os,sys,json,subprocess,tempfile,pathlib,re,hashlib
from datetime import datetime,timezone
SLUG="albumist-retrieval-stress-20261216-r2"
SMOKE=r'''"""Generated identity retrieval pilot: DINOv2 and SigLIP2 vs classical features; no real media."""
import argparse
import hashlib
import json
import math
import os
import platform
import resource
import time
from pathlib import Path

MODELS = {
    "dinov2": {
        "id": "facebook/dinov2-small",
        "revision": "ed25f3a31f01632728cabb09d1542f84ab7b0056",
        "files": ["README.md", "config.json", "preprocessor_config.json", "model.safetensors"],
        "expected_weight_sha256": "ae1e99fcefd534ed978cdeb8326f08030c96e28b7a81ffcbc98a857c84d14be1",
    },
    "siglip2": {
        "id": "google/siglip2-base-patch16-224",
        "revision": "0ad8c6e0ff16615356a08a1ad8c8bbc8930c434e",
        "files": ["README.md", "config.json", "preprocessor_config.json", "special_tokens_map.json", "tokenizer.json", "tokenizer.model", "tokenizer_config.json", "model.safetensors"],
        "expected_weight_sha256": "612923381c76ec5a9bed335d1c48827e3f2e506ac31b044b63b2031fadee6a0b",
    },
}


def sha256_file(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def download(spec, directory):
    from huggingface_hub import HfApi, hf_hub_download
    start = time.perf_counter()
    info = HfApi().model_info(spec["id"], revision=spec["revision"], files_metadata=True, token=False)
    if info.sha != spec["revision"]:
        raise RuntimeError("model revision mismatch")
    card = info.card_data
    if card is None or card.get("license") != "apache-2.0":
        raise RuntimeError("expected Apache-2.0 model card metadata missing")
    siblings = {s.rfilename: s for s in info.siblings}
    directory.mkdir(parents=True, exist_ok=True)
    if any(directory.iterdir()):
        raise RuntimeError("model directory must be empty")
    manifest = {}
    for name in spec["files"]:
        entry = siblings[name]
        path = Path(hf_hub_download(spec["id"], filename=name, revision=spec["revision"], local_dir=directory, token=False))
        actual = sha256_file(path)
        size = path.stat().st_size
        if entry.size is not None and size != entry.size:
            raise RuntimeError("file size mismatch: " + name)
        expected = entry.lfs.sha256 if entry.lfs is not None else None
        if expected and actual != expected:
            raise RuntimeError("LFS digest mismatch: " + name)
        if name == "model.safetensors":
            if not expected:
                raise RuntimeError("pinned upstream LFS weight digest missing")
            pinned = spec["expected_weight_sha256"]
            if pinned and pinned != actual:
                raise RuntimeError("independently recorded weight digest mismatch")
        manifest[name] = {"sha256": actual, "bytes": size, "upstream_lfs_sha256": expected}
    return manifest, time.perf_counter() - start


import gc, random, signal, statistics, sys, tempfile
from PIL import Image, ImageDraw, ImageOps, ImageEnhance
import numpy as np
from datetime import datetime, timezone

# Deterministic generated near-duplicate retrieval stress panel. No real media.
import hashlib, io, random
import numpy as np
from PIL import Image, ImageDraw, ImageOps, ImageEnhance, ImageFilter
N=32
SLICES=('rotate_exposure','crop_gray','jpeg_blur','occlusion_shift')
Q=N*len(SLICES)
NONCE='r2stress1612'

def fixtures():
    gallery=[];queries=[];labels=[]
    hues=['#b92230','#2689c8','#319a45','#e1a823']
    for i in range(N):
        s=i//8;c=(i//2)%4;rng=random.Random(2026121607+i)
        bg=Image.new('RGB',(224,224),(226,225,222));d=ImageDraw.Draw(bg)
        for _ in range(45):
            x,y=rng.randrange(224),rng.randrange(224)
            col=tuple(rng.randrange(140,245) for _ in range(3))
            d.rectangle((x,y,x+rng.randrange(4,17),y+rng.randrange(4,13)),fill=col)
        if s==0:d.rectangle((56,56,168,168),fill=hues[c])
        elif s==1:d.ellipse((48,48,176,176),fill=hues[c])
        elif s==2:d.polygon([(112,42),(40,175),(184,175)],fill=hues[c])
        else:d.polygon([(112,42),(182,112),(112,182),(42,112)],fill=hues[c])
        # Same shape/hue has two independent texture identities. No explicit ID glyph.
        for _ in range(8):
            x,y=rng.randrange(72,152),rng.randrange(86,138)
            d.ellipse((x,y,x+7,y+7),fill=tuple(rng.randrange(20,220) for _ in range(3)))
        gallery.append(bg)
        rot=ImageEnhance.Brightness(bg.rotate(17 if i%2 else -17,resample=Image.Resampling.BICUBIC,fillcolor=(226,225,222))).enhance(.66 if i%2 else 1.24)
        crop=ImageOps.grayscale(bg.crop((24,16,203,205)).resize((224,224),Image.Resampling.BICUBIC)).convert('RGB')
        with io.BytesIO() as buf:
            bg.filter(ImageFilter.GaussianBlur(1.7)).save(buf,format='JPEG',quality=20)
            buf.seek(0);jpeg=Image.open(buf).convert('RGB').copy()
        shift=Image.new('RGB',bg.size,(226,225,222));shift.paste(bg,(13,-9));ImageDraw.Draw(shift).rectangle((90,90,144,142),fill=(188,188,188))
        queries.extend((rot,crop,jpeg,shift));labels.extend([i]*len(SLICES))
    images=gallery+queries
    assert len(images)==N+Q and len({hashlib.sha256(im.tobytes()).hexdigest() for im in images})==N+Q
    return images,labels

def rank_metrics(scores,labels):
    assert scores.shape==(Q,N) and np.isfinite(scores).all()
    ranks=np.argsort(-scores,axis=1,kind='stable');expected=np.asarray(labels)
    pos=np.argmax(ranks==expected[:,None],axis=1)+1
    return dict(identity_top1=int(np.sum(pos==1)),identity_top5=int(np.sum(pos<=5)),
        shape_top1=int(np.sum(ranks[:,0]//8==expected//8)),mrr=float(np.mean(1/pos)),
        ranks=ranks.tolist(),slice_top1=[int(np.sum(pos[k::len(SLICES)]==1)) for k in range(len(SLICES))])

def fuse(mats):
    s=np.zeros((Q,N))
    for a in mats:s+=1/(np.argsort(np.argsort(-a,axis=1,kind='stable'),axis=1)+1)
    return s/len(mats)

def classical(images):
    dh=[];ph=[];hist=[];hog=[];pix=[]
    k=np.arange(32);D=np.cos(np.pi*(k[None,:]+.5)*k[:,None]/32);D[0]/=np.sqrt(2)
    for im in images:
        a=np.asarray(im.convert('L').resize((9,8),Image.Resampling.LANCZOS));dh.append((a[:,1:]>a[:,:-1]).ravel())
        a=np.asarray(im.convert('L').resize((32,32),Image.Resampling.LANCZOS),dtype=float)
        p=(D@a@D.T)[:8,:8].ravel()[1:];ph.append(p>np.median(p))
        a=a.ravel()-a.mean();pix.append(a/max(np.linalg.norm(a),1e-12))
        v=np.asarray(im.resize((56,56)),dtype=np.int32)//32
        h=np.bincount((v[:,:,0]*64+v[:,:,1]*8+v[:,:,2]).ravel(),minlength=512).astype(float);hist.append(np.sqrt(h/max(h.sum(),1)))
        a=np.asarray(im.convert('L').resize((64,64),Image.Resampling.LANCZOS),dtype=float)
        gy,gx=np.gradient(a);mag=np.hypot(gx,gy);bins=np.floor((np.arctan2(gy,gx)%np.pi)*(8/np.pi)).astype(int)%8
        cells=np.array([[np.bincount(bins[y:y+8,x:x+8].ravel(),weights=mag[y:y+8,x:x+8].ravel(),minlength=8) for x in range(0,64,8)] for y in range(0,64,8)])
        blocks=[]
        for y in range(7):
            for x in range(7):
                b=cells[y:y+2,x:x+2].ravel();b=b/max(np.linalg.norm(b),1e-12);b=np.minimum(b,.2);blocks.extend(b/max(np.linalg.norm(b),1e-12))
        b=np.asarray(blocks);hog.append(b/max(np.linalg.norm(b),1e-12))
    def ham(v):
        v=np.asarray(v);return 1-np.mean(v[N:,None,:]!=v[None,:N,:],axis=-1)
    def dot(v):
        v=np.asarray(v);return v[N:]@v[:N].T
    s=dict(dhash=ham(dh),phash=ham(ph),histogram=dot(hist),hog=dot(hog),pixel_corr=dot(pix))
    s['classical_fusion']=fuse(list(s.values()))
    return s

def fixture_test():
    images,labels=fixtures();s=classical(images);perfect=np.eye(N)[labels]
    assert rank_metrics(perfect,labels)['identity_top1']==Q
    assert rank_metrics(perfect,labels)['slice_top1']==[N]*len(SLICES)
    assert np.array_equal(fuse([perfect]),fuse([perfect,perfect]))
    assert all(a.shape==(Q,N) and np.isfinite(a).all() for a in s.values())
    images2,labels2=fixtures();assert labels==labels2 and all(a.tobytes()==b.tobytes() for a,b in zip(images,images2))
    return images,labels,s

def main():
    def timeout(*_):raise TimeoutError("pilot compute cap")
    signal.signal(signal.SIGALRM,timeout);signal.alarm(1050)
    # No account credentials or private inputs used in the GPU kernel.
    os.environ["HF_HUB_DISABLE_TELEMETRY"]="1"
    os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"]="1"
    os.environ["HF_HUB_DISABLE_XET"]="1"
    os.environ["HF_HUB_DOWNLOAD_TIMEOUT"]="90"
    os.environ["HF_HUB_ETAG_TIMEOUT"]="30"
    import torch, transformers, PIL
    from transformers import AutoModel, AutoImageProcessor
    assert torch.cuda.is_available()
    assert "T4" in torch.cuda.get_device_name(0)
    torch.manual_seed(2026121607);torch.set_num_threads(2)
    torch.backends.cuda.matmul.allow_tf32=False
    images,labels,scores=fixture_test()
    details={}; arms={}
    for name in ("dinov2","siglip2"):
        # Only image features: tokenizer/text tower inputs not needed. Original
        # model weight digest and upstream file metadata stay mandatory.
        spec=dict(MODELS[name]);spec["files"]=["README.md","config.json","preprocessor_config.json","model.safetensors"]
        stage="download"
        try:
            with tempfile.TemporaryDirectory(prefix="albumist-weights-") as root:
                manifest,download_s=download(spec,Path(root)/name)
                stage="load"
                st=time.perf_counter()
                processor=AutoImageProcessor.from_pretrained(Path(root)/name,local_files_only=True,trust_remote_code=False,use_fast=False)
                model=AutoModel.from_pretrained(Path(root)/name,local_files_only=True,trust_remote_code=False,use_safetensors=True).eval().to("cuda:0")
                torch.cuda.synchronize(); load_s=time.perf_counter()-st
                stage="inference"; chunks=[]; timings=[]
                torch.cuda.reset_peak_memory_stats()
                with torch.inference_mode():
                    for offset in range(0,len(images),8):
                        inputs=processor(images=images[offset:offset+8],return_tensors="pt")
                        inputs={k:v.to("cuda:0") for k,v in inputs.items()}
                        torch.cuda.synchronize();st=time.perf_counter()
                        if name=="dinov2": f=model(**inputs).last_hidden_state[:,0,:]
                        else:
                            f=model.get_image_features(**inputs)
                            if not isinstance(f,torch.Tensor):f=f.pooler_output
                        torch.cuda.synchronize();timings.append(time.perf_counter()-st)
                        assert f.ndim==2 and f.shape[0]==len(images[offset:offset+8]) and torch.isfinite(f).all() and (f.norm(dim=1)>0).all()
                        chunks.append(torch.nn.functional.normalize(f.float(),dim=-1).cpu().numpy())
                features=np.concatenate(chunks)
                assert features.shape[0]==N+Q
                scores[name]=features[N:]@features[:N].T
                details[name]=dict(status="complete",manifest=manifest,revision=spec["revision"],download_seconds=download_s,load_seconds=load_s,forward_seconds=timings,feature_dim=int(features.shape[1]),peak_cuda_bytes=int(torch.cuda.max_memory_allocated()))
        except TimeoutError:
            raise
        except Exception as exc:
            # No exception strings: only stage/category, no tokens or paths.
            details[name]=dict(status="blocked",stage=stage,error_type=type(exc).__name__)
        finally:
            if "model" in locals():del model
            if "processor" in locals():del processor
            if "inputs" in locals():del inputs
            if "f" in locals():del f
            gc.collect();torch.cuda.empty_cache()
    if "dinov2" in scores and "siglip2" in scores:
        scores["neural_fusion"]=fuse([scores["dinov2"],scores["siglip2"]])
        scores["hybrid"]=fuse([scores["dinov2"],scores["siglip2"],scores["classical_fusion"]])
    for name,a in scores.items():arms[name]=rank_metrics(a,labels)
    result=dict(schema="albumist-generated-retrieval-stress-v2",nonce=NONCE,status="COMPLETE" if all(x["status"]=="complete" for x in details.values()) else "PARTIAL",images=N+Q,queries=Q,gallery=N,slices=list(SLICES),labels=labels,fixture_sha256=[hashlib.sha256(im.tobytes()).hexdigest() for im in images],gpu="T4",gpu_count=torch.cuda.device_count(),versions=dict(torch=torch.__version__,transformers=transformers.__version__,pillow=PIL.__version__,python=sys.version.split()[0]),models=details,arms=arms,real_photos=False,private_data=False,scope="32 generated identity groups, four transformations; exploratory retrieval only; no model selection")
    path=Path("/kaggle/working/albumist-retrieval-stress.json")
    path.write_text(json.dumps(result,sort_keys=True,allow_nan=False))
    print(json.dumps({k:v for k,v in result.items() if k not in ("fixture_sha256","arms","models")},sort_keys=True))
    signal.alarm(0)
if __name__=="__main__":main()
'''
CHILD=r'''import json,re,sys,pathlib,hashlib
from kaggle import api
from datetime import datetime,timezone
root=pathlib.Path(sys.argv[1])
slug="albumist-retrieval-stress-20261216-r2"
def emit(**d):print("ALBUMIST_RECEIPT "+json.dumps(d,sort_keys=True))
q=api.quota_view()
gpu=q.gpu_quota
if gpu is None or gpu.total_time_allowed.total_seconds()-gpu.time_used.total_seconds()<3600:
    emit(status="QUOTA_GATE_BLOCKED",submission_attempted=False);sys.exit(0)
owner=api.get_config_value("username")
if not isinstance(owner,str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}",owner):
    emit(status="OWNER_ID_UNAVAILABLE",submission_attempted=False);sys.exit(0)
ref=owner+"/"+slug
# Verify no existing matching notebook. Refuse on any uncertain list result.
listed=api.kernels_list_with_response(mine=True,page_size=100)
if listed is None or listed.next_page_token or any(str(getattr(k,"ref","")).lower()==ref.lower() for k in (listed.kernels or [])):
    emit(status="SLUG_OR_INVENTORY_BLOCKED",submission_attempted=False);sys.exit(0)
# Single project pilot: every existing Albumist kernel must be terminal.
for kernel in (listed.kernels or []):
    old_ref=str(getattr(kernel,"ref",""))
    if old_ref.lower().startswith(owner.lower()+"/albumist-"):
        state=str(api.kernels_status(old_ref).status).lower().split(".")[-1]
        if state not in ("complete","completed","success","error","failed","cancelled","canceled"):
            emit(status="ACTIVE_OR_UNKNOWN_ALBUMIST_KERNEL",submission_attempted=False);sys.exit(0)
meta={"id":ref,"title":"Albumist Retrieval Stress 20261216 R2","code_file":"smoke.py","language":"python","kernel_type":"script","is_private":True,"enable_gpu":True,"enable_tpu":False,"enable_internet":True,"dataset_sources":[],"competition_sources":[],"kernel_sources":[],"model_sources":[],"machine_shape":"NvidiaTeslaT4"}
(root/"kernel-metadata.json").write_text(json.dumps(meta))
# This is the only submission in the program. No retry on exception or timeout.
try:
    res=api.kernels_push(str(root),timeout="1200",acc="NvidiaTeslaT4",no_run=False)
except BaseException:
    emit(status="SUBMISSION_AMBIGUOUS",submission_attempted=True,kernel_ref=ref);sys.exit(0)
if res is None:
    emit(status="SUBMISSION_AMBIGUOUS",submission_attempted=True,kernel_ref=ref);sys.exit(0)
if res.error:
    emit(status="PROVIDER_REJECTED",submission_attempted=True,kernel_ref=ref);sys.exit(0)
version=getattr(res,"versionNumber",None)
if type(version) is not int or version!=1:
    emit(status="SUBMISSION_AMBIGUOUS",submission_attempted=True,kernel_ref=ref);sys.exit(0)
emit(status="SUBMISSION_ACCEPTED",submission_attempted=True,kernel_ref=ref,version=version,timeout_seconds=1200,private_requested=True,internet_required_for_public_weights=True,accelerator_requested="NvidiaTeslaT4",gpu_remaining_hours_before=round((gpu.total_time_allowed-gpu.time_used).total_seconds()/3600,2))
'''
def main():
    report={"schema":"albumist-kaggle-retrieval-stress-dispatch-v2","utc":datetime.now(timezone.utc).isoformat(),"research_data_transferred":False,"gpu_execution_verified":False,"submission_attempted":False,"source_sha256":hashlib.sha256(SMOKE.encode()).hexdigest()}
    token=os.environ.get("KAGGLE_API_TOKEN","").strip()
    if not token:return dict(report,status="TOKEN_NOT_INJECTED")
    try:
        compile(SMOKE,"smoke.py","exec");compile(CHILD,"dispatch.py","exec")
        with tempfile.TemporaryDirectory(prefix="albumist-kaggle-smoke-") as tmp:
            root=pathlib.Path(tmp);cfg=root/"config";cfg.mkdir(mode=0o700);job=root/"job";job.mkdir(mode=0o700)
            safe={k:os.environ[k] for k in ("PATH","LANG","LC_ALL","SSL_CERT_FILE","SSL_CERT_DIR","REQUESTS_CA_BUNDLE") if k in os.environ}
            safe.update(HOME=tmp,KAGGLE_CONFIG_DIR=str(cfg),PIP_CONFIG_FILE=os.devnull,PIP_DISABLE_PIP_VERSION_CHECK="1",PIP_NO_INPUT="1")
            def call(args,timeout,env):return subprocess.run(args,cwd=tmp,env=env,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=timeout)
            if call([sys.executable,"-m","venv",str(root/"venv")],45,safe).returncode:return dict(report,status="VENV_FAILED")
            py=str(root/"venv"/"bin"/"python")
            if call([py,"-m","pip","install","--index-url","https://pypi.org/simple","--no-cache-dir","--only-binary=:all:","--retries","0","--timeout","15","kaggle==2.2.5","six==1.17.0"],100,safe).returncode:return dict(report,status="INSTALL_FAILED")
            (job/"smoke.py").write_text(SMOKE)
            # Never include credentials in code or notebook metadata.
            try:p=call([py,"-c",CHILD,str(job)],90,dict(safe,KAGGLE_API_TOKEN=token))
            except subprocess.TimeoutExpired:return dict(report,status="SUBMISSION_AMBIGUOUS",submission_attempted=None)
            lines=[l[len("ALBUMIST_RECEIPT "):] for l in p.stdout.splitlines() if l.startswith("ALBUMIST_RECEIPT ")]
            if p.returncode!=0 or len(lines)!=1 or len(lines[0])>2048:return dict(report,status="SUBMISSION_AMBIGUOUS",submission_attempted=None)
            r=json.loads(lines[0])
            if r.get("status") not in ("QUOTA_GATE_BLOCKED","OWNER_ID_UNAVAILABLE","SLUG_OR_INVENTORY_BLOCKED","ACTIVE_OR_UNKNOWN_ALBUMIST_KERNEL","SUBMISSION_AMBIGUOUS","PROVIDER_REJECTED","SUBMISSION_ACCEPTED"):return dict(report,status="SUBMISSION_AMBIGUOUS",submission_attempted=None)
            if "kernel_ref" in r and not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}/"+SLUG,r["kernel_ref"]):return dict(report,status="SUBMISSION_AMBIGUOUS",submission_attempted=None)
            if token in lines[0]:return dict(report,status="SUBMISSION_AMBIGUOUS",submission_attempted=None)
            return dict(report,**r)
    except BaseException as e:return dict(report,status="DISPATCH_ERROR",error_type=type(e).__name__,submission_attempted=None)
print(json.dumps(main(),sort_keys=True))
