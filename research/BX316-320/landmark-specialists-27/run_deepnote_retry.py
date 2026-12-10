# Corrected single-job execution: ordinary pip installs in this kernel, not --target.
# Previous run stays isolated; never start this while prior detached job is active.
import os,sys,pathlib,subprocess,json,time
root=pathlib.Path("landmark27"); assert (root/"manifest.json").is_file()
env=os.environ.copy()
env.update({"OMP_NUM_THREADS":"2","MKL_NUM_THREADS":"2","OPENBLAS_NUM_THREADS":"2","HF_HUB_DISABLE_TELEMETRY":"1","HF_HUB_DISABLE_IMPLICIT_TOKEN":"1","HF_HUB_DISABLE_XET":"1","TOKENIZERS_PARALLELISM":"false"})
env.pop("PYTHONPATH",None)
def run(args,limit):
    t=time.monotonic()
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=limit,env=env)
        return {"rc":p.returncode,"seconds":time.monotonic()-t,"stdout":p.stdout[-20000:],"stderr":p.stderr[-3000:]}
    except subprocess.TimeoutExpired as e:
        def tail(s):return (s.decode(errors="replace") if isinstance(s,bytes) else s or "")[-3000:]
        return {"rc":124,"seconds":time.monotonic()-t,"stdout":tail(e.stdout),"stderr":"timeout "+tail(e.stderr)}
result={"install":{},"arms":{}}
def save():
    p=root/"job_result_retry.json";tmp=p.with_suffix(".tmp");tmp.write_text(json.dumps(result,indent=2));tmp.replace(p)
def step(section,key,args,limit):
    result[section][key]=run(args,limit);save()
    print(section,key,result[section][key]["rc"],result[section][key]["stdout"][-1000:],flush=True)
    return result[section][key]["rc"]
# Start a real comparison arm with preinstalled dependencies; do not make all tests wait for installs.
step("arms","resnet50",[sys.executable,"landmark27_extract.py","resnet50"],240)
if step("install","classical",[sys.executable,"-m","pip","install","--disable-pip-version-check","--only-binary=:all:","opencv-python-headless==4.13.0.92"],90)==0:
    step("arms","classical",[sys.executable,"landmark27_extract.py","classical"],240)
if step("install","semantic",[sys.executable,"-m","pip","install","--disable-pip-version-check","--only-binary=:all:","transformers==4.57.1","huggingface-hub==0.35.3","safetensors==0.6.2","sentencepiece==0.2.1","protobuf==6.33.5"],120)==0:
    for arm in ["dinov2","siglip2"]:step("arms",arm,[sys.executable,"landmark27_extract.py",arm],240)
# Never silently read a stale failed run's embedding files.
expected={"dinov2":["dinov2"],"siglip2":["siglip2"],"resnet50":["resnet50"],"classical":["rgb","orb_geometry"]}
for arm,files in expected.items():
    if result["arms"].get(arm,{}).get("rc")!=0:
        for name in files:(root/(name+".npy")).unlink(missing_ok=True)
result["evaluation"]=run([sys.executable,"landmark27_evaluate.py"],120);save()
print("EVALUATION",result["evaluation"]["rc"],result["evaluation"]["stdout"],flush=True)
print("ERRORS",json.dumps({k:v.get("stderr","")[-1000:] for k,v in {**result["install"],**result["arms"],"evaluation":result["evaluation"]}.items() if v["rc"]}),flush=True)
