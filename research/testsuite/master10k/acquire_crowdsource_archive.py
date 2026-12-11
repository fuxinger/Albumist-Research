#!/usr/bin/env python3
"""Resume official Google Crowdsource archive download. Quarantine only; no admission."""
import argparse,fcntl,hashlib,json,os,re,shutil,time,urllib.request,urllib.error
from pathlib import Path
HOST="storage.googleapis.com"
BASE="https://"+HOST+"/open-images-extended/"
OBJECT="extended-crowdsourced-images-0.tar.gz"
IDS="extended-crowdsourced-image-ids.csv"
LABELS="extended-crowdsourced-image-labels.csv"
CHUNK=16*1024**2
BUDGET=2*1024**3
SECONDS=480
MIN_FREE=2*1024**3
CHECKPOINT_HEADROOM=1024**2
UA="AlbumistResearch/1.0 (public dataset archive provenance; https://github.com/fuxinger/Albumist-Research)"
def need(ok,msg):
    if not ok: raise ValueError(msg)
def atomic(p,x):
    t=p.with_suffix(".tmp")
    with t.open("w") as f:
        json.dump(x,f,sort_keys=True);f.flush();os.fsync(f.fileno())
    os.replace(t,p)
def request(name,method="GET",headers=None):
    need(name in (OBJECT,IDS,LABELS),"unapproved object")
    q=urllib.request.Request(BASE+name,method=method,headers={"User-Agent":UA,"Accept-Encoding":"identity",**(headers or {})})
    return urllib.request.urlopen(q,timeout=30)
def identity(name):
    with request(name,"HEAD") as q:
        need(q.geturl()==BASE+name,"unexpected redirect")
        n=int(q.headers["Content-Length"])
        g=q.headers.get("x-goog-generation")
        etag=q.headers.get("ETag")
        need(n>0 and n<=20*1024**3 and g and etag,"unverified object identity")
        return {"object":name,"size":n,"generation":g,"etag":etag,"publisher_hash":q.headers.get("x-goog-hash")}
def range_bytes(info,start,end):
    with request(info["object"],headers={"Range":f"bytes={start}-{end}","If-Match":info["etag"],"x-goog-if-generation-match":info["generation"]}) as q:
        need(q.geturl()==BASE+info["object"] and q.status==206,"range request not honored")
        need(q.headers.get("Content-Range")==f"bytes {start}-{end}/{info['size']}","content range mismatch")
        need(q.headers.get("ETag")==info["etag"] and q.headers.get("x-goog-generation")==info["generation"],"archive changed")
        raw=q.read(end-start+2)
        need(len(raw)==end-start+1,"short or oversized range")
        return raw
def run(root,budget=BUDGET,seconds=SECONDS,min_free=None):
    if min_free is None:min_free=MIN_FREE
    need(type(min_free) is int and min_free>=MIN_FREE,"invalid free-space reserve")
    need(0<budget<=BUDGET and 0<seconds<=SECONDS,"budget invalid")
    out=root.resolve()/"master30k_crowdsource_bulk";out.mkdir(exist_ok=True)
    with (out/"writer.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        start=time.monotonic();state=out/"state.json";part=out/(OBJECT+".part")
        info=identity(OBJECT)
        meta=[identity(IDS),identity(LABELS)]
        if state.exists():
            s=json.loads(state.read_text())
            need(s["identity"]==info and s["metadata_objects"]==meta,"publisher objects changed; no retry")
        else:
            need(not part.exists(),"untracked partial archive")
            s={"identity":info,"metadata_objects":meta,"chunks":[],"committed_bytes":0}
            atomic(state,s)
        n=s["committed_bytes"]
        need(type(n) is int and 0<=n<=info["size"],"invalid checkpoint")
        need(part.exists() or n==0,"missing partial archive")
        with part.open("r+b" if part.exists() else "w+b") as f:
            need(f.seek(0,2)>=n,"truncated committed archive")
            if f.tell()>n:f.truncate(n)
            pos=0
            for c in s["chunks"]:
                need(c["start"]==pos and 0<c["bytes"]<=CHUNK,"checkpoint discontinuity")
                f.seek(pos);b=f.read(c["bytes"])
                need(len(b)==c["bytes"] and hashlib.sha256(b).hexdigest()==c["sha256"],"checkpoint hash mismatch")
                pos+=len(b)
            need(pos==n,"checkpoint coverage mismatch")
            added=0
            while n<info["size"] and added<budget and time.monotonic()-start<seconds:
                size=min(CHUNK,info["size"]-n,budget-added)
                need(shutil.disk_usage(out).free>=min_free+size+CHECKPOINT_HEADROOM,"free-space floor")
                raw=range_bytes(info,n,n+size-1)
                need(shutil.disk_usage(out).free>=min_free+size+CHECKPOINT_HEADROOM,"free-space floor after fetch")
                if n==0:need(raw[:2]==b"\x1f\x8b","not gzip")
                f.seek(n);f.write(raw);f.flush();os.fsync(f.fileno())
                s["chunks"].append({"start":n,"bytes":size,"sha256":hashlib.sha256(raw).hexdigest()})
                n+=size;added+=size;s["committed_bytes"]=n;atomic(state,s)
            digest=None
            if n==info["size"]:
                f.seek(0);h=hashlib.sha256()
                for b in iter(lambda:f.read(CHUNK),b""):h.update(b)
                digest=h.hexdigest()
        result={"status":"ARCHIVE_BYTES_COMPLETE_NOT_ADMITTED" if digest else "PARTIAL_RESUMABLE_ARCHIVE","archive_identity":info,"metadata_objects":meta,"committed_bytes":n,"new_bytes":added,"archive_sha256":digest,"elapsed_seconds":round(time.monotonic()-start,3),"admitted_images":0,"model_tests_authorized":False,"additional_cost_allowed":False}
        atomic(out/"summary.json",result);print(json.dumps(result,sort_keys=True),flush=True)
        return result
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,default=Path.cwd());p.add_argument("--budget",type=int,default=BUDGET);p.add_argument("--seconds",type=int,default=SECONDS);p.add_argument("--min-free",type=int,default=MIN_FREE);a=p.parse_args()
    run(a.root,a.budget,a.seconds,a.min_free)
