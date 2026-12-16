"""Read-only reconciliation of exact generated-retrieval Kaggle pilot. Never submits."""
import os,sys,json,subprocess,tempfile,pathlib,re
from datetime import datetime,timezone
CHILD=r'''import json,re,sys,pathlib,hashlib,math
from kaggle import api
root=pathlib.Path(sys.argv[1])
def emit(**d):print("ALBUMIST_RECEIPT "+json.dumps(d,sort_keys=True,allow_nan=False))
def need(ok):
    if not ok:raise ValueError("verification")
stage="inventory"
try:
    owner=api.get_config_value("username")
    need(isinstance(owner,str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,64}",owner))
    requested=owner+"/albumist-retrieval-stress-20261216-r2"
    listing=api.kernels_list_with_response(mine=True,page_size=100)
    matches=[str(getattr(k,"ref","")) for k in (listing.kernels or []) if str(getattr(k,"ref","")).lower()==requested.lower()]
    if listing.next_page_token or len(matches)!=1:
        emit(status="INVENTORY_UNCONFIRMED",exact_owned_matches=len(matches));sys.exit(0)
    ref=matches[0]+"/1"
    stage="pull_exact_version"
    pulled=root/"pull";pulled.mkdir()
    api.kernels_pull(ref,str(pulled),metadata=True,quiet=True)
    stage="metadata"
    meta=json.loads((pulled/"kernel-metadata.json").read_text())
    need(meta["id"]==ref.rsplit("/",1)[0] and meta["is_private"] is True and meta["enable_gpu"] is True and meta["enable_internet"] is True)
    need(not any(meta.get(k) for k in ("dataset_sources","competition_sources","kernel_sources","model_sources")))
    code=pathlib.Path(meta["code_file"]);need(code.name==str(code) and code.suffix==".py")
    need(hashlib.sha256((pulled/code).read_bytes()).hexdigest()=="bbe093390638b0f0dda8a9946ce102544e67d5e1c8d1bc12d81e6cc55861310c")
    verified=dict(private_verified=True,source_verified=True,internet_for_public_weights=True,version=1)
    stage="session_status"
    session=api.kernels_status(ref)
    raw=str(session.status).lower().split(".")[-1]
    if raw not in ("complete","completed","success","running","queued","pending","error","failed","cancelled","canceled"):
        emit(status="SESSION_STATUS_UNKNOWN",**verified);sys.exit(0)
    if raw not in ("complete","completed","success"):
        emit(status="SESSION_"+raw.upper(),**verified);sys.exit(0)
    stage="output_readback"
    out=root/"output";out.mkdir()
    api.kernels_output(ref,str(out),file_pattern=r"^albumist-retrieval-stress\.json$",quiet=True,page_size=20)
    p=out/"albumist-retrieval-stress.json"
    need(p.is_file() and not p.is_symlink() and p.stat().st_size<=262144)
    stage="result_validate"
    d=json.loads(p.read_text())
    need(d["schema"]=="albumist-generated-retrieval-stress-v2" and d["nonce"]=="r2stress1612" and d["status"] in ("COMPLETE","PARTIAL"))
    need(d["real_photos"] is False and d["private_data"] is False and (d["images"],d["queries"],d["gallery"])==(160,128,32) and d['slices']==['rotate_exposure','crop_gray','jpeg_blur','occlusion_shift'])
    need(d["gpu"]=="T4" and type(d["gpu_count"]) is int and 1<=d["gpu_count"]<=2)
    labels=[i for i in range(32) for _ in range(4)]
    need(d["labels"]==labels)
    hashes=d["fixture_sha256"];need(len(hashes)==160 and len(set(hashes))==160 and all(re.fullmatch(r"[0-9a-f]{64}",h) for h in hashes))
    pins={"dinov2":("ed25f3a31f01632728cabb09d1542f84ab7b0056","ae1e99fcefd534ed978cdeb8326f08030c96e28b7a81ffcbc98a857c84d14be1"),"siglip2":("0ad8c6e0ff16615356a08a1ad8c8bbc8930c434e","612923381c76ec5a9bed335d1c48827e3f2e506ac31b044b63b2031fadee6a0b")}
    need(set(d["models"])==set(pins))
    def number(x,lo,hi):return type(x) in (float,int) and math.isfinite(x) and lo<=x<=hi
    expected={"dhash","phash","histogram","hog","pixel_corr","classical_fusion"}; models={}
    for name,(rev,sha) in pins.items():
        row=d["models"][name]
        if row["status"]=="complete":
            need(row["revision"]==rev and row["manifest"]["model.safetensors"]["sha256"]==sha and row["manifest"]["model.safetensors"]["upstream_lfs_sha256"]==sha)
            need(set(row["manifest"])=={"README.md","config.json","preprocessor_config.json","model.safetensors"})
            need(len(row["forward_seconds"])==20 and all(number(v,0,1050) for v in row["forward_seconds"]))
            need(number(row["download_seconds"],0,1050) and number(row["load_seconds"],0,1050))
            need(type(row["feature_dim"]) is int and 1<=row["feature_dim"]<=10000)
            need(number(row["peak_cuda_bytes"],0,32*1024**3))
            expected.add(name);models[name]={k:row[k] for k in ("status","revision","download_seconds","load_seconds","forward_seconds","feature_dim","peak_cuda_bytes")}
        else:
            need(row["status"]=="blocked" and row["stage"] in ("download","load","inference") and re.fullmatch(r"[A-Za-z0-9_]{1,80}",row["error_type"]))
            models[name]={k:row[k] for k in ("status","stage","error_type")}
    full={"dinov2","siglip2"}<=expected
    need(full==(d["status"]=="COMPLETE"))
    if full:expected|={"neural_fusion","hybrid"}
    need(set(d["arms"])==expected)
    results={};controls=0
    for name,row in d["arms"].items():
        ranks=row["ranks"];need(len(ranks)==128)
        pos=[];shape=0
        for label,ranking in zip(labels,ranks):
            need(len(ranking)==32 and all(type(x) is int for x in ranking) and sorted(ranking)==list(range(32)));controls+=1
            pos.append(ranking.index(label)+1);shape+=int(ranking[0]//8==label//8)
        counts={"identity_top1":sum(x==1 for x in pos),"identity_top5":sum(x<=5 for x in pos),"shape_top1":shape,"slice_top1":[sum(x==1 for x in pos[k::4]) for k in range(4)]}
        for k,v in counts.items():need(row[k]==v);controls+=1
        mrr=sum(1/x for x in pos)/128;need(abs(row["mrr"]-mrr)<1e-12);controls+=1
        results[name]=dict(counts,mrr=mrr,identity_group_hits=[sum(x==1 for x in pos[k:k+4]) for k in range(0,128,4)])
    # Paired conditional descriptive interval, resample 16 shape/hue pairs of two identities.
    import random
    base_hits=results["hog"]["identity_group_hits"]; paired={}
    for name,row in results.items():
        hits=row["identity_group_hits"]
        diffs=[sum(hits[i:i+2])-sum(base_hits[i:i+2]) for i in range(0,32,2)]
        rng=random.Random(20261216)
        draws=sorted(sum(diffs[rng.randrange(16)] for _ in range(16))/128 for _ in range(4000))
        paired[name]=dict(delta_top1=sum(diffs)/128,conditional_bootstrap_95=[draws[100],draws[3899]],blocks=16)
    emit(status="RETRIEVAL_VERIFIED" if full else "RETRIEVAL_PARTIAL_VERIFIED",gpu_execution_verified=True,model_comparison_complete=full,models=models,arms=results,paired_vs_hog=paired,controls=controls,output_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),**verified)
except Exception as e:
    response=getattr(e,"response",None);code=getattr(response,"status_code",None)
    emit(status="VERIFICATION_BLOCKED",error_type=type(e).__name__,stage=stage,http_status=code if type(code) is int and 100<=code<=599 else None)
'''
def main():
    report={"schema":"albumist-kaggle-retrieval-stress-verify-v2","utc":datetime.now(timezone.utc).isoformat(),"new_gpu_jobs_submitted":0,"gpu_execution_verified":False,"research_data_transferred":False}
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
            if p.returncode!=0 or len(lines)!=1 or len(lines[0])>32768 or token in lines[0]:return dict(report,status="READBACK_UNCONFIRMED")
            return dict(report,**json.loads(lines[0]))
    except BaseException as e:return dict(report,status="READBACK_ERROR",error_type=type(e).__name__)
print(json.dumps(main(),sort_keys=True))
