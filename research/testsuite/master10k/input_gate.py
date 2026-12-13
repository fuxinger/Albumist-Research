#!/usr/bin/env python3
"""Fail-closed input gate for the final 10k tournament. No model execution."""
import argparse, hashlib, json, re, sys, zipfile, io, os, concurrent.futures
from pathlib import Path
from collections import Counter
from sample_plan import validate_sample_plan
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES=False
def sha(data): return hashlib.sha256(data).hexdigest()
def need(ok,msg):
    if not ok: raise ValueError(msg)
def available_workers():
    # Bound workers by affinity and cgroup quota when available (CPU Basic may
    # advertise more host cores than allocated). No oversubscription assumption.
    try:n=len(os.sched_getaffinity(0))
    except (AttributeError,OSError):n=os.cpu_count() or 1
    try:
        q,p=Path("/sys/fs/cgroup/cpu.max").read_text().split()
        if q!="max":n=min(n,max(1,int(q)//int(p)))
    except (OSError,ValueError,ZeroDivisionError):pass
    return max(1,min(4,n))
def verify(manifest,root,workers=None):
    rows=manifest["rows"]; seen=set(); ids=set(); groups={}; splits=Counter(); sources=Counter(); kinds=Counter(); zips={}
    workers=available_workers() if workers is None else workers
    need(type(workers) is int and 1<=workers<=4,"invalid worker bound")
    need(manifest.get("schema")=="albumist-master10k-v1","wrong manifest schema")
    need(manifest.get("frozen") is True,"manifest not frozen")
    need(manifest.get("cross_corpus_near_duplicate_review")=="approved","near-duplicate review absent")
    need(manifest.get("independent_group_split_review")=="approved","split review absent")
    def path(s):
        p=(root/s).resolve()
        need(p.is_relative_to(root),"path outside corpus")
        return p
    # Reject structurally invalid input before opening any media. Preserve the
    # existing independent sample-plan/source/group checks and exact byte pins.
    plan=validate_sample_plan(manifest,root)
    def stamp(p):
        s=p.stat();return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    def inspect(job):
        x,p,z,archive_stamp=job
        i=x["id"];h=x["sha256"]
        before=stamp(p)
        if z is not None:
            need(before==archive_stamp,f"{i}: archive changed")
            b=z.read(x["member"])
        else:b=p.read_bytes()
        need(len(b)==x["bytes"] and sha(b)==h,f"{i}: bytes/hash mismatch")
        if x["kind"] not in ("video","pdf"):
            with Image.open(io.BytesIO(b)) as im:im.verify()
            with Image.open(io.BytesIO(b)) as im:im.load()
        need(stamp(p)==before,f"{i}: media changed during validation")
        return i
    try:
        # Validate metadata and construct deterministic jobs before decoding.
        jobs=[]
        for x in rows:
            i=x["id"];h=x["sha256"];kind=x["kind"]
            need(i not in ids and h not in seen and re.fullmatch("[0-9a-f]{64}",h),f"{i}: duplicate or invalid hash")
            need(kind in ("natural_photo","catalog","document_photo","document_scan","screenshot","synthetic","video","pdf"),f"{i}: unknown kind")
            need(x.get("rights_status")=="approved" and x.get("privacy_status")=="approved" and x.get("rights_evidence") and x.get("source"),f"{i}: rights/privacy/provenance missing")
            need(x["split"] in ("dev","validation","holdout"),f"{i}: unknown split")
            need(bool(x["groups"]),f"{i}: missing groups")
            for g in x["groups"]:
                need(bool(g) and groups.setdefault(g,x["split"])==x["split"],f"{i}: group leakage {g}")
            if x.get("archive_path"):
                p=path(x["archive_path"])
                if p not in zips:
                    before=stamp(p)
                    with p.open("rb") as f:archive_sha=hashlib.file_digest(f,"sha256").hexdigest()
                    need(stamp(p)==before,f"{i}: archive changed while hashing")
                    zips[p]=(zipfile.ZipFile(p),archive_sha,before)
                z,archive_sha,before=zips[p]
                need(archive_sha==x["archive_sha256"],f"{i}: archive mismatch")
                jobs.append((x,p,z,before))
            else:jobs.append((x,path(x["path"]),None,None))
            ids.add(i);seen.add(h);kinds[kind]+=1
            if kind=="natural_photo":splits[x["split"]]+=1;sources[x["source"]]+=1
        # Bounded batches avoid unbounded futures/memory. Await in input order,
        # propagate errors, and close every archive only after workers stop.
        if workers==1:
            for job in jobs:inspect(job)
        else:
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
                # Large or non-image media retain serial memory behavior; no
                # arbitrary size-based exclusion. Keep deterministic input order.
                pending=[]
                def flush():
                    if pending:
                        for _ in pool.map(inspect,pending):pass
                        pending.clear()
                for job in jobs:
                    x=job[0]
                    if x["kind"] in ("video","pdf") or x["bytes"]>64*1024**2:
                        flush();inspect(job)
                    else:
                        pending.append(job)
                        if len(pending)>=workers*4:flush()
                flush()
        for p,(z,h,before) in zips.items():need(stamp(p)==before,"archive changed during validation")
        need(all(splits[k]>0 for k in ("dev","validation","holdout")),"missing natural photo split")
        need(len(sources)>=2,"missing source diversity")
        return {"status":"PASS_INPUT_GATE_ONLY",**plan,"kinds":dict(kinds),"natural_splits":dict(splits),"natural_sources":dict(sources),"groups":len(groups),"rows":len(rows),"limitations":"Does not prove rights judgements, near-duplicate decisions, annotation quality, video/PDF decoding, split independence or model performance; independent audits and task gates remain required."}
    finally:
        for z,_,_ in zips.values():z.close()
def main():
    p=argparse.ArgumentParser();p.add_argument("--manifest",type=Path,required=True);p.add_argument("--root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--workers",type=int,choices=(1,2,3,4));p.add_argument("--automated-contract",type=Path);p.add_argument("--automated-contract-sha256");a=p.parse_args()
    if a.out.exists():raise FileExistsError(a.out)
    raw=a.manifest.read_bytes()
    expected="PASS_INPUT_GATE_ONLY"
    try:
        if a.automated_contract is not None or a.automated_contract_sha256 is not None:
            need(a.automated_contract is not None and a.automated_contract_sha256 is not None,"both automated contract arguments required")
            need(a.workers is None,"automated preflight uses serial decoding")
            from automated_input_preflight import verify as verify_automated, STATUS
            expected=STATUS
            result=verify_automated(raw,a.root.resolve(),a.automated_contract.read_bytes(),a.automated_contract_sha256)
        else:result=verify(json.loads(raw),a.root.resolve(),a.workers)
    except Exception as e:result={"status":"BLOCKED","reason":str(e)}
    result["manifest_sha256"]=sha(raw)
    with a.out.open("x") as f:json.dump(result,f,indent=2)
    print(json.dumps(result));return 0 if result["status"]==expected else 2
if __name__=="__main__":sys.exit(main())
