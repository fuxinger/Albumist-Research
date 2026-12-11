"""Scheduling and failure preservation controls. Generated commands only."""
import hashlib,json,tempfile
from pathlib import Path
from campaign_runner import run,digest,order,fair_order
def main():
    checks=[]
    def ck(n,v):
        if not v:raise AssertionError(n)
        checks.append(n)
    with tempfile.TemporaryDirectory() as td:
        base=Path(td);root=base/"source";root.mkdir();out=base/"out";out.mkdir()
        script=root/"adapter.py"
        script.write_text("""import json,sys
from pathlib import Path
name,mode,log,report=sys.argv[1:]
with Path(log).open('a') as f:f.write(name+'\\n')
if mode=='resume':sys.exit(75)
Path(report).write_text(json.dumps({'status':'OK','complete':True}))
""")
        trace=base/"trace"
        def cmd(k,deps=(),mode="ok"):
            return dict(id=k,kind="command",depends=list(deps),reviewed=True,script="adapter.py",inputs={"adapter.py":digest(script)},timeout=5,args=[k,mode,str(trace),"@REPORT@"],report_status="OK")
        def reg(stages):
            return dict(schema="albumist-campaign-v1",scope="approved-public-research-only",frozen=True,stages=stages)
        def seed(o,r,records):
            o.mkdir(exist_ok=True)
            (o/"state.json").write_text(json.dumps({"registry_sha256":hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest(),"stages":records}))
        rr=reg([cmd("long",mode="resume"),cmd("untouched"),cmd("other"),cmd("after",["untouched"])])
        rec={"long":{"status":"RESUMABLE","attempt":5}}
        seed(out,rr,rec)
        s=run(rr,root,out,30)
        ck("untouched peers execute before previously resumed long arm",trace.read_text().splitlines()==["untouched","other","after","long"])
        ck("resumable only one attempt per pass",s["stages"]["long"]["attempt"]==6 and s["stages"]["long"]["status"]=="RESUMABLE")
        ck("dependent completes after prerequisite",s["stages"]["after"]["status"]=="COMPLETE")
        trace.unlink()
        r=reg([{"id":"manual","kind":"manual","reason":"independent review required"},cmd("failed",["manual"]),cmd("timed",["manual"]),cmd("interrupted",["manual"]),cmd("running",["manual"]),cmd("peer")])
        o=base/"blocked"
        prior={k:{"status":v,"attempt":2} for k,v in (("failed","FAILED"),("timed","TIMED_OUT"),("interrupted","BLOCKED_INTERRUPTED"),("running","RUNNING"))}
        seed(o,r,prior);s=run(r,root,o,30)
        ck("terminal statuses survive missing prerequisites",all(s["stages"][k]["status"]==prior[k]["status"] for k in ("failed","timed","interrupted")))
        ck("running stage reconciles before dependency blockers",s["stages"]["running"]["status"]=="BLOCKED_INTERRUPTED")
        ck("only independent peer executed",trace.read_text().splitlines()==["peer"])
        ck("manual gate remains blocked",s["stages"]["manual"]["status"]=="BLOCKED_MANUAL")
        # A failed task with a now missing input cannot become runnable after repair.
        r=reg([cmd("bad"),cmd("independent")]);r["stages"][0]["inputs"]["missing.bin"]="0"*64
        o=base/"failed-input";seed(o,r,{"bad":{"status":"FAILED","attempt":1}})
        s=run(r,root,o,30)
        ck("terminal failed survives missing input",s["stages"]["bad"]["status"]=="FAILED" and s["stages"]["bad"]["attempt"]==1)
        # 2,500-node dependency DAG with mixed attempt counts.
        stages=[{"id":str(i),"depends":[str(i-1)] if i else []} for i in reversed(range(2500))]
        result=fair_order(order(stages),{str(i):{"attempt":i%7} for i in range(2500)})
        ck("deep graph stays topologically ordered",[x["id"] for x in result]==[str(i) for i in range(2500)])
        # 600 unrelated tasks with varied prior attempts, stable least-attempt order.
        stages=[{"id":str(i),"depends":[]} for i in range(600)]
        result=fair_order(order(stages),{str(i):{"attempt":i%9} for i in range(600)})
        ck("stable least-attempt priority",[int(x["id"]) for x in result]==sorted(range(600),key=lambda i:(i%9,i)))
    print(json.dumps({"status":"PIPELINE_SCHEDULER_CONTROLS_PASS","checks":len(checks),"check_names":checks,"holdout_used":False,"scientific_admission":False,"max_dag_nodes":2500,"independent_tasks":600},sort_keys=True))
if __name__=="__main__":main()
