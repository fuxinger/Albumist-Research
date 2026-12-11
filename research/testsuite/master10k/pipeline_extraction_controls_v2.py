"""Measure actual extraction on isolated generated fixtures, not scientific admission."""
import copy,hashlib,io,json,os,random,statistics,subprocess,sys,tempfile,time,zipfile
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from input_gate import verify,sha
from frozen_media_reader import FrozenMediaReader
from campaign_runner import run,digest
def main():
    checks=[]
    def ck(name,v):
        if not v:raise AssertionError(name)
        checks.append(name)
    with tempfile.TemporaryDirectory() as d:
        base=Path(d);root=base/"corpus";root.mkdir();rng=random.Random(44);rows=[]
        for i in range(192):
            im=Image.new("RGB",(1024,768),(i%256,(i*7)%256,(i*11)%256));dr=ImageDraw.Draw(im)
            for _ in range(100):
                x=rng.randrange(900);y=rng.randrange(650);dr.rectangle((x,y,x+60,y+45),fill=tuple(rng.randrange(256) for _ in range(3)))
            p=root/f"{i}.jpg";im.save(p,quality=88)
            b=p.read_bytes();s=("dev","validation","holdout")[i%3]
            rows.append(dict(id=str(i),sha256=sha(b),bytes=len(b),kind="natural_photo",source="fixture-holdout" if s=="holdout" else "fixture-dev",rights_status="approved",privacy_status="approved",rights_evidence="generated fixture only",split=s,groups=["g"+str(i)],path=p.name))
        # Two archives with interleaved rows ensure handle LRU/unique hash proof.
        for j in range(2):
            zp=root/f"sample{j}.zip"
            group=rows[j:128:2]
            with zipfile.ZipFile(zp,"w",compression=zipfile.ZIP_STORED) as z:
                for x in group:z.write(root/x["path"],x["path"])
            h=digest(zp)
            for x in group:x.update(archive_path=zp.name,archive_sha256=h,member=x["path"])
        pins={p.name:digest(p) for p in root.iterdir()}
        with FrozenMediaReader(root,max_open=1) as r:
            for x in rows[:8]:ck("exact archive row "+x["id"],sha(r.bytes(x))==x["sha256"])
            ck("archive hashes once despite LRU evictions",r.stats["archive_hash_reads"]==2 and r.stats["archive_opens"]==8 and len(r.handles)==1)
            ck("direct byte identity",sha(r.bytes(rows[-1]))==rows[-1]["sha256"])
            def reject(name,x):
                try:r.bytes(x)
                except (ValueError,OSError,KeyError):checks.append(name);return
                raise AssertionError(name)
            reject("conflicting archive pin",dict(rows[0],archive_sha256="0"*64))
            reject("bad member hash",dict(rows[0],sha256="0"*64))
            reject("bad member size",dict(rows[0],bytes=1))
            reject("missing member",dict(rows[0],member="absent"))
            reject("direct wrong byte count",dict(rows[-1],bytes=1))
            reject("path escape",dict(rows[-1],path="../outside"))
        ev=root/"review.txt";ev.write_text("Generated controls only")
        manifest=dict(schema="albumist-master10k-v1",frozen=True,cross_corpus_near_duplicate_review="approved",independent_group_split_review="approved",rows=rows,sample_plan=dict(schema="albumist-reviewed-sample-plan-v1",review_status="approved",tasks=["T03"],rationale="Generated control only; never scientific sample evidence",minimum_natural_by_split={s:64 for s in ("dev","validation","holdout")},minimum_groups_by_split={s:64 for s in ("dev","validation","holdout")},independent_holdout_sources=["fixture-holdout"],review_evidence_path=ev.name,review_evidence_sha256=digest(ev)))
        mp=base/"manifest.json";mp.write_text(json.dumps(manifest));gp=base/"gate.json";g=verify(manifest,root,4);g["manifest_sha256"]=digest(mp);gp.write_text(json.dumps(g))
        env={**os.environ,"OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","PYTHONNOUSERSITE":"1"}
        here=Path(__file__).parent;times={k:[] for k in ("old","1","2","4")};expected=None;first_out={}
        for rep in range(2):
            for k in (("old","1","2","4") if rep==0 else ("4","2","1","old")):
                script=here/("extract_classical_baseline.py" if k=="old" else "extract_classical.py");out=base/f"out-{k}-{rep}";out.mkdir()
                cmd=[sys.executable,str(script),"--manifest",str(mp),"--gate",str(gp),"--root",str(root),"--out",str(out),"--phase-seconds","90"]
                if k!="old":cmd+=["--workers",k]
                t=time.perf_counter();q=subprocess.run(cmd,capture_output=True,env=env,timeout=100);times[k].append(time.perf_counter()-t)
                ck("actual extraction success "+k+str(rep),q.returncode==0)
                c=list(out.glob("classical-*/checkpoint.json"));ck("one extraction identity "+k+str(rep),len(c)==1)
                z=json.loads(c[0].read_text());ck("exact 192 rows "+k+str(rep),z["processed"]==192 and z["complete"] is True)
                features=np.concatenate([np.load(c[0].parent/f"{i:06d}.npy",allow_pickle=False) for i in (0,64,128)])
                if expected is None:expected=features.copy()
                ck("bitwise feature parity "+k+str(rep),np.array_equal(features,expected))
                if rep==0:first_out[k]=(cmd,c[0].parent)
        cmd,oo=first_out["4"];before={p.name:digest(p) for p in oo.glob("*.npy")}
        t=time.perf_counter();q=subprocess.run(cmd,capture_output=True,env=env,timeout=100);resume_seconds=time.perf_counter()-t
        ck("resume preserves exact chunks",q.returncode==0 and before=={p.name:digest(p) for p in oo.glob("*.npy")})
        (oo/"000000.npy").write_bytes(b"tampered")
        q=subprocess.run(cmd,capture_output=True,env=env,timeout=100);ck("tampered extraction chunk blocked",q.returncode!=0)
        ck("original files unchanged",pins=={n:digest(root/n) for n in pins})
        # Verify the original and new reader detects archive edits while open.
        with FrozenMediaReader(root) as r:
            r.bytes(rows[0]);p=root/rows[0]["archive_path"]
            with p.open("ab") as f:f.write(b"x")
            try:r.bytes(rows[0]);raise AssertionError("archive mutation accepted")
            except ValueError:checks.append("archive mutation rejected")
        # Newly invalidated completion labels must not inflate counts.
        rr=base/"runner-src";rr.mkdir();script=rr/"a.py"
        script.write_text("import sys,json\nfrom pathlib import Path\nif len(sys.argv)>2:Path(sys.argv[2]).write_text('tampered')\nPath(sys.argv[1]).write_text(json.dumps({'status':'OK','complete':True}))")
        o=base/"runner-out"
        def stage(k,dep,args):
            return dict(id=k,kind="command",reviewed=True,script="a.py",inputs={"a.py":digest(script)},timeout=10,args=args,depends=dep,report_status="OK")
        reg=dict(schema="albumist-campaign-v1",scope="approved-public-research-only",frozen=True,stages=[stage("a",[],["@REPORT@"]),stage("b",["a"],["@REPORT@",str(o/"a"/"report-1.json")])])
        s=run(reg,rr,o,30)
        ck("invalidated completion visible in counts",s["stages"]["a"]["status"]=="INVALIDATED" and s["counts"].get("COMPLETE",0)==0 and not s["complete"])
        return dict(status="PIPELINE_EXTRACTION_CONTROLS_PASS",checks=len(checks),check_names=checks,generated_images=192,archive_rows=128,feature_dimension=336,bitwise_feature_parity=True,extraction_seconds={k:statistics.median(v) for k,v in times.items()},resume_seconds=resume_seconds,archive_copy_bytes=0,source_bytes_unchanged=True,holdout_used=False,scientific_admission=False)
if __name__=="__main__":print(json.dumps(main(),sort_keys=True))
