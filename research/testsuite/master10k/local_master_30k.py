#!/usr/bin/env python3
"""Bounded local master; one approved Basic run, no remote calls or model admission."""
import argparse,fcntl,hashlib,json,os,sqlite3,subprocess,sys,time
from pathlib import Path
from pipeline_30k import capture,need
MAX_CYCLES=3
CYCLE_SECONDS=720
def sha(b):return hashlib.sha256(b).hexdigest()
def evidence(root):
    raw,s=capture(root/"master30k_commons/rows.jsonl",root/"master30k_commons/summary.json")
    out=root/"master30k_incremental_audit";q=out/"summary.json"
    a=json.loads(q.read_text()) if q.exists() else {"screened_total":0,"checkpoint_chain_sha256":"0"*64}
    n=a["screened_total"];chain=a["checkpoint_chain_sha256"]
    need(type(n) is int and 0<=n<=s["physical_unique_jpeg_candidates"],"audit count")
    chunks=sorted(out.glob("chunk_*.json"))
    need((sha(chunks[-1].read_bytes()) if chunks else "0"*64)==chain,"audit chain tip mismatch")
    if chunks:need(json.loads(chunks[-1].read_text())["end"]==n,"audit tip coverage")
    return {"journal":s["journal_sha256"],"rows":s["physical_unique_jpeg_candidates"],"screened":n,"chain":chain}
def key(e):
    return sha(json.dumps(e,sort_keys=True,separators=(",",":")).encode())
def open_db(path):
    d=sqlite3.connect(path)
    d.execute("PRAGMA synchronous=FULL")
    d.execute("CREATE TABLE IF NOT EXISTS jobs (revision TEXT PRIMARY KEY, input TEXT NOT NULL, status TEXT NOT NULL, receipt TEXT, error TEXT)")
    d.commit();return d
def claim(d,e):
    rev=key(e)
    with d:
        need(not d.execute("SELECT 1 FROM jobs WHERE status='running'").fetchone(),"unreconciled prior task")
        need(not d.execute("SELECT 1 FROM jobs WHERE revision=?",(rev,)).fetchone(),"revision already attempted")
        d.execute("INSERT INTO jobs VALUES (?,?, 'running',NULL,NULL)",(rev,json.dumps(e,sort_keys=True)))
    return rev
def finish(d,rev,status,receipt=None,error=None):
    need(status in ("success","blocked"),"invalid terminal state")
    with d:
        c=d.execute("UPDATE jobs SET status=?,receipt=?,error=? WHERE revision=? AND status='running'",(status,receipt,error,rev))
        need(c.rowcount==1,"missing live task")
def validate_result(root,before):
    q=root/"master30k_pipeline/summary.json";raw=q.read_bytes();s=json.loads(raw)
    need(s["status"]=="COMPLETE_WORKSTREAMS" and s["prefix_intact"] is True and s["model_tests_authorized"] is False,"workstream incomplete")
    need(s["initial_journal_sha256"]==before["journal"] and s["initial_rows"]==before["rows"],"stale pipeline receipt")
    d=s["acquisition"]["value"];a=s["audit"]["value"]
    need(a["previously_screened"]==before["screened"] and a["journal_sha256"]==before["journal"],"audit receipt wrong revision")
    need(a["screened_total"]>=before["screened"] and d["physical_unique_jpeg_candidates"]==before["rows"]+d["added"],"nonmonotonic progress")
    if d["halt_reason"]:return sha(raw),False,"source halt: "+str(d["halt_reason"])
    after=evidence(root)
    need(after["journal"]==d["journal_sha256"] and after["screened"]==a["screened_total"] and after["chain"]==a["checkpoint_chain_sha256"],"persisted result mismatch")
    changed=after["rows"]>before["rows"] or after["screened"]>before["screened"]
    return sha(raw),changed,None if changed else "no new work"
def run(root,cycles):
    need(1<=cycles<=MAX_CYCLES,"cycle limit")
    root=root.resolve();out=root/"master30k_local_master";out.mkdir(exist_ok=True)
    records=[]
    with (out/"writer.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        d=open_db(out/"queue.sqlite")
        try:
            need(not d.execute("SELECT 1 FROM jobs WHERE status='running'").fetchone(),"interrupted job requires receipt reconciliation")
            for _ in range(cycles):
                before=evidence(root);rev=claim(d,before)
                try:
                    p=subprocess.run([sys.executable,str(Path(__file__).with_name("pipeline_30k.py"))],cwd=root,timeout=CYCLE_SECONDS,pass_fds=(lock.fileno(),))
                    need(p.returncode==0,"pipeline exit "+str(p.returncode))
                    digest,progress,reason=validate_result(root,before)
                    # Preserve the complete exact receipt before any later cycle can replace it.
                    raw=(root/"master30k_pipeline/summary.json").read_bytes()
                    need(sha(raw)==digest,"receipt changed")
                    with (out/(rev+".json")).open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
                    finish(d,rev,"success",digest,reason)
                    records.append({"revision":rev,"receipt_sha256":digest,"progress":progress,"stop":reason})
                    if not progress:break
                except Exception as exc:
                    finish(d,rev,"blocked",error=str(exc)[:300])
                    records.append({"revision":rev,"stop":str(exc)[:300],"progress":False})
                    break
        finally:d.close()
    result={"scope":"bounded local queue, data and audit only","cycles":records,"model_tests_authorized":False,"additional_cost_allowed":False}
    print(json.dumps(result,sort_keys=True),flush=True);return result
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--cycles",type=int,default=3);a=p.parse_args()
    run(Path.cwd(),a.cycles)
