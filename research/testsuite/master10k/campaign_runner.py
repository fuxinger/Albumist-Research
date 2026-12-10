#!/usr/bin/env python3
"""Local fail-closed campaign runner. No network, paid action or product writes by design.
Only trusted research adapters from a reviewed pinned registry may be executed.
"""
import argparse,fcntl,hashlib,json,os,signal,subprocess,sys,time,uuid
from pathlib import Path
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(x,msg):
    if not x:raise ValueError(msg)
def atomic(p,x):
    t=p.with_name(p.name+"."+uuid.uuid4().hex+".tmp")
    with t.open("w") as f:json.dump(x,f,indent=2,sort_keys=True);f.flush();os.fsync(f.fileno())
    os.replace(t,p)
def contained(root,name):
    p=(root/name).resolve();need(p.is_relative_to(root),"path escape");return p
def order(stages):
    by={x["id"]:x for x in stages}
    need(len(by)==len(stages),"duplicate stage")
    done=set();active=set();result=[]
    def visit(k):
        need(k in by,"unknown dependency "+k);need(k not in active,"dependency cycle")
        if k in done:return
        active.add(k)
        for d in by[k].get("depends",[]):visit(d)
        active.remove(k);done.add(k);result.append(by[k])
    for k in by:visit(k)
    return result
def run(registry,root,out,budget):
    root=root.resolve();out=out.resolve();out.mkdir(parents=True,exist_ok=True)
    need(not out.is_relative_to(root),"output must be separate from source/input root")
    lock=(out/"writer.lock").open("a");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    try:return _run(registry,root,out,budget)
    finally:lock.close()
def _run(registry,root,out,budget):
    need(registry["schema"]=="albumist-campaign-v1","wrong schema")
    need(registry["scope"]=="approved-public-research-only","wrong scope")
    need(registry.get("frozen") is True,"registry not frozen")
    ordered=order(registry["stages"]);by={x["id"]:x for x in ordered}
    for x in ordered:
        need(x["id"].replace("-","").replace("_","").isalnum(),"invalid stage id")
        need(x["kind"] in ("manual","command"),"invalid stage kind")
        if x["kind"]=="command":
            need(x.get("reviewed") is True,"unreviewed adapter")
            need(1<=x["timeout"]<=1800,"invalid timeout")
            need(x["script"] in x["inputs"],"adapter must be pinned")
            need(x.get("report_status"),"missing report success contract")
            need(isinstance(x.get("args"),list) and all(isinstance(a,str) for a in x["args"]),"invalid args")
    identity=hashlib.sha256(json.dumps(registry,sort_keys=True).encode()).hexdigest()
    sf=out/"state.json"
    if sf.exists():
        state=json.loads(sf.read_text());need(state["registry_sha256"]==identity,"registry changed; new output directory required")
    else:state={"registry_sha256":identity,"stages":{},"scope":"orchestration only; not scientific acceptance"}
    records=state["stages"];start=time.monotonic()
    def save():atomic(sf,state)
    def valid(k):
        row=records.get(k,{})
        if row.get("status")!="COMPLETE":return False
        for d in by[k].get("depends",[]):
            if not valid(d):return False
        for f,h in row.get("evidence",{}).items():
            p=contained(out,f)
            if not p.is_file() or digest(p)!=h:return False
        for f,h in by[k].get("inputs",{}).items():
            p=contained(root,f)
            if not p.is_file() or digest(p)!=h:return False
        return bool(row.get("evidence"))
    for s in ordered:
        k=s["id"];prev=records.get(k,{})
        if valid(k):continue
        attempt=prev.get("attempt",0)
        if any(not valid(d) for d in s.get("depends",[])):
            records[k]={"status":"BLOCKED_DEPENDENCY","attempt":attempt,"reason":"uncompleted prerequisite"};save();continue
        if s["kind"]=="manual":
            # Never auto-approve a human/native/rights gate.
            records[k]={"status":"BLOCKED_MANUAL","attempt":attempt,"reason":s["reason"]};save();continue
        bad=[]
        for f,h in s["inputs"].items():
            p=contained(root,f)
            if not p.is_file() or digest(p)!=h:bad.append(f)
        if bad:
            records[k]={"status":"BLOCKED_INPUT","attempt":attempt,"reason":"missing or mismatched pinned inputs","inputs":bad};save();continue
        if prev.get("status") in ("FAILED","TIMED_OUT"):
            # No infinite retry of deterministic errors. Independent arms still execute.
            records[k]=prev;continue
        remaining=budget-(time.monotonic()-start)
        if remaining<1:
            records[k]={"status":"PENDING_BUDGET","attempt":attempt};save();continue
        attempt+=1;work=out/k;work.mkdir(exist_ok=True)
        report=work/("report-"+str(attempt)+".json");log=work/("attempt-"+str(attempt)+".log")
        need(not report.exists() and not log.exists(),"attempt collision")
        args=[a.replace("@ROOT@",str(root)).replace("@WORK@",str(work)).replace("@REPORT@",str(report)).replace("@OUT@",str(out)) for a in s["args"]]
        cmd=[sys.executable,str(contained(root,s["script"])),*args]
        records[k]={"status":"RUNNING","attempt":attempt,"log":str(log.relative_to(out))};save()
        timed=False
        env={k:v for k,v in os.environ.items() if not any(z in k.upper() for z in ("TOKEN","SECRET","PASSWORD","API_KEY","CREDENTIAL"))}
        env.pop("PYTHONPATH",None);env.pop("PYTHONOPTIMIZE",None)
        env.update({"HF_HUB_OFFLINE":"1","TRANSFORMERS_OFFLINE":"1","HF_HUB_DISABLE_TELEMETRY":"1"})
        with log.open("x") as f:
            p=subprocess.Popen(cmd,cwd=root,env=env,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
            try:rc=p.wait(timeout=min(s["timeout"],remaining))
            except subprocess.TimeoutExpired:
                timed=True;os.killpg(p.pid,signal.SIGKILL);rc=p.wait()
        row={"attempt":attempt,"returncode":rc,"log":str(log.relative_to(out))}
        if timed:row.update(status="TIMED_OUT",reason="bounded process timeout")
        elif rc==75:row.update(status="RESUMABLE",reason="adapter reported incomplete phase")
        elif rc!=0:row.update(status="FAILED",reason="nonzero adapter exit")
        elif not report.is_file():row.update(status="FAILED",reason="missing fresh report")
        else:
            try:
                result=json.loads(report.read_text())
                need(result.get("status")==s["report_status"],"unexpected success status")
                need(result.get("complete") is True,"report incomplete")
                evidence={str(report.relative_to(out)):digest(report)}
                for path,h in result.get("artifacts",{}).items():
                    f=contained(out,path);need(f.is_file() and digest(f)==h,"artifact mismatch");evidence[path]=h
                row.update(status="COMPLETE",evidence=evidence)
            except Exception as e:row.update(status="FAILED",reason=str(e))
        records[k]=row;save()
    state["complete"]=all(valid(x["id"]) for x in ordered)
    state["counts"]={k:sum(x["status"]==k for x in records.values()) for k in sorted({x["status"] for x in records.values()})}
    save();return state
def main():
    p=argparse.ArgumentParser();p.add_argument("--registry",type=Path,required=True);p.add_argument("--root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--budget",type=int,default=650);a=p.parse_args()
    need(1<=a.budget<=1800,"invalid campaign budget")
    s=run(json.loads(a.registry.read_text()),a.root,a.out,a.budget);print(json.dumps({"complete":s["complete"],"counts":s["counts"]}));return 0 if s["complete"] else 75
if __name__=="__main__":sys.exit(main())
