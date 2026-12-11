"""Bounded continuation of the existing quarantined public archive.
No extraction, admission, model execution or cloud resource changes.
"""
import hashlib, importlib.util, json, shutil, subprocess, sys, tempfile, urllib.request
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

R=Path.home()/".albumist-oci"
ROOT=R/"public-corpus"
OUT=ROOT/"master30k_crowdsource_bulk"
EXPECTED=268435456
EXPECTED_SIZE=6445457585
CAP=512*1024**2
FLOOR=8*1024**3+512*1024**2
URL="https://raw.githubusercontent.com/fuxinger/Albumist-Research/de515447fba4ad2efa4536c3488517a16167e459/research/testsuite/master10k/acquire_crowdsource_archive.py"
BLOB="f58fab19d6b34f1672d4c4eca4d6ac24ab7b6db6"

def need(ok,msg):
    if not ok: raise ValueError(msg)

def load(path):
    spec=importlib.util.spec_from_file_location("archive_pinned",path)
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.MIN_FREE=FLOOR
    return m

def fixtures(m,root):
    data=b"\x1f\x8babcdefghij"
    def identity(name):
        return {"object":name,"size":len(data),"generation":"1","etag":'"fixture"',"publisher_hash":None}
    def ranges(info,start,end):
        return data[start:end+1]
    def blocked(fn,message):
        try: fn()
        except ValueError as exc: need(message in str(exc),"wrong fixture failure")
        else: raise AssertionError("expected fixture failure")
    with patch.object(m,"identity",identity),patch.object(m,"range_bytes",ranges),patch.object(m,"CHUNK",4),patch.object(m.shutil,"disk_usage",return_value=SimpleNamespace(free=FLOOR+100)):
        x=m.run(root,4,10)
        need(x["committed_bytes"]==4 and x["new_bytes"]==4,"initial fixture")
        part=root/"master30k_crowdsource_bulk"/(m.OBJECT+".part")
        with part.open("ab") as f: f.write(b"BAD")
        y=m.run(root,4,10)
        need(y["committed_bytes"]==8 and part.read_bytes()==data[:8],"tail recovery")
        with patch.object(m.shutil,"disk_usage",return_value=SimpleNamespace(free=FLOOR+3)):
            blocked(lambda:m.run(root,4,10),"free-space floor")
        with patch.object(m,"identity",lambda name:dict(identity(name),generation="2")):
            blocked(lambda:m.run(root,4,10),"publisher objects changed")
        with part.open("r+b") as f: f.write(b"X")
        blocked(lambda:m.run(root,4,10),"checkpoint hash mismatch")
        with part.open("r+b") as f: f.write(data[:1])
        z=m.run(root,4,10)
        need(z["archive_sha256"]==hashlib.sha256(data).hexdigest(),"complete fixture digest")
        need(z["admitted_images"]==0 and not z["model_tests_authorized"],"admission forbidden")
    return 7

def publish(out):
    sys.path.insert(0,str(R))
    import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    with tempfile.TemporaryDirectory(prefix="archive-cont-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo"
        r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-corpus-continuation-01.json"
        need(not dest.is_symlink(),"unsafe receipt")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Bounded archive continuation receipt",author=ident,committer=ident)
        ref=b"refs/heads/oracle-corpus-continuation-01"
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"receipt mismatch")

def main():
    with tempfile.TemporaryDirectory(prefix="archive-cont-code-",dir=str(R)) as tmp:
        src=Path(tmp)/"acquire.py"
        with urllib.request.urlopen(URL,timeout=10) as f:
            need(f.geturl()==URL,"unexpected redirect")
            b=f.read(65537)
        need(len(b)<=65536 and hashlib.sha1(("blob %d"%len(b)).encode()+b"\0"+b).hexdigest()==BLOB,"source integrity")
        src.write_bytes(b)
        tests=Path(tmp)/"fixture";tests.mkdir()
        count=fixtures(load(src),tests)
        state=json.loads((OUT/"state.json").read_text())
        previous=json.loads((OUT/"summary.json").read_text())
        need(state["committed_bytes"]==previous["committed_bytes"]==EXPECTED,"unexpected archive checkpoint")
        need(state["identity"]==previous["archive_identity"] and state["identity"]["size"]==EXPECTED_SIZE,"unexpected object")
        need(previous["status"]=="PARTIAL_RESUMABLE_ARCHIVE","not a partial archive")
        budget=min(CAP,shutil.disk_usage(OUT).free-FLOOR)
        need(budget>=16*1024**2 and EXPECTED+budget<EXPECTED_SIZE,"reserve or final integrity gate")
        out={"schema":"albumist-archive-continuation-v1","fixture_checks":count,"budget_bytes":budget,"initial_bytes":EXPECTED,"admitted_images":0,"model_tests_authorized":False}
        try:
            subprocess.run([sys.executable,__file__,"--child",str(src),str(budget)],timeout=105,check=True)
            after=json.loads((OUT/"summary.json").read_text())
            current=json.loads((OUT/"state.json").read_text())
            delta=after["committed_bytes"]-EXPECTED
            need(0<delta<=budget and delta==after["new_bytes"],"invalid byte delta")
            need(current["committed_bytes"]==after["committed_bytes"] and current["identity"]==state["identity"],"checkpoint mismatch")
            need(after["status"]=="PARTIAL_RESUMABLE_ARCHIVE" and after["archive_sha256"] is None,"unexpected status")
            need(after["admitted_images"]==0 and not after["model_tests_authorized"],"admission forbidden")
            out.update(status="PARTIAL_RESUMABLE_ARCHIVE",committed_bytes=after["committed_bytes"],new_bytes=delta,archive_size_bytes=EXPECTED_SIZE,free_bytes=shutil.disk_usage(OUT).free)
        except (subprocess.TimeoutExpired,subprocess.CalledProcessError,ValueError,OSError) as exc:
            out.update(status="RECONCILE_CHECKPOINT_BEFORE_RETRY",error_type=type(exc).__name__)
        publish(out)
        return 0 if out["status"]=="PARTIAL_RESUMABLE_ARCHIVE" else 75

if __name__=="__main__":
    if len(sys.argv)==4 and sys.argv[1]=="--child":
        load(Path(sys.argv[2])).run(ROOT,int(sys.argv[3]),80)
    else:
        sys.exit(main())
