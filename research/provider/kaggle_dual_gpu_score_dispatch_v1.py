"""Submit once, private dual T4 row-sharded score-kernel comparison, bounded 300 seconds. No real photos, research data or paid service."""
import os,sys,json,subprocess,tempfile,pathlib,re,hashlib
from datetime import datetime,timezone
SLUG="albumist-dual-gpu-score-20261211-d12a74"
SMOKE=r'''import json,time,statistics,random,torch
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
assert torch.cuda.is_available()
torch.manual_seed(20261211);torch.set_num_threads(2)
torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
N,C,D=16384,512,384
x=torch.nn.functional.normalize(torch.randn(N,D,dtype=torch.float64),dim=1)
pos=torch.nn.functional.normalize(torch.randn(C,D,dtype=torch.float64),dim=1)
neg=torch.nn.functional.normalize(torch.randn(C,D,dtype=torch.float64),dim=1)
ref=x@pos.T-x@neg.T
n=torch.cuda.device_count();assert n==2 and all("T4" in torch.cuda.get_device_name(i) for i in range(n))
# Each GPU has an independent copy of the prototypes; row partition only.
# No approximation, no shared writer, and host result includes transfer time.
data={}
for i in range(n):
    dev=torch.device("cuda",i)
    data[i]=(x.to(dev,torch.float32),pos.to(dev,torch.float32),neg.to(dev,torch.float32))
def calc(i,start,end,chunk):
    dev=torch.device("cuda",i);a,p,q=data[i]
    with torch.cuda.device(dev):
        z=torch.cat([v@p.T-v@q.T for v in a[start:end].split(chunk)],dim=0)
        return z.cpu()
def run(arm):
    if arm=="single_dense":return calc(0,0,N,N)
    if arm=="single_chunk1024":return calc(0,0,N,1024)
    chunk=N//2 if arm=="dual_dense" else 1024
    with ThreadPoolExecutor(max_workers=2) as pool:
        a=pool.submit(calc,0,0,N//2,chunk);b=pool.submit(calc,1,N//2,N,chunk)
        return torch.cat([a.result(),b.result()],dim=0)
arms=["single_dense","single_chunk1024","dual_dense","dual_chunk1024"]
for arm in arms:
    z=run(arm);assert tuple(z.shape)==(N,C);del z
records={arm:[] for arm in arms};r=random.Random(2741)
for rep in range(5):
    order=arms.copy();r.shuffle(order)
    for arm in order:
        t=time.perf_counter();z=run(arm);elapsed=time.perf_counter()-t
        assert tuple(z.shape)==(N,C) and torch.isfinite(z).all()
        delta=(z.double()-ref).abs()
        mismatch=int(((z>=0)!=(ref>=0)).sum())
        top=(z.topk(5,dim=1).indices.unsqueeze(2)==ref.topk(5,dim=1).indices.unsqueeze(1)).any(2).sum().item()/(N*5)
        records[arm].append(dict(seconds=elapsed,max_abs_error=float(delta.max()),sign_mismatches=mismatch,top5_overlap=float(top)))
        del z,delta
out=dict(schema="albumist-kaggle-dual-gpu-score-v1",nonce="d12a74",status="BENCHMARK_COMPLETE",gpu_count=n,torch_version=torch.__version__,images=N,classes=C,dimension=D,seed=20261211,repeats=5,results=[dict(method=k,median_seconds=statistics.median(v["seconds"] for v in a),min_seconds=min(v["seconds"] for v in a),max_seconds=max(v["seconds"] for v in a),max_abs_error=max(v["max_abs_error"] for v in a),sign_mismatches=max(v["sign_mismatches"] for v in a),top5_overlap=min(v["top5_overlap"] for v in a),individual_seconds=[v["seconds"] for v in a]) for k,a in records.items()],real_photos_used=False,research_data_used=False,scope="Synthetic exact float32 row-sharded two-GPU scoring incl host transfer; not model quality")
Path("/kaggle/working/albumist-dual-gpu-score.json").write_text(json.dumps(out,sort_keys=True,allow_nan=False))
print(json.dumps(out,sort_keys=True,allow_nan=False))
'''
CHILD=r'''import json,re,sys,pathlib,hashlib
from kaggle import api
from datetime import datetime,timezone
root=pathlib.Path(sys.argv[1])
slug="albumist-dual-gpu-score-20261211-d12a74"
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
meta={"id":ref,"title":"Albumist Dual GPU Score 20261211 D12a74","code_file":"smoke.py","language":"python","kernel_type":"script","is_private":True,"enable_gpu":True,"enable_tpu":False,"enable_internet":False,"dataset_sources":[],"competition_sources":[],"kernel_sources":[],"model_sources":[],"machine_shape":"NvidiaTeslaT4"}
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
    report={"schema":"albumist-kaggle-dual-gpu-score-dispatch-v1","utc":datetime.now(timezone.utc).isoformat(),"research_data_transferred":False,"gpu_execution_verified":False,"submission_attempted":False,"source_sha256":hashlib.sha256(SMOKE.encode()).hexdigest()}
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
