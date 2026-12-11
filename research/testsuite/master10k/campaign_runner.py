#!/usr/bin/env python3
"""Local fail-closed campaign runner. No network, paid action or product writes by design.
Only trusted research adapters from a reviewed pinned registry may be executed.
"""
import argparse,fcntl,hashlib,json,os,signal,subprocess,sys,time,uuid,heapq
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
    # Stable iterative DFS, identical dependency-first order without recursion depth limits.
    for k in by:
        stack=[(k,False)]
        while stack:
            name,leave=stack.pop()
            need(name in by,"unknown dependency "+name)
            if leave:
                active.remove(name);done.add(name);result.append(by[name]);continue
            if name in done:continue
            need(name not in active,"dependency cycle")
            active.add(name);stack.append((name,True))
            stack.extend((d,False) for d in reversed(by[name].get("depends",[])))
    return result

def fair_order(ordered,records):
    """Dependency-first, prioritize stages with fewer prior attempts.
    A resumed long feature arm cannot repeatedly starve untouched peers.
    No overlapping subprocesses or changes to the frozen registry identity."""
    by={s["id"]:s for s in ordered};position={s["id"]:i for i,s in enumerate(ordered)}
    degree={k:len(s.get("depends",[])) for k,s in by.items()}
    children={k:[] for k in by}
    for k,s in by.items():
        for d in s.get("depends",[]):children[d].append(k)
    heap=[]
    def add(k):
        a=records.get(k,{}).get("attempt",0)
        need(type(a) is int and a>=0,"invalid attempt count")
        heapq.heappush(heap,(a,position[k],k))
    for k,n in degree.items():
        if n==0:add(k)
    result=[]
    while heap:
        _,_,k=heapq.heappop(heap);result.append(by[k])
        for child in children[k]:
            degree[child]-=1
            if degree[child]==0:add(child)
    need(len(result)==len(ordered),"invalid dependency order")
    return result

