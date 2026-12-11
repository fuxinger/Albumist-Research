"""Measure passive status batching while verifying durable actual launches."""
import json,statistics,tempfile,time
from pathlib import Path
import campaign_runner as new
import campaign_runner_baseline as old
def main():
    checks=[]
    def ck(n,v):
        if not v:raise AssertionError(n)
        checks.append(n)
    with tempfile.TemporaryDirectory() as d:
        base=Path(d);root=base/"root";root.mkdir()
        def reg(stages):
            return dict(schema="albumist-campaign-v1",scope="approved-public-research-only",frozen=True,stages=stages)
        stages=[dict(id="manual-"+str(i),kind="manual",reason="Independent review required") for i in range(600)]
        rr=reg(stages);times={k:[] for k in ("old","new")};writes={}
        for rep in range(3):
            for name,engine in (("old",old),("new",new)) if rep%2==0 else (("new",new),("old",old)):
                out=base/f"{name}-{rep}";counter=[0];original=engine.atomic
                def tracked(p,s):
                    counter[0]+=1;return original(p,s)
                engine.atomic=tracked
                try:
                    t=time.perf_counter();s=engine.run(rr,root,out,120);times[name].append(time.perf_counter()-t)
                finally:engine.atomic=original
                writes[name]=counter[0]
                ck("all manual statuses correct "+name+str(rep),s["counts"]=={"BLOCKED_MANUAL":600} and not s["complete"])
        ck("passive write batching",writes["old"]==601 and writes["new"]==1)
        # A child sees durable state before it begins; final results still flush.
        script=root/"adapter.py"
        script.write_text("""import json,sys
from pathlib import Path
out,report=sys.argv[1:]
s=json.loads((Path(out)/'state.json').read_text())
assert s['stages']['manual']['status']=='BLOCKED_MANUAL'
assert s['stages']['actual']['status']=='RUNNING'
Path(report).write_text(json.dumps({'status':'OK','complete':True}))
""")
        out=base/"actual";r=reg([dict(id="manual",kind="manual",reason="human"),dict(id="actual",kind="command",reviewed=True,script="adapter.py",inputs={"adapter.py":new.digest(script)},timeout=5,args=["@OUT@","@REPORT@"],depends=[],report_status="OK")])
        s=new.run(r,root,out,30)
        ck("launch and completion durable",s["stages"]["actual"]["status"]=="COMPLETE" and s["state_writes_this_run"]==3)
        ck("persisted status matches returned state",json.loads((out/"state.json").read_text())==s)
        s=new.run(r,root,out,30)
        ck("unchanged resume writes once",s["state_writes_this_run"]==1 and s["stages"]["actual"]["attempt"]==1)
    print(json.dumps({"status":"PIPELINE_STATE_BATCH_CONTROLS_PASS","checks":len(checks),"check_names":checks,"manual_stages":600,"old_state_writes":writes["old"],"new_state_writes":writes["new"],"seconds":{k:statistics.median(v) for k,v in times.items()},"holdout_used":False,"scientific_admission":False},sort_keys=True))
if __name__=="__main__":main()
