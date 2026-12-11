"""Read-only exact T02 private numerical benchmark reconciliation. Never submits."""
import os,sys,json,subprocess,tempfile,pathlib,re
from datetime import datetime,timezone
CHILD=r'''import json,re,sys,pathlib,hashlib,math
from kaggle import api
root=pathlib.Path(sys.argv[1])
def emit(**d):print("ALBUMIST_RECEIPT "+json.dumps(d,sort_keys=True))
owner=api.get_config_value("username")
if not isinstance(owner,str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}",owner):
    emit(status="OWNER_ID_UNAVAILABLE");sys.exit(0)
base=owner+"/albumist-t02-score-20261211-b42d91"
ref=base+"/1"
# Diagnose ownership and status on the documented owner/slug listing, independently of exact-version pull.
try:
    # Search may tokenize the human-readable title differently from the slug.
    listing=api.kernels_list_with_response(mine=True,page_size=100)
    matches=[k for k in (listing.kernels or []) if str(getattr(k,"ref","")).lower()==base.lower()]
    if listing.next_page_token or len(matches)!=1:
        # Independent exact base status, no write and no retry of exact pull.
        try:
            sess=api.kernels_status(base)
            raw=str(sess.status).lower().split(".")[-1]
            if raw not in ("complete","completed","success","running","queued","pending","error","failed","cancelled","canceled"):raw="unknown"
            emit(status="BASE_STATUS_"+raw.upper(),owned_match_count=len(matches),inventory_truncated=bool(listing.next_page_token));sys.exit(0)
        except Exception as err:
            response=getattr(err,"response",None);code=getattr(response,"status_code",None)
            if type(code) is not int:code=getattr(err,"status",None)
            emit(status="BASE_STATUS_BLOCKED",owned_match_count=len(matches),inventory_truncated=bool(listing.next_page_token),http_status=code if type(code) is int and 100<=code<=599 else None);sys.exit(0)
    sess=api.kernels_status(base)
    raw=str(sess.status).lower().split(".")[-1]
    if raw not in ("complete","completed","success","running","queued","pending","error","failed","cancelled","canceled"):
        raw="unknown"
    if raw not in ("complete","completed","success"):
        emit(status="OWNED_SESSION_"+raw.upper(),owned_kernel_listed=True);sys.exit(0)
except Exception as e:
    response=getattr(e,"response",None);code=getattr(response,"status_code",None)
    if type(code) is not int:code=getattr(e,"status",None)
    emit(status="OWNED_STATUS_BLOCKED",error_type=type(e).__name__,http_status=code if type(code) is int and 100<=code<=599 else None);sys.exit(0)
def need(ok):
    if not ok:raise ValueError("verification")
stage="pull_exact_version"
try:
    pulled=root/"pull";pulled.mkdir()
    api.kernels_pull(ref,str(pulled),metadata=True,quiet=True)
    stage="source_metadata"
    meta=json.loads((pulled/"kernel-metadata.json").read_text())
    need(meta["id"]==ref.rsplit("/",1)[0] and meta["is_private"] is True and meta["enable_gpu"] is True and meta["enable_internet"] is False)
    need(not any(meta.get(k) for k in ("dataset_sources","competition_sources","kernel_sources","model_sources")))
    code=pathlib.Path(meta["code_file"]);need(code.name==str(code) and code.suffix==".py")
    need(hashlib.sha256((pulled/code).read_bytes()).hexdigest()=="dbbd4ae8428cd0d823029e87969fc844af0706ae4e5212d8c7f21eb8fa30d661")
    verified={"private_verified":True,"internet_disabled_verified":True,"source_verified":True,"version":1}
    stage="session_status"
    session=api.kernels_status(ref)
    raw=str(session.status).lower().split(".")[-1]
    if raw not in ("complete","completed","success","running","queued","pending","error","failed","cancelled","canceled"):
        emit(status="SESSION_STATUS_UNKNOWN",**verified);sys.exit(0)
    if raw not in ("complete","completed","success"):
        emit(status="SESSION_"+raw.upper(),**verified);sys.exit(0)
    out=root/"output";out.mkdir()
    stage="output_readback"
    api.kernels_output(ref,str(out),file_pattern=r"^albumist-t02-score-benchmark\.json$",quiet=True,page_size=20)
    stage="result_validate"
    p=out/"albumist-t02-score-benchmark.json"
    need(p.is_file() and not p.is_symlink() and p.stat().st_size<=8192)
    d=json.loads(p.read_text())
    need(d.get("schema")=="albumist-kaggle-t02-score-benchmark-v1" and d.get("nonce")=="b42d91" and d.get("status")=="BENCHMARK_COMPLETE" and d.get("research_data_used") is False and d.get("real_photos_used") is False)
    need((d.get("images"),d.get("classes"),d.get("dimension"),d.get("seed"),d.get("repeats"))==(4096,512,384,20261211,5))
    n=d.get("gpu_count");need(type(n) is int and 1<=n<=2)
    rows=d.get("results");need(isinstance(rows,list) and len(rows)==n*4)
    def number(x,lo,hi):return type(x) in (float,int) and math.isfinite(x) and lo<=x<=hi
    need(number(d.get("cpu_float64_seconds"),0,300) and type(d.get("stress_pairs")) is int and 0<=d["stress_pairs"]<=4096*512)
    methods={"fp32_dense","fp32_chunk256","fp16_dense","fp16_chunk256"}
    seen=set();safe=[]
    for row in rows:
        i=row.get("device_index");m=row.get("method")
        need(type(i) is int and 0<=i<n and m in methods and (i,m) not in seen);seen.add((i,m))
        need(number(row.get("median_seconds"),0,300) and number(row.get("max_abs_error"),0,4) and number(row.get("mean_abs_error"),0,4) and number(row.get("top5_overlap"),0,1))
        for k,upper in (("sign_mismatches",4096*512),("stress_mismatches",d["stress_pairs"]),("peak_extra_bytes",32*1024**3)):
            need(type(row.get(k)) is int and 0<=row[k]<=upper)
        need(row["stress_mismatches"]<=row["sign_mismatches"])
        safe.append({k:row[k] for k in ("device_index","method","median_seconds","max_abs_error","mean_abs_error","top5_overlap","sign_mismatches","stress_mismatches","peak_extra_bytes")})
    emit(status="T02_SCORE_BENCHMARK_VERIFIED",gpu_execution_verified=True,gpu_count=n,images=4096,classes=512,dimension=384,repeats=5,cpu_float64_seconds=d["cpu_float64_seconds"],stress_pairs=d["stress_pairs"],results=safe,output_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),**verified)
except Exception as e:
    response=getattr(e,"response",None)
    code=getattr(response,"status_code",None)
    if type(code) is not int:code=getattr(e,"status",None)
    emit(status="VERIFICATION_BLOCKED",owned_kernel_listed=True,owned_session_complete=True,error_type=type(e).__name__,stage=stage,http_status=code if type(code) is int and 100<=code<=599 else None)
'''
def main():
    report={"schema":"albumist-kaggle-t02-score-verify-v1","utc":datetime.now(timezone.utc).isoformat(),"new_gpu_jobs_submitted":0,"gpu_execution_verified":False,"research_data_transferred":False}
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
            if p.returncode!=0 or len(lines)!=1 or len(lines[0])>8192 or token in lines[0]:return dict(report,status="READBACK_UNCONFIRMED")
            return dict(report,**json.loads(lines[0]))
    except BaseException as e:return dict(report,status="READBACK_ERROR",error_type=type(e).__name__)
print(json.dumps(main(),sort_keys=True))
