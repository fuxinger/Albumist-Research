"""TinyCLIP batch/thread throughput on exact already acquired assets, generated inputs only."""
import os,sys,subprocess,tempfile,json,hashlib
from datetime import datetime,timezone
from pathlib import Path
CHILD=r'''import json,sys,hashlib,time,resource,math,io
from pathlib import Path
root=Path(sys.argv[1]);tmp=Path(sys.argv[2])
def emit(**d):print("ALBUMIST_RECEIPT "+json.dumps(d,sort_keys=True,allow_nan=False))
def need(ok,msg):
    if not ok:raise ValueError(msg)
stage="asset_pins"
try:
    expected={"model.safetensors":"9339ee3d736344d0ddcaa6c03edc9f89688f08caaea5401220885233da726fcc","config.json":"c586d856dbd5589b67525db9e791ee0917402405672c7773aead373efb7d7bca","preprocessor_config.json":"910e70b3956ac9879ebc90b22fb3bc8a75b6a0677814500101a4c072bd7857bd","tokenizer.json":"b556ac8c99757ffb677208af34bc8c6721572114111a6e0aaf5fa69ff0b8d842"}
    for n,h in expected.items():
        p=root/n;need(p.is_file() and not p.is_symlink() and p.stat().st_size<=100*1024**2,"ASSET")
        with p.open("rb") as f:need(hashlib.file_digest(f,"sha256").hexdigest()==h,"ASSET_HASH")
    meta=json.loads((root/"hf_model_api.json").read_text())
    need(meta["id"]=="wkcn/TinyCLIP-ViT-8M-16-Text-3M-YFCC15M" and meta["sha"]=="a2a8c6eaa2549ad66eb7c31b85022bf58273a26c" and meta["cardData"]["license"]=="mit","MODEL_LICENSE_METADATA")
    stage="runtime_import"
    import torch,transformers,numpy as np
    from PIL import Image,ImageDraw
    from transformers import CLIPModel,AutoImageProcessor,AutoTokenizer
    need(torch.__version__.startswith("2.8.0") and torch.version.cuda is None and transformers.__version__=="4.56.2","CPU_RUNTIME_PIN")
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(20261211)
    stage="model_load";t=time.perf_counter()
    model=CLIPModel.from_pretrained(root,local_files_only=True,use_safetensors=True).cpu().eval()
    proc=AutoImageProcessor.from_pretrained(root,local_files_only=True,trust_remote_code=False,use_fast=False)
    tok=AutoTokenizer.from_pretrained(root,local_files_only=True,trust_remote_code=False)
    need(model.config.projection_dim==512,"DIMENSION")
    load=time.perf_counter()-t
    images=[]
    for i in range(32):
        im=Image.new("RGB",(224+(i%3)*16,224+(i%5)*8),((i*73+20)%256,(i*37+50)%256,(i*101+80)%256))
        d=ImageDraw.Draw(im);d.rectangle((12+i%11,25,120+i%9,130),fill=(240,(20+i*30)%256,40));d.ellipse((70,85+i%15,200,210),fill=(30,230,(110+i*10)%256));images.append(im)
    import statistics
    stage="throughput"
    def compute(batch_size):
        out=[]
        with torch.inference_mode():
            for start in range(0,len(images),batch_size):
                x=proc(images=images[start:start+batch_size],return_tensors="pt")["pixel_values"]
                y=torch.nn.functional.normalize(model.visual_projection(model.vision_model(pixel_values=x).pooler_output),dim=1)
                out.append(y)
        return torch.cat(out)
    torch.set_num_threads(2);baseline=compute(4)
    need(tuple(baseline.shape)==(32,512) and bool(torch.isfinite(baseline).all()),"OUTPUT")
    # Interleave two thread counts and five batch sizes; same generated inputs,
    # one untimed warmup per shape, three timed full passes, no real photos.
    configs=[(threads,batch) for batch in (4,1,16,2,8) for threads in (2,1)]
    results=[]
    for threads,batch in configs:
        torch.set_num_threads(threads);warm=compute(batch)
        need(tuple(warm.shape)==(32,512),"OUTPUT")
        seconds=[];max_abs=0.;repeat_diff=0.;prior=None
        for k in range(3):
            start=time.perf_counter();z=compute(batch);seconds.append(time.perf_counter()-start)
            need(tuple(z.shape)==(32,512) and bool(torch.isfinite(z).all()),"OUTPUT")
            max_abs=max(max_abs,float((z-baseline).abs().max()))
            if prior is not None:repeat_diff=max(repeat_diff,float((z-prior).abs().max()))
            prior=z
        need(max_abs<=1e-4 and repeat_diff<=1e-6,"PARITY")
        results.append({"threads":threads,"batch_size":batch,"images":32,"repeats":3,"median_seconds":statistics.median(seconds),"images_per_second":32/statistics.median(seconds),"max_abs_vs_batch4_threads2":max_abs,"repeat_max_abs":repeat_diff})
    winner=max(results,key=lambda z:z["images_per_second"])
    p=tmp/"generated-baseline.npy";np.save(p,baseline.numpy(),allow_pickle=False)
    need(np.array_equal(np.load(p,allow_pickle=False),baseline.numpy()),"READBACK")
    emit(status="TINYCLIP_SYNTHETIC_BATCH_THROUGHPUT_VERIFIED",asset_pins_verified=len(expected),model_license_declared="MIT",revision=meta["sha"],torch=torch.__version__,transformers=transformers.__version__,dimension=512,load_seconds=load,image_rows=32,configs=len(results),results=results,fastest_tested=winner,global_peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,output_sha256=hashlib.sha256(p.read_bytes()).hexdigest())
except Exception as e:
    emit(status="TINYCLIP_ELIGIBILITY_BLOCKED",stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,ValueError) and str(e) in ("ASSET","ASSET_HASH","MODEL_LICENSE_METADATA","CPU_RUNTIME_PIN","DIMENSION","OUTPUT","PARITY","READBACK") else "RUNTIME_OR_FORMAT")
'''
def main():
    report={"schema":"albumist-tinyclip-batch-throughput-v1","utc":datetime.now(timezone.utc).isoformat(),"real_photos_used":False,"scientific_admission":False,"additional_cost_requested":False}
    try:
        root=Path.cwd()/"master10k_tinyclip_assets"
        if not root.is_dir():return dict(report,status="ASSET_DIR_UNAVAILABLE")
        with tempfile.TemporaryDirectory(prefix="albumist-tinyclip-throughput-") as tmp:
            env={k:os.environ[k] for k in ("PATH","HOME","LANG","LC_ALL","LD_LIBRARY_PATH","PYTHONPATH") if k in os.environ}
            env.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_DATASETS_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",CUDA_VISIBLE_DEVICES="",TOKENIZERS_PARALLELISM="false",OMP_NUM_THREADS="2",MKL_NUM_THREADS="2")
            # Do not repeat the unavailable default environment. Fresh ephemeral ordinary venv.
            env.update(PIP_CONFIG_FILE=os.devnull,PIP_DISABLE_PIP_VERSION_CHECK="1",PIP_NO_INPUT="1",PYTHONNOUSERSITE="1")
            def call(args,seconds):return subprocess.run(args,cwd=tmp,env=env,capture_output=True,text=True,timeout=seconds)
            if call([sys.executable,"-m","venv",str(Path(tmp)/"venv")],45).returncode:return dict(report,status="VENV_FAILED")
            py=str(Path(tmp)/"venv"/"bin"/"python")
            common=[py,"-m","pip","install","--no-cache-dir","--only-binary=:all:","--retries","0","--timeout","25"]
            p=call(common+["--index-url","https://download.pytorch.org/whl/cpu","torch==2.8.0","torchvision==0.23.0"],180)
            if p.returncode:return dict(report,status="CPU_WHEEL_INSTALL_FAILED",exit_code=p.returncode)
            p=call(common+["--index-url","https://pypi.org/simple","transformers==4.56.2","numpy==2.2.6","Pillow==11.3.0","safetensors==0.6.2"],150)
            if p.returncode:return dict(report,status="TRANSFORMERS_INSTALL_FAILED",exit_code=p.returncode)
            p=call([py,"-m","pip","freeze"],20)
            if p.returncode:return dict(report,status="RUNTIME_FREEZE_FAILED")
            report["runtime_freeze_sha256"]=hashlib.sha256(p.stdout.encode()).hexdigest()
            report["runtime_install_verified"]=True
            p=call([py,"-c",CHILD,str(root),tmp],240)
            lines=[l[len("ALBUMIST_RECEIPT "):] for l in p.stdout.splitlines() if l.startswith("ALBUMIST_RECEIPT ")]
            if p.returncode!=0 or len(lines)!=1 or len(lines[0])>16384:return dict(report,status="PROCESS_BLOCKED",returncode=p.returncode)
            return dict(report,**json.loads(lines[0]))
    except Exception as e:return dict(report,status="ELIGIBILITY_PROCESS_ERROR",error_type=type(e).__name__)
print(json.dumps(main(),sort_keys=True))
