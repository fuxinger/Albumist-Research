# Run in a single Basic-CPU Deepnote job after manifest acquisition.
import os,sys,pathlib,subprocess,json,time
root=pathlib.Path("landmark27"); assert (root/"manifest.json").is_file()
libs=pathlib.Path("public_specialist_libraries").resolve()
libs.mkdir(exist_ok=True)
env=os.environ.copy();env.update({"PYTHONPATH":str(libs),"OMP_NUM_THREADS":"2","MKL_NUM_THREADS":"2","OPENBLAS_NUM_THREADS":"2","HF_HUB_DISABLE_TELEMETRY":"1","HF_HUB_DISABLE_IMPLICIT_TOKEN":"1","HF_HUB_DISABLE_XET":"1","TOKENIZERS_PARALLELISM":"false"})
def run(args,limit):
    t=time.monotonic()
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=limit,env=env)
        return {"rc":p.returncode,"seconds":time.monotonic()-t,"stdout":p.stdout[-14000:],"stderr":p.stderr[-3000:]}
    except subprocess.TimeoutExpired:return {"rc":124,"seconds":time.monotonic()-t,"stderr":"timeout"}
result={"install":{},"arms":{}}
def save(): (root/"job_result.json").write_text(json.dumps(result,indent=2))
for group,pkgs in {"semantic":["transformers==4.57.1","huggingface-hub==0.35.3","safetensors==0.6.2","sentencepiece==0.2.1","protobuf==6.33.5"],"classical":["opencv-python-headless==4.13.0.92"],"onnx":["onnx==1.20.1","onnxruntime==1.24.2"]}.items():
    result["install"][group]=run([sys.executable,"-m","pip","install","--disable-pip-version-check","--only-binary=:all:","--target",str(libs),*pkgs],180)
    save();print("INSTALL",group,result["install"][group]["rc"],flush=True)
for arm in ["dinov2","siglip2","resnet50","classical"]:
    result["arms"][arm]=run([sys.executable,"landmark27_extract.py",arm],240)
    save();print("ARM",arm,result["arms"][arm]["rc"],result["arms"][arm].get("stdout","")[-1500:],flush=True)
result["evaluation"]=run([sys.executable,"landmark27_evaluate.py"],120)
save()
print("EVALUATION",result["evaluation"]["rc"],result["evaluation"].get("stdout","")[-14000:],flush=True)
print("ERRORS",json.dumps({k:v.get("stderr","")[-1000:] for k,v in {**result["install"],**result["arms"],"evaluation":result["evaluation"]}.items() if v["rc"]}),flush=True)
