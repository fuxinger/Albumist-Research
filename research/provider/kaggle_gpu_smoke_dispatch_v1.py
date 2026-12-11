"""Submit once, only the private standard T4 synthetic smoke. No research data or paid service."""
import os,sys,json,subprocess,tempfile,pathlib,re,hashlib
from datetime import datetime,timezone
SLUG="albumist-gpu-smoke-20261211-a91e7c"
SMOKE=r'''import json, time, math, torch
from pathlib import Path
assert torch.cuda.is_available(), "CUDA unavailable"
n=torch.cuda.device_count()
assert 1<=n<=2,"unexpected GPU count"
results=[]
for i in range(n):
    name=torch.cuda.get_device_name(i)
    assert "T4" in name,"unexpected accelerator"
    d=torch.device("cuda",i)
    x=torch.ones((256,256),dtype=torch.float32,device=d)
    torch.cuda.synchronize(d)
    t=time.perf_counter()
    y=x@x
    torch.cuda.synchronize(d)
    elapsed=time.perf_counter()-t
    assert y.is_cuda and bool(torch.all(y==256).item()),"GPU math mismatch"
    results.append({"device_index":i,"t4":True,"memory_bytes":torch.cuda.get_device_properties(i).total_memory,"matrix_correct":True,"elapsed_seconds":round(elapsed,6)})
out={"schema":"albumist-kaggle-gpu-smoke-v1","nonce":"a91e7c","status":"GPU_SMOKE_PASS","gpu_count":n,"results":results,"research_data_used":False}
Path("/kaggle/working/albumist-gpu-smoke.json").write_text(json.dumps(out,sort_keys=True))
print(json.dumps(out,sort_keys=True))
'''
CHILD=r'''import json,re,sys,pathlib,hashlib
from kaggle import api
from datetime import datetime,timezone
root=pathlib.Path(sys.argv[1])
slug="albumist-gpu-smoke-20261211-a91e7c"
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
listed=api.kernels_list_with_response(mine=True,search=slug,page_size=100)
if listed is None or listed.next_page_token or any(str(getattr(k,"ref","")).lower()==ref.lower() for k in (listed.kernels or [])):
    emit(status="SLUG_OR_INVENTORY_BLOCKED",submission_attempted=False);sys.exit(0)
meta={"id":ref,"title":"Albumist GPU Smoke 20261211 A91e7c","code_file":"smoke.py","language":"python","kernel_type":"script","is_private":True,"enable_gpu":True,"enable_tpu":False,"enable_internet":False,"dataset_sources":[],"competition_sources":[],"kernel_sources":[],"model_sources":[],"machine_shape":"NvidiaTeslaT4"}
(root/"kernel-metadata.json").write_text(json.dumps(meta))
# This is the only submission in the program. No retry on exception or timeout.
try:
    res=api.kernels_push(str(root),timeout="300",acc="NvidiaTeslaT4",no_run=False)
except BaseException:
    emit(status="SUBMISSION_AMBIGUOUS",submission_attempted=True,kernel_ref=ref);sys.exit(0)
if res is None:
    emit(status="SUBMISSION_AMBIGUOUS",submission_attempted=True,kernel_ref=ref);sys.exit(0)
if res.error:
    emit(status="PROVIDER_REJECTED",submission_attempted=True,kernel_ref=ref);sys.exit(0)
version=getattr(res,"versionNumber",None)
if type(version) is not int or version!=1:
    emit(status="SUBMISSION_AMBIGUOUS",submission_attempted=True,kernel_ref=ref);sys.exit(0)
emit(status="SUBMISSION_ACCEPTED",submission_attempted=True,kernel_ref=ref,version=version,timeout_seconds=300,private_requested=True,internet_disabled=True,accelerator_requested="NvidiaTeslaT4",gpu_remaining_hours_before=round((gpu.total_time_allowed-gpu.time_used).total_seconds()/3600,2))
'''
def main():
    report={"schema":"albumist-kaggle-gpu-dispatch-v1","utc":datetime.now(timezone.utc).isoformat(),"research_data_transferred":False,"gpu_execution_verified":False,"submission_attempted":False,"source_sha256":hashlib.sha256(SMOKE.encode()).hexdigest()}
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
            if r.get("status") not in ("QUOTA_GATE_BLOCKED","OWNER_ID_UNAVAILABLE","SLUG_OR_INVENTORY_BLOCKED","SUBMISSION_AMBIGUOUS","PROVIDER_REJECTED","SUBMISSION_ACCEPTED"):return dict(report,status="SUBMISSION_AMBIGUOUS",submission_attempted=None)
            if "kernel_ref" in r and not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}/"+SLUG,r["kernel_ref"]):return dict(report,status="SUBMISSION_AMBIGUOUS",submission_attempted=None)
            if token in lines[0]:return dict(report,status="SUBMISSION_AMBIGUOUS",submission_attempted=None)
            return dict(report,**r)
    except BaseException as e:return dict(report,status="DISPATCH_ERROR",error_type=type(e).__name__,submission_attempted=None)
print(json.dumps(main(),sort_keys=True))
