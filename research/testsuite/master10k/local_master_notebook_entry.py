from pathlib import Path
import sys, json, hashlib, tempfile, threading, time
p=Path.cwd();src=p/"albumist_30k_pipeline_v1"
pins={"local_master_30k.py":"2285e9f01a8ac3572789f1addc53c7399f41f5f2","pipeline_30k.py":"7ad5f9d931a5d3949bb14b25310418c77efabba1","audit_30k_snapshot.py":"e0add9f3f600956d1d815653c598bbefb24c066f","acquire_30k_commons_parallel.py":"02b27ae4c53e2ddd0537d8d964fb51937b87b9d2","replacement_incremental_audit.py":"cfbd8a7e044d4a634f5e22c06ffb39185e69e118"}
for name,expected in pins.items():
    raw=(src/name).read_bytes()
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\x00"+raw).hexdigest()==expected,name
sys.path.insert(0,str(src))
import pipeline_30k as pipe
import audit_30k_snapshot as audit
checks={}
with tempfile.TemporaryDirectory() as t:
    q=Path(t);j=q/"rows";s=q/"summary"
    raw=b'{"id":1}\n';j.write_bytes(raw)
    s.write_text(json.dumps({"status":"CANDIDATE_ACQUISITION_ONLY","model_tests_authorized":False,"journal_sha256":pipe.sha(raw),"physical_unique_jpeg_candidates":1,"halt_reason":None}))
    frozen,meta=pipe.capture(j,s)
    checks["terminal_snapshot_pinned"]=frozen==raw
    j.write_bytes(raw+b'{"id":2}\n')
    checks["append_allowed"]=audit.journal_prefix_matches(j,frozen)
    try:pipe.capture(j,s)
    except ValueError:checks["stale_terminal_receipt_rejected"]=True
    else:checks["stale_terminal_receipt_rejected"]=False
    j.write_bytes(b'{"id":9}\n')
    checks["rewritten_prefix_rejected"]=not audit.journal_prefix_matches(j,frozen)
    j.write_bytes(b"")
    checks["truncated_prefix_rejected"]=not audit.journal_prefix_matches(j,frozen)
    j.write_bytes(raw);m=json.loads(s.read_text());m["halt_reason"]="source_refusal_or_throttle";s.write_text(json.dumps(m))
    try:pipe.capture(j,s)
    except ValueError:checks["prior_source_refusal_blocks"]=True
    else:checks["prior_source_refusal_blocks"]=False
a=threading.Event();b=threading.Event()
def x():
    a.set();assert b.wait(2);return "download"
def y():
    b.set();assert a.wait(2);return "audit"
v,w,overlap=pipe.execute_pair(x,y)
checks["two_tasks_overlapped"]=v["ok"] and w["ok"] and overlap>0
def bad():raise ValueError("fixture failure")
v,w,_=pipe.execute_pair(bad,lambda:"independent")
checks["error_reported_other_task_preserved"]=not v["ok"] and w["ok"] and w["value"]=="independent"
assert all(checks.values()),checks
print(json.dumps({"scope":"new snapshot/pipeline controls only","passed":sum(checks.values()),"checks":checks}),flush=True)
import local_master_30k as master
result=master.run(p,3)
assert result["cycles"] and all("receipt_sha256" in c for c in result["cycles"]),result