class EvidenceEpoch:
    """Process-local validation only. Never reuse a digest across adapter execution,
    a final acceptance check, or another runner invocation."""
    def __init__(self,by,records,root,out):
        self.by=by;self.records=records;self.root=root;self.out=out
        self.memo={};self.hashes={}
        self.stats={"digest_reads":0,"digest_bytes":0,"digest_hits":0,"stage_checks":0,"epochs":1}
    def clear(self,files=True):
        self.memo.clear()
        if files:self.hashes.clear();self.stats["epochs"]+=1
    @staticmethod
    def signature(row):
        return hashlib.sha256(json.dumps({"attempt":row.get("attempt"),"evidence":row.get("evidence")},sort_keys=True).encode()).hexdigest()
    def dep_pins(self,k):
        return {d:self.signature(self.records[d]) for d in self.by[k].get("depends",[])}
    def file(self,root,name,h):
        p=contained(root,name)
        if not p.is_file():return False
        # The cache belongs to one read-only validation epoch. Check inode, size,
        # mtime and ctime before reuse and check stability during the actual read.
        def stamp():
            a=p.stat();return (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)
        before=stamp();cached=self.hashes.get(p)
        if cached is not None and cached[0]==before:
            self.stats["digest_hits"]+=1;got=cached[1]
        else:
            got=digest(p);self.stats["digest_reads"]+=1;self.stats["digest_bytes"]+=before[2]
            if stamp()!=before:return False
            self.hashes[p]=(before,got)
        return got==h
    def valid(self,k):
        stack=[(k,False)]
        while stack:
            name,leave=stack.pop()
            if name in self.memo:continue
            row=self.records.get(name,{})
            if row.get("status")!="COMPLETE" or not row.get("evidence"):
                self.memo[name]=False;continue
            deps=self.by[name].get("depends",[])
            if not leave:
                stack.append((name,True));stack.extend((d,False) for d in reversed(deps) if d not in self.memo);continue
            self.stats["stage_checks"]+=1
            ok=all(self.memo[d] for d in deps)
            # Old rows without dependency pins are conservatively invalidated only
            # when they have dependencies; no invented migration proof.
            ok=ok and (not deps or row.get("dependency_evidence")==self.dep_pins(name))
            if ok:ok=all(self.file(self.out,f,h) for f,h in row["evidence"].items())
            if ok:ok=all(self.file(self.root,f,h) for f,h in self.by[name].get("inputs",{}).items())
            self.memo[name]=ok
        return self.memo[k]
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
    verify=EvidenceEpoch(by,records,root,out)
    state_writes=0
    def save():
        nonlocal state_writes
        state_writes+=1
        atomic(sf,state)
        verify.clear(files=False)
    def passive(k,row):
        # No process starts or terminal execution result here. Losing a passive
        # status on abrupt exit only means recomputing it on the next invocation.
        # All passive updates are flushed before a launch or at final save.
        if records.get(k)!=row:
            records[k]=row
            verify.clear(files=False)
    def valid(k):return verify.valid(k)
    for s in fair_order(ordered,records):
        k=s["id"];prev=records.get(k,{})
        if valid(k):continue
        attempt=prev.get("attempt",0)
        # Never overwrite interrupted/terminal attempts with dependency or input
        # blockers; doing so could cause an unsafe relaunch later.
        if prev.get("status")=="RUNNING":
            records[k]={**prev,"status":"BLOCKED_INTERRUPTED","reason":"interrupted attempt requires explicit process and checkpoint reconciliation"};save();continue
        if prev.get("status") in ("FAILED","TIMED_OUT","BLOCKED_INTERRUPTED"):continue
        if any(not valid(d) for d in s.get("depends",[])):
            passive(k,{"status":"BLOCKED_DEPENDENCY","attempt":attempt,"reason":"uncompleted prerequisite"});continue
        if s["kind"]=="manual":
            # Never auto-approve a human/native/rights gate.
            passive(k,{"status":"BLOCKED_MANUAL","attempt":attempt,"reason":s["reason"]});continue
        bad=[]
        for f,h in s["inputs"].items():
            if not verify.file(root,f,h):bad.append(f)
        if bad:
            passive(k,{"status":"BLOCKED_INPUT","attempt":attempt,"reason":"missing or mismatched pinned inputs","inputs":bad});continue
        remaining=budget-(time.monotonic()-start)
        # Existing reviewed feature adapter is explicitly checkpointable. Avoid
        # starting a new slice with insufficient time to initialize and checkpoint.
        phase_adapter=(("--phase-seconds" not in s["args"]) and ((Path(s["script"]).name=="stage_adapter.py" and s["args"] and s["args"][0] in ("resnet50","dinov2","siglip2","classical","tinyclip")) or (Path(s["script"]).name in ("detector_extract.py","geometry_extract.py") and s["report_status"] in ("DETECTOR_FEATURES_COMPLETE_ONLY","GEOMETRY_FEATURES_COMPLETE_ONLY"))))
        if min(remaining,s["timeout"])<(90 if phase_adapter else 1):
            passive(k,{"status":"PENDING_BUDGET","attempt":attempt});continue
        # Revalidate dependencies and inputs at every external process boundary.
        verify.clear()
        if not all(valid(d) for d in s.get("depends",[])) or not all(verify.file(root,f,h) for f,h in s["inputs"].items()):
            passive(k,{"status":"BLOCKED_INPUT","attempt":attempt,"reason":"prerequisite changed before launch"});continue
        dependency_evidence=verify.dep_pins(k)
        remaining=budget-(time.monotonic()-start)
        if remaining<(90 if phase_adapter else 1):
            passive(k,{"status":"PENDING_BUDGET","attempt":attempt});continue
        attempt+=1;work=out/k;work.mkdir(exist_ok=True)
        report=work/("report-"+str(attempt)+".json");log=work/("attempt-"+str(attempt)+".log")
        need(not report.exists() and not log.exists(),"attempt collision")
        args=[a.replace("@ROOT@",str(root)).replace("@WORK@",str(work)).replace("@REPORT@",str(report)).replace("@OUT@",str(out)) for a in s["args"]]
        if phase_adapter:
            args+=["--phase-seconds",str(max(1,min(540,int(min(s["timeout"],remaining))-60)))]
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
        # Adapters may have changed artifacts or inputs; rehash from scratch.
        verify.clear()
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
                need(all(valid(d) for d in s.get("depends",[])) and verify.dep_pins(k)==dependency_evidence,"dependency changed during execution")
                need(all(verify.file(root,f,h) for f,h in s["inputs"].items()),"input changed during execution")
                row.update(status="COMPLETE",evidence=evidence,dependency_evidence=dependency_evidence)
            except Exception as e:row.update(status="FAILED",reason=str(e))
        records[k]=row;save()
    verify.clear()
    verified=[valid(x["id"]) for x in ordered]
    # Counts must describe verified completion, not stale labels.
    for s,ok in zip(ordered,verified):
        k=s["id"];row=records.get(k,{})
        if row.get("status")=="COMPLETE" and not ok:
            records[k]={**row,"status":"INVALIDATED","reason":"final exact evidence/dependency verification failed"}
    state["complete"]=all(verified)
    state["validation_stats"]=verify.stats
    state["counts"]={k:sum(x["status"]==k for x in records.values()) for k in sorted({x["status"] for x in records.values()})}
    state["state_writes_this_run"]=state_writes+1
    save();return state
def main():
    p=argparse.ArgumentParser();p.add_argument("--registry",type=Path,required=True);p.add_argument("--root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);p.add_argument("--budget",type=int,default=650);a=p.parse_args()
    need(1<=a.budget<=1800,"invalid campaign budget")
    s=run(json.loads(a.registry.read_text()),a.root,a.out,a.budget);print(json.dumps({"complete":s["complete"],"counts":s["counts"]}));return 0 if s["complete"] else 75
if __name__=="__main__":sys.exit(main())
