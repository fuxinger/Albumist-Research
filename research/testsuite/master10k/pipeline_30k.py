#!/usr/bin/env python3
"""One Basic job, two isolated workstreams: append-only acquisition and pinned-prefix audit."""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):os.environ[k]="1"
import fcntl, hashlib, json, time, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def capture(journal,summary):
    raw=journal.read_bytes();s=json.loads(summary.read_text())
    need(s["status"]=="CANDIDATE_ACQUISITION_ONLY" and s["model_tests_authorized"] is False,"candidate journal only")
    need(not s.get("halt_reason"),"prior source halted; review before resuming")
    need(sha(raw)==s["journal_sha256"],"terminal snapshot digest mismatch")
    lines=raw.splitlines(keepends=True)
    need(len(lines)==s["physical_unique_jpeg_candidates"] and all(l.endswith(b"\n") for l in lines),"terminal snapshot row coverage")
    return raw,s
def execute_pair(acquire,audit):
    barrier=threading.Barrier(2)
    def invoke(fn):
        barrier.wait(timeout=10)
        t=time.monotonic()
        try:return {"ok":True,"value":fn(),"start":t,"end":time.monotonic()}
        except Exception as e:return {"ok":False,"error":type(e).__name__+": "+str(e)[:250],"start":t,"end":time.monotonic()}
    with ThreadPoolExecutor(max_workers=2,thread_name_prefix="albumist-pipeline") as ex:
        a=ex.submit(invoke,acquire);b=ex.submit(invoke,audit)
        x,y=a.result(),b.result()
    overlap=max(0.,min(x["end"],y["end"])-max(x["start"],y["start"]))
    return x,y,overlap
def run(root):
    # Imports delayed so preflight controls require no actual images or network.
    import acquire_30k_commons_parallel as data
    import audit_30k_snapshot as audit
    root=root.resolve();need(data.ROOT.resolve()==root,"acquisition root mismatch")
    out=root/"master30k_pipeline";out.mkdir(exist_ok=True)
    journal=root/"master30k_commons/rows.jsonl";summary=root/"master30k_commons/summary.json"
    with (out/"writer.lock").open("a") as p,(journal.parent/"writer.lock").open("a") as d:
        fcntl.flock(p,fcntl.LOCK_EX|fcntl.LOCK_NB)
        fcntl.flock(d,fcntl.LOCK_EX|fcntl.LOCK_NB)
        raw,prior=capture(journal,summary)
        def download():
            data.main() # existing bounded workers, pacing and persistent dedup
            s=json.loads(summary.read_text())
            need(sha(journal.read_bytes())==s["journal_sha256"],"acquisition receipt mismatch")
            need(audit.journal_prefix_matches(journal,raw),"acquisition rewrote prefix")
            need(s["physical_unique_jpeg_candidates"]==prior["physical_unique_jpeg_candidates"]+s["added"],"acquisition count mismatch")
            return {k:s[k] for k in ("added","physical_unique_jpeg_candidates","journal_sha256","halt_reason","bytes","download_workers")}
        def screen():
            s=audit.run(root,prior["journal_sha256"],prior["physical_unique_jpeg_candidates"],256,snapshot=raw)
            need(s["journal_sha256"]==prior["journal_sha256"] and s["model_tests_authorized"] is False,"audit receipt mismatch")
            return s
        a,b,overlap=execute_pair(download,screen)
        prefix_ok=audit.journal_prefix_matches(journal,raw)
        result={"scope":"actual acquisition and incremental snapshot audit; no model tests or admission","status":"COMPLETE_WORKSTREAMS" if a["ok"] and b["ok"] and prefix_ok else "PARTIAL_OR_ERROR","initial_rows":prior["physical_unique_jpeg_candidates"],"initial_journal_sha256":prior["journal_sha256"],"prefix_intact":prefix_ok,"overlap_seconds":round(overlap,3),"acquisition":a,"audit":b,"model_tests_authorized":False,"additional_cost_allowed":False}
        audit.atomic(out/"summary.json",result);print(json.dumps(result,sort_keys=True),flush=True)
        return result
if __name__=="__main__":
    result=run(Path.cwd())
    if result["status"]!="COMPLETE_WORKSTREAMS":raise SystemExit(75)
