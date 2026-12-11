"""Read-only reconciliation of exact private smoke notebook version. Never submits."""
import os,sys,json,subprocess,tempfile,pathlib,re
from datetime import datetime,timezone
CHILD=r'''import json,re,sys,pathlib,hashlib,math
from kaggle import api
root=pathlib.Path(sys.argv[1])
def emit(**d):print("ALBUMIST_RECEIPT "+json.dumps(d,sort_keys=True))
owner=api.get_config_value("username")
if not isinstance(owner,str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}",owner):
    emit(status="OWNER_ID_UNAVAILABLE");sys.exit(0)
ref=owner+"/albumist-gpu-smoke-20261211-a91e7c/1"
def need(ok):
    if not ok:raise ValueError("verification")
try:
    pulled=root/"pull";pulled.mkdir()
    api.kernels_pull(ref,str(pulled),metadata=True,quiet=True)
    meta=json.loads((pulled/"kernel-metadata.json").read_text())
    need(meta["id"]==ref.rsplit("/",1)[0] and meta["is_private"] is True and meta["enable_gpu"] is True and meta["enable_internet"] is False)
    need(not any(meta.get(k) for k in ("dataset_sources","competition_sources","kernel_sources","model_sources")))
    code=pathlib.Path(meta["code_file"]);need(code.name==str(code) and code.suffix==".py")
    need(hashlib.sha256((pulled/code).read_bytes()).hexdigest()=="ead7d3ff0de1704d3ad268139ce241f3479f5d12726730bae4b9a6ff6c617206")
    verified={"private_verified":True,"internet_disabled_verified":True,"source_verified":True,"version":1}
    session=api.kernels_status(ref)
    raw=str(session.status).lower().split(".")[-1]
    if raw not in ("complete","completed","success","running","queued","pending","error","failed","cancelled","canceled"):
        emit(status="SESSION_STATUS_UNKNOWN",**verified);sys.exit(0)
    if raw not in ("complete","completed","success"):
        emit(status="SESSION_"+raw.upper(),**verified);sys.exit(0)
    out=root/"output";out.mkdir()
    api.kernels_output(ref,str(out),file_pattern=r"^albumist-gpu-smoke\.json$",quiet=True,page_size=20)
    p=out/"albumist-gpu-smoke.json"
    need(p.is_file() and not p.is_symlink() and p.stat().st_size<=4096)
    d=json.loads(p.read_text())
    need(d.get("schema")=="albumist-kaggle-gpu-smoke-v1" and d.get("nonce")=="a91e7c" and d.get("status")=="GPU_SMOKE_PASS" and d.get("research_data_used") is False)
    n=d.get("gpu_count");need(type(n) is int and 1<=n<=2)
    rows=d.get("results");need(isinstance(rows,list) and len(rows)==n)
    safe=[]
    for i,r in enumerate(rows):
        need(r.get("device_index")==i and r.get("t4") is True and r.get("matrix_correct") is True)
        mem=r.get("memory_bytes");elapsed=r.get("elapsed_seconds")
        need(type(mem) is int and 1024**3<=mem<=32*1024**3 and type(elapsed) in (float,int) and math.isfinite(elapsed) and 0<=elapsed<=300)
        safe.append({"device_index":i,"memory_bytes":mem,"matrix_correct":True,"elapsed_seconds":elapsed})
    emit(status="GPU_SMOKE_VERIFIED",gpu_execution_verified=True,gpu_count=n,results=safe,output_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),**verified)
except Exception as e:
    emit(status="VERIFICATION_BLOCKED",error_type=type(e).__name__)
'''
def main():
    report={"schema":"albumist-kaggle-gpu-verify-v1","utc":datetime.now(timezone.utc).isoformat(),"new_gpu_jobs_submitted":0,"gpu_execution_verified":False,"research_data_transferred":False}
    token=os.environ.get("KAGGLE_API_TOKEN","").strip()
    if not token:return dict(report,status="TOKEN_NOT_INJECTED")
    try:
        compile(CHILD,"verify.py","exec")
        with tempfile.TemporaryDirectory(prefix="albumist-kaggle-verify-") as tmp:
            root=pathlib.Path(tmp);cfg=root/"config";cfg.mkdir(mode=0o700)
            safe={k:os.environ[k] for k in ("PATH","LANG","LC_ALL","SSL_CERT_FILE","SSL_CERT_DIR","REQUESTS_CA_BUNDLE") if k in os.environ}
            safe.update(HOME=tmp,KAGGLE_CONFIG_DIR=str(cfg),PIP_CONFIG_FILE=os.devnull,PIP_DISABLE_PIP_VERSION_CHECK="1",PIP_NO_INPUT="1")
            def call(args,timeout,env):return subprocess.run(args,cwd=tmp,env=env,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=timeout)
            if call([sys.executable,"-m","venv",str(root/"venv")],45,safe).returncode:return dict(report,status="VENV_FAILED")
            py=str(root/"venv"/"bin"/"python")
            if call([py,"-m","pip","install","--index-url","https://pypi.org/simple","--no-cache-dir","--only-binary=:all:","--retries","0","--timeout","15","kaggle==2.2.5","six==1.17.0"],100,safe).returncode:return dict(report,status="INSTALL_FAILED")
            p=call([py,"-c",CHILD,tmp],90,dict(safe,KAGGLE_API_TOKEN=token))
            lines=[l[len("ALBUMIST_RECEIPT "):] for l in p.stdout.splitlines() if l.startswith("ALBUMIST_RECEIPT ")]
            if p.returncode!=0 or len(lines)!=1 or len(lines[0])>4096 or token in lines[0]:return dict(report,status="READBACK_UNCONFIRMED")
            return dict(report,**json.loads(lines[0]))
    except BaseException as e:return dict(report,status="READBACK_ERROR",error_type=type(e).__name__)
print(json.dumps(main(),sort_keys=True))
