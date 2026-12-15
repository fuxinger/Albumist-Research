#!/usr/bin/env python3
"""Private control queue. Pinned reviewed code only, bounded local execution."""
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import urllib.request
from dulwich import porcelain
import telemetry as t
R=t.R
STATE=R/"private-task-state.json"
JOURNAL_MAX=1024
JOURNAL_BYTES=1048576
DEADLINE=t.DEADLINE
QUEUE="oracle-task-queue.json"
RECEIPT="oracle-task-receipts.json"
PREFIX="research/provider/oci_trial_master_v1/tasks/"
HEX=re.compile(r"[0-9a-f]{40}")
ID=re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
PATH=re.compile(r"research/provider/oci_trial_master_v1/tasks/[a-zA-Z0-9_-]+\.py")
def write(p,x):
    fd,n=tempfile.mkstemp(dir=str(p.parent))
    try:
        with os.fdopen(fd,"w") as f:
            json.dump(x,f,sort_keys=True,indent=2);f.flush();os.fsync(f.fileno())
        os.replace(n,p)
    finally:
        if os.path.exists(n): os.unlink(n)
def read(p,limit=131072):
    if p.is_symlink() or p.stat().st_size>limit: raise ValueError("invalid input")
    return json.loads(p.read_text())
def validate(q):
    if set(q)!={"schema","tasks"} or q["schema"]!="albumist-private-task-v1" or not isinstance(q["tasks"],list) or len(q["tasks"])>32:
        raise ValueError("queue schema")
    seen=set()
    for x in q["tasks"]:
        if set(x)!={"id","commit","blob","path"} or not all(isinstance(v,str) for v in x.values()):
            raise ValueError("task schema")
        if not ID.fullmatch(x["id"]) or x["id"] in seen or not HEX.fullmatch(x["commit"]) or not HEX.fullmatch(x["blob"]) or not PATH.fullmatch(x["path"]):
            raise ValueError("invalid task")
        seen.add(x["id"])
    return q["tasks"]
def download(x):
    url="https://raw.githubusercontent.com/fuxinger/Albumist-Research/"+x["commit"]+"/"+x["path"]
    with urllib.request.urlopen(url,timeout=20) as f:
        if f.geturl()!=url: raise ValueError("unexpected redirect")
        b=f.read(262145)
    if len(b)>262144 or hashlib.sha1(("blob %d"%len(b)).encode()+b"\0"+b).hexdigest()!=x["blob"]:
        raise ValueError("code integrity")
    return b
def main():
    if os.getuid()==0 or dt.datetime.now(dt.timezone.utc)>=DEADLINE: return
    with (R/"private-task.lock").open("a") as lock,(R/"telemetry.lock").open("a") as gitlock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        fcntl.flock(gitlock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        with tempfile.TemporaryDirectory(prefix="private-task-",dir=str(R)) as tmp:
            repo=Path(tmp)/"repo"
            r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
            tasks=validate(read(repo/QUEUE))
            state=read(STATE,JOURNAL_BYTES) if STATE.exists() else {}
            if not isinstance(state,dict) or len(state)>JOURNAL_MAX: raise ValueError("journal")
            # At-most-once: a crash leaves STARTED, never automatically reruns.
            for x in tasks:
                if x["id"] in state: continue
                if len(state)>=JOURNAL_MAX: raise ValueError("journal full")
                b=download(x)
                rec={"status":"STARTED","commit":x["commit"],"blob":x["blob"],"utc":dt.datetime.now(dt.timezone.utc).isoformat()}
                state[x["id"]]=rec;write(STATE,state)
                script=Path(tmp)/"task.py";script.write_bytes(b)
                log=R/("task-"+x["id"]+".log")
                # No credentials on argv; raw stdout/stderr stays local. Limit output size and runtime.
                env={k:os.environ[k] for k in ("HOME","PATH","LANG","LC_ALL") if k in os.environ}
                try:
                    with log.open("wb") as out:
                        with subprocess.Popen(["/usr/bin/timeout","--kill-after=5","180",sys.executable,str(script)],cwd=str(R),env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT) as p:
                            remaining=1024*1024
                            for chunk in iter(lambda:p.stdout.read(65536),b""):
                                out.write(chunk[:remaining]);remaining=max(0,remaining-len(chunk))
                            p.wait(timeout=10)
                    rec.update(status="SUCCEEDED" if p.returncode==0 else "FAILED",exit_code=p.returncode)
                except subprocess.TimeoutExpired:
                    rec.update(status="TIMED_OUT")
                except OSError:
                    rec.update(status="FAILED",error="local_execution")
                rec["finished_utc"]=dt.datetime.now(dt.timezone.utc).isoformat()
                write(STATE,state)
                break
            # Only structured receipt leaves host, no raw command output or credentials.
            target=repo/RECEIPT
            payload=json.dumps({"schema":"albumist-private-receipts-v1","tasks":state},sort_keys=True,indent=2)+"\n"
            if target.is_symlink(): raise ValueError("unsafe receipt")
            if target.exists() and target.read_text()==payload: return
            target.write_text(payload)
            porcelain.add(str(repo),paths=[str(target)])
            ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
            commit=porcelain.commit(str(repo),message=b"Private task execution receipt",author=ident,committer=ident)
            porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+t.BRANCH],ssh_command=t.SSH)
            from dulwich.client import get_transport_and_path
            client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
            if client.get_refs(path).get(t.BRANCH)!=commit: raise RuntimeError("push receipt")
if __name__=="__main__":
    try: main()
    except Exception as e:
        print("PRIVATE_TASK_BLOCKED",type(e).__name__,file=sys.stderr);sys.exit(75)
