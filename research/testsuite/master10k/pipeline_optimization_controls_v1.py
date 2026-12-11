"""Actual old/new pipeline comparison. Generated fixtures only; no admission evidence."""
import copy,hashlib,io,json,os,random,statistics,tempfile,time,zipfile
from pathlib import Path
from PIL import Image,ImageDraw
import campaign_runner as new
import campaign_runner_baseline as old
import input_gate as gate
import input_gate_baseline as oldgate
def main():
    checks=[]
    def ck(name,ok):
        if not ok:raise AssertionError(name)
        checks.append(name)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)/"root";root.mkdir();out=Path(td)/"out"
        src=root/"adapter.py"
        src.write_text("""import json,sys
from pathlib import Path
mode,report,work,*args=sys.argv[1:]
if mode=='tamper':Path(args[0]).write_text('tampered')
if mode=='touch':Path(args[0]).write_text('changed')
Path(report).write_text(json.dumps({'status':'OK','complete':True}))
""")
        pin=new.digest(src)
        def cmd(k,deps=(),mode="ok",extra=(),inputs=None):
            return dict(id=k,kind="command",depends=list(deps),reviewed=True,script="adapter.py",inputs={"adapter.py":pin,**(inputs or {})},timeout=5,args=[mode,"@REPORT@","@WORK@",*extra],report_status="OK")
        def reg(stages):
            return dict(schema="albumist-campaign-v1",scope="approved-public-research-only",frozen=True,stages=stages)
        # 48 fanout stages share a 16 MiB pin and a dependency. Materialize
        # identical completed receipts using actual subprocesses, then benchmark
        # verified resume with no model or new stage execution.
        large=root/"shared.bin"
        with large.open("wb") as f:
            for i in range(16):f.write(hashlib.sha256(str(i).encode()).digest()*32768)
        h=new.digest(large)
        stages=[cmd("parent",inputs={"shared.bin":h})]+[cmd("fan"+str(i),["parent"],inputs={"shared.bin":h}) for i in range(48)]
        rr=reg(stages);a=new.run(rr,root,out,120)
        ck("all fanout actual subprocesses complete",a["complete"])
        ck("direct dependency receipts bound",len(a["stages"]["fan0"]["dependency_evidence"])==1)
        old_times=[];new_times=[];old_reads=[];old_bytes=[];stats=None
        orig=old.digest
        for seq in range(3):
            for engine in ([old,new] if seq%2==0 else [new,old]):
                count=[0,0]
                def measured(p):
                    count[0]+=1;count[1]+=p.stat().st_size;return orig(p)
                if engine is old:old.digest=measured
                t=time.perf_counter();b=engine.run(rr,root,out,120);elapsed=time.perf_counter()-t
                old.digest=orig
                ck("resume complete unchanged "+engine.__name__+str(seq),b["complete"] and all(z["attempt"]==1 for z in b["stages"].values()))
                if engine is old:old_times.append(elapsed);old_reads.append(count[0]);old_bytes.append(count[1])
                else:new_times.append(elapsed);stats=b["validation_stats"]
        ck("shared pin verification reads strictly reduced",stats["digest_reads"]<min(old_reads) and stats["digest_bytes"]<min(old_bytes))
        # Change parent evidence and rerun. Descendant may not silently reuse
        # a result tied to a previous attempt, even if the input registry is unchanged.
        evidence=out/next(iter(a["stages"]["parent"]["evidence"]));evidence.write_text("changed")
        b=new.run(rr,root,out,120)
        ck("tampered parent and all stale descendants rerun",b["complete"] and all(z["attempt"]==2 for z in b["stages"].values()))
        # Test very deep DAG without recursion, cycle still rejected.
        deep=[{"id":str(i),"depends":[str(i-1)] if i else []} for i in reversed(range(2500))]
        ck("2500-level iterative DAG",len(new.order(deep))==2500 and new.order(deep)[0]["id"]=="0")
        try:new.order([{"id":"a","depends":["b"]},{"id":"b","depends":["a"]}]);raise AssertionError("cycle")
        except ValueError:checks.append("cycle rejected")
        interrupted=Path(td)/"interrupted";interrupted.mkdir()
        one=reg([cmd("x")]);ident=hashlib.sha256(json.dumps(one,sort_keys=True).encode()).hexdigest()
        (interrupted/"state.json").write_text(json.dumps({"registry_sha256":ident,"stages":{"x":{"status":"RUNNING","attempt":1}}}))
        b=new.run(one,root,interrupted,30)
        ck("interrupted attempt never blindly relaunched",b["stages"]["x"]["status"]=="BLOCKED_INTERRUPTED" and b["stages"]["x"]["attempt"]==1 and not (interrupted/"x").exists())
        # An adapter that modifies a prerequisite must not receive complete.
        oo=Path(td)/"tamper";p1=oo/"p"/"report-1.json"
        tamper=reg([cmd("p"),cmd("t",["p"],"tamper",[str(p1)]),cmd("child",["t"])])
        b=new.run(tamper,root,oo,30)
        ck("adapter changing dependency blocked",b["stages"]["t"]["status"]=="FAILED" and b["stages"]["child"]["status"]=="BLOCKED_DEPENDENCY" and not b["complete"])
        # Phase budget adapted only for designated reviewed feature adapter.
        adapter=root/"stage_adapter.py"
        adapter.write_text("import sys,json\nfrom pathlib import Path\na=sys.argv;Path(a[a.index('--report')+1]).write_text(json.dumps({'status':'OK','complete':True,'phase':int(a[a.index('--phase-seconds')+1])}))")
        phase=dict(id="f",kind="command",depends=[],reviewed=True,script=adapter.name,inputs={adapter.name:new.digest(adapter)},timeout=720,args=["classical","--report","@REPORT@"],report_status="OK")
        oo=Path(td)/"phase"
        b=new.run(reg([phase]),root,oo,89)
        ck("feature too near budget end deferred",b["stages"]["f"]["status"]=="PENDING_BUDGET")
        b=new.run(reg([phase]),root,oo,120)
        report=json.loads((oo/"f/report-1.json").read_text())
        ck("feature phase leaves checkpoint margin",b["complete"] and 1<=report["phase"]<=60)
        # 180 high-resolution generated JPEGs, identical data/rights fixtures.
        corpus=Path(td)/"corpus";corpus.mkdir();rows=[];rng=random.Random(32)
        for i in range(180):
            im=Image.new("RGB",(1024,768),(i%256,(i*7)%256,(i*11)%256));d=ImageDraw.Draw(im)
            for _ in range(150):
                x=rng.randrange(950);y=rng.randrange(700);d.rectangle((x,y,x+50,y+40),fill=tuple(rng.randrange(256) for _ in range(3)))
            p=corpus/f"{i}.jpg";im.save(p,quality=88)
            b=p.read_bytes();s=("dev","validation","holdout")[i%3]
            rows.append(dict(id=str(i),sha256=gate.sha(b),bytes=len(b),kind="natural_photo",source="fixture-holdout" if s=="holdout" else "fixture-dev",rights_status="approved",privacy_status="approved",rights_evidence="generated control only",split=s,groups=["g"+str(i)],path=p.name))
        # Test ZIP and direct-file paths jointly; no natural corpus.
        zp=corpus/"sample.zip"
        with zipfile.ZipFile(zp,"w",compression=zipfile.ZIP_STORED) as z:
            for x in rows[:30]:z.write(corpus/x["path"],x["path"])
        zh=new.digest(zp)
        for x in rows[:30]:x.update(archive_path=zp.name,archive_sha256=zh,member=x["path"])
        ev=corpus/"review.txt";ev.write_text("Generated controls only")
        m=dict(schema="albumist-master10k-v1",frozen=True,cross_corpus_near_duplicate_review="approved",independent_group_split_review="approved",rows=rows,sample_plan=dict(schema="albumist-reviewed-sample-plan-v1",review_status="approved",tasks=["T02"],rationale="Generated control only; never scientific sample evidence",minimum_natural_by_split={s:60 for s in ("dev","validation","holdout")},minimum_groups_by_split={s:60 for s in ("dev","validation","holdout")},independent_holdout_sources=["fixture-holdout"],review_evidence_path=ev.name,review_evidence_sha256=new.digest(ev)))
        gt={k:[] for k in ("old","1","2","4")};expected=None
        for i in range(3):
            for k in (("old","1","2","4") if i%2==0 else ("4","2","1","old")):
                t=time.perf_counter();res=oldgate.verify(m,corpus) if k=="old" else gate.verify(m,corpus,int(k));gt[k].append(time.perf_counter()-t)
                if expected is None:expected=res
                ck("gate exact parity "+k+str(i),res==expected)
        for k in (1,2,4):
            q=copy.deepcopy(m);q["rows"][31]["sha256"]="0"*64
            try:gate.verify(q,corpus,k);raise AssertionError("tamper passed")
            except ValueError as e:ck("gate rejects byte mismatch workers "+str(k),"hash mismatch" in str(e))
        q=copy.deepcopy(m);q["rows"][0]["archive_sha256"]="0"*64
        try:gate.verify(q,corpus,4);raise AssertionError("archive accepted")
        except ValueError as e:ck("gate rejects bad archive pin","archive mismatch" in str(e))
        result=dict(status="PIPELINE_OPTIMIZATION_CONTROLS_PASS",checks=len(checks),check_names=checks,fanout_stages=len(stages),shared_pin_bytes=large.stat().st_size,baseline_resume_seconds=statistics.median(old_times),optimized_resume_seconds=statistics.median(new_times),baseline_digest_reads=int(statistics.median(old_reads)),baseline_digest_bytes=int(statistics.median(old_bytes)),optimized_validation_stats=stats,gate_fixture_images=len(rows),gate_fixture_archive_members=30,gate_seconds={k:statistics.median(v) for k,v in gt.items()},available_workers=gate.available_workers(),holdout_used=False,scientific_admission=False)
        return result
if __name__=="__main__":print(json.dumps(main(),sort_keys=True))
