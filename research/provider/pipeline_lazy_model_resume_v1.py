"""Actual learned extractor lazy model initialization and recovery on generated fixtures."""
import os,sys,subprocess,tempfile,json,hashlib
from datetime import datetime,timezone
from pathlib import Path
CHILD=r'''import json,sys,hashlib,time,resource,io,os,shutil,subprocess,urllib.request,statistics
from pathlib import Path
root=Path(sys.argv[1]);tmp=Path(sys.argv[2])
def emit(**d):print("ALBUMIST_RECEIPT "+json.dumps(d,sort_keys=True,allow_nan=False))
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
stage="assets"
try:
    expected={"model.safetensors":"9339ee3d736344d0ddcaa6c03edc9f89688f08caaea5401220885233da726fcc","config.json":"c586d856dbd5589b67525db9e791ee0917402405672c7773aead373efb7d7bca","preprocessor_config.json":"910e70b3956ac9879ebc90b22fb3bc8a75b6a0677814500101a4c072bd7857bd","tokenizer.json":"b556ac8c99757ffb677208af34bc8c6721572114111a6e0aaf5fa69ff0b8d842"}
    for n,h in expected.items():need((root/n).is_file() and sha(root/n)==h,"ASSET_HASH")
    meta=json.loads((root/"hf_model_api.json").read_text())
    need(meta["id"]=="wkcn/TinyCLIP-ViT-8M-16-Text-3M-YFCC15M" and meta["sha"]=="a2a8c6eaa2549ad66eb7c31b85022bf58273a26c" and meta["cardData"]["license"]=="mit","MODEL_LICENSE_METADATA")
    stage="source"
    base="fee7cf8ffd9b3cdb44042cfe892546970b70ab47";candidate="eccff621428b7788bad9392633717b92a01afabc"
    files={"baseline.py":(base,"extract_approved.py","f30d9de24f44284ebd2a22c58ec5edcb167f67a4"),"candidate.py":(candidate,"extract_approved.py","6ed5de23172696e23240574a5eeb16c2f99f2f1a"),"sample_plan.py":(base,"sample_plan.py","b4d639058938fc8cbb47ec78a6c0972599859b97"),"frozen_media_reader.py":(base,"frozen_media_reader.py","8c7a475e98a42e509d802dd50ce13aaf0ece817f"),"input_gate.py":(base,"input_gate.py","41c682fcc4b3b698dfec2b790b4e5ef260dea118")}
    src=tmp/"source";src.mkdir()
    for name,(rev,orig,pin) in files.items():
        url="https://raw.githubusercontent.com/fuxinger/Albumist-Research/"+rev+"/research/testsuite/master10k/"+orig
        with urllib.request.urlopen(url,timeout=15) as resp:
            need(resp.geturl()==url,"SOURCE_REDIRECT");raw=resp.read(2*1024**2+1)
        need(len(raw)<=2*1024**2 and hashlib.sha1(("blob %d"%len(raw)).encode()+b"\0"+raw).hexdigest()==pin,"SOURCE_PIN")
        compile(raw,name,"exec");(src/name).write_bytes(raw)
    stage="runtime"
    import torch,transformers,numpy as np
    from PIL import Image,ImageDraw
    need(torch.__version__.startswith("2.8.0") and torch.version.cuda is None and transformers.__version__=="4.56.2","CPU_RUNTIME_PIN")
    sys.path.insert(0,str(src))
    from input_gate import verify
    stage="fixture"
    fixture=tmp/"synthetic-fixture";fixture.mkdir();assets=fixture/"model";assets.mkdir()
    for n,h in expected.items():shutil.copyfile(root/n,assets/n);need(sha(assets/n)==h,"ASSET_COPY")
    rows=[]
    for i in range(96):
        im=Image.new("RGB",(224+(i%3)*16,224+(i%5)*8),((i*73+20)%256,(i*37+50)%256,(i*101+80)%256))
        d=ImageDraw.Draw(im);d.rectangle((12+i%11,25,120+i%9,130),fill=(240,(20+i*30)%256,40));d.ellipse((70,85+i%15,200,210),fill=(30,230,(110+i*10)%256))
        p=fixture/f"{i:03d}.png";im.save(p);s=("dev","validation","holdout")[i%3]
        rows.append(dict(id=str(i),sha256=sha(p),bytes=p.stat().st_size,kind="natural_photo",source="generated-fixture-held" if s=="holdout" else "generated-fixture-dev",rights_status="approved",privacy_status="approved",rights_evidence="Generated fixture control only; never scientific admission",split=s,groups=["generated-"+str(i)],path=p.name))
    ev=fixture/"fixture-review.txt";ev.write_text("Synthetic control only, no real corpus or scientific authorization.")
    manifest=dict(schema="albumist-master10k-v1",frozen=True,cross_corpus_near_duplicate_review="approved",independent_group_split_review="approved",rows=rows,sample_plan=dict(schema="albumist-reviewed-sample-plan-v1",review_status="approved",tasks=["T02"],rationale="Generated control only; never scientific sample evidence",minimum_natural_by_split={s:32 for s in ("dev","validation","holdout")},minimum_groups_by_split={s:32 for s in ("dev","validation","holdout")},independent_holdout_sources=["generated-fixture-held"],review_evidence_path=ev.name,review_evidence_sha256=sha(ev)))
    mp=tmp/"fixture-manifest.json";mp.write_text(json.dumps(manifest));mh=sha(mp)
    gate=verify(manifest,fixture,2);gate["manifest_sha256"]=mh;gp=tmp/"fixture-gate.json";gp.write_text(json.dumps(gate))
    policy=tmp/"fixture-policy.json";policy.write_text(json.dumps(dict(schema="albumist-tinyclip-policy-v1",frozen=True,manifest_sha256=mh,model_rights_review="approved",execution_review="approved",revision=meta["sha"],torch=torch.__version__,transformers=transformers.__version__,model_dir="model",asset_sha256=expected)))
    stage="extract"
    commands={};dirs={};times={};checks=[]
    def ck(name,v):
        need(v,name);checks.append(name)
    for name in ("baseline","candidate"):
        out=tmp/("out-"+name);out.mkdir()
        commands[name]=[sys.executable,str(src/(name+".py")),"tinyclip","--manifest",str(mp),"--gate",str(gp),"--root",str(fixture),"--out",str(out),"--phase-seconds","90","--model-policy",str(policy)]
        t=time.perf_counter();p=subprocess.run(commands[name],capture_output=True,timeout=100);times[name]=time.perf_counter()-t
        ck("EXTRACT_"+name.upper(),p.returncode==0)
        cp=list(out.glob("tinyclip-*/checkpoint.json"));need(len(cp)==1,"CHECKPOINT");dirs[name]=cp[0].parent
        cc=json.loads(cp[0].read_text());ck("COVERAGE_"+name.upper(),cc["complete"] is True and cc["processed"]==96)
    def features(name):
        return np.concatenate([np.load(dirs[name]/f"{i:06d}.npy",allow_pickle=False) for i in (0,64)])
    expected_vectors=features("baseline");actual=features("candidate")
    ck("EXACT_FEATURE_PARITY",np.array_equal(expected_vectors,actual) and actual.shape==(96,512))
    s=json.loads((dirs["candidate"]/"checkpoint.json").read_text());ck("INITIALIZE_ONCE",s["model_initializations"]==1 and s["new_chunks"]==2)
    stage="resume"
    resumes={k:[] for k in commands};pins={n:{p.name:sha(p) for p in d.glob("*.npy")} for n,d in dirs.items()}
    for rep in range(3):
        for name in (("baseline","candidate") if rep%2==0 else ("candidate","baseline")):
            t=time.perf_counter();p=subprocess.run(commands[name],capture_output=True,timeout=60);resumes[name].append(time.perf_counter()-t)
            ck("RESUME_"+name.upper()+str(rep),p.returncode==0 and pins[name]=={p.name:sha(p) for p in dirs[name].glob("*.npy")})
    d=dirs["candidate"];s=json.loads((d/"checkpoint.json").read_text());ck("NO_MODEL_INITIALIZATION",s["model_initializations"]==0 and s["new_chunks"]==0 and s["reused_chunks"]==2)
    (d/"checkpoint.json").unlink();(d/"summary.json").unlink()
    p=subprocess.run(commands["candidate"],capture_output=True,timeout=60)
    ck("REBUILD_AGGREGATE_WITHOUT_MODEL",p.returncode==0 and json.loads((d/"checkpoint.json").read_text())["model_initializations"]==0)
    # Simulate a missing final generated chunk, never touch real corpus.
    (d/"000064.npy").unlink();(d/"000064.json").unlink()
    p=subprocess.run(commands["candidate"],capture_output=True,timeout=100)
    s=json.loads((d/"checkpoint.json").read_text());ck("REBUILD_ONLY_MISSING_CHUNK",p.returncode==0 and s["model_initializations"]==1 and s["new_chunks"]==1 and s["reused_chunks"]==1 and np.array_equal(features("candidate"),expected_vectors))
    (d/"000000.npy").write_bytes(b"tampered")
    p=subprocess.run(commands["candidate"],capture_output=True,timeout=60);ck("TAMPER_REJECTED",p.returncode!=0)
    ck("ORIGINAL_ASSETS_UNCHANGED",all(sha(root/n)==h for n,h in expected.items()))
    emit(status="PIPELINE_LAZY_MODEL_RESUME_VERIFIED",checks=len(checks),source_pins_verified=len(files),candidate_revision=candidate,baseline_revision=base,generated_images=96,feature_dimension=512,exact_feature_parity=True,initial_seconds=times,resume_seconds={k:statistics.median(v) for k,v in resumes.items()},model_initializations_completed_resume=0,model_initializations_partial_resume=1,holdout_used=False,scientific_admission=False)
except Exception as e:
    emit(status="PIPELINE_LAZY_MODEL_RESUME_BLOCKED",stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,ValueError) and str(e).replace("_","").isalnum() and len(str(e))<80 else "RUNTIME_OR_FORMAT")
'''
def main():
    report={"schema":"albumist-pipeline-lazy-model-resume-v1","utc":datetime.now(timezone.utc).isoformat(),"real_photos_used":False,"scientific_admission":False,"additional_cost_requested":False}
    try:
        root=Path.cwd()/"master10k_tinyclip_assets"
        if not root.is_dir():return dict(report,status="ASSET_DIR_UNAVAILABLE")
        with tempfile.TemporaryDirectory(prefix="albumist-lazy-resume-") as tmp:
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
            p=call([py,"-c",CHILD,str(root),tmp],300)
            lines=[l[len("ALBUMIST_RECEIPT "):] for l in p.stdout.splitlines() if l.startswith("ALBUMIST_RECEIPT ")]
            if p.returncode!=0 or len(lines)!=1 or len(lines[0])>16384:return dict(report,status="PROCESS_BLOCKED",returncode=p.returncode)
            return dict(report,**json.loads(lines[0]))
    except Exception as e:return dict(report,status="ELIGIBILITY_PROCESS_ERROR",error_type=type(e).__name__)
print(json.dumps(main(),sort_keys=True))
