"""Read-only local reviewer media-path readiness; no decision, display service, identity provisioning or export."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"privacy-review-local-readiness-v1"
NAME="extended-crowdsourced-images-0.tar.gz"
SIZE=6445457585
SHA="007fee21b120030672586b4165ad0d3b85f3fec14c3a8042446cc54bc557b501"
MAX_EXPANDED=40*1024**3
MAX_MEMBERS=250000
MAX_MEMBER=128*1024**2
MAX_META=65536
HARD_SECONDS=360
sys.path.insert(0,str(R))
if sys.argv[1:]!=["--compare"]:
    import telemetry as t
class AuditError(ValueError):pass
def need(ok,reason):
    if not ok:raise AuditError(reason)
def read_json(p):
    need(p.is_file() and not p.is_symlink() and p.stat().st_size<=2*1024**2,"STATE_BOUNDS")
    return json.loads(p.read_text())
def publish(status,**details):
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    out=dict(schema="albumist-privacy-review-local-readiness-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-privacy-review-local-readiness-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private privacy-stratified pilot aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-privacy-review-local-readiness-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"REPORT_READBACK")




import urllib.request
SOURCE="3886356d9ec8f43263e76db660fc5d86b47b5aeb"
FILES={"privacy_review_corpus_reader.py":"b95bdc581c5c534b7a2de693f86c76cd4e6f6bb3","privacy_review_summary.py":"26d40c03fa1ef0ccd10f8d442dc316f36a5af7bb","privacy_review_gui.py":"67fea46a8e7858d8c9c6c35cfa0e4a145a5b5417"}
PILOT=R/"privacy-stratified-pilot-v2"
RETAINED=R/"t03-cross-split-review-v1"/"retained-devval-candidates.jsonl"
RETAINED_PIN="a68e75edcd17d6800c6f25ed6be8bdccf1edc8963b11743beb510197498526db"
def blob(raw):return hashlib.sha1(("blob %d"%len(raw)).encode()+b"\0"+raw).hexdigest()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def bounded(p,limit):
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=limit,"FILE_BOUND")
    raw=p.read_bytes();need(len(raw)<=limit,"FILE_BOUND");return raw
def acquire():
    from dulwich import porcelain
    with tempfile.TemporaryDirectory(prefix="review-receipt-",dir=str(JOB)) as tmp:
        p=Path(tmp)/"repo"
        r=porcelain.clone(t.REMOTE,str(p),branch="oracle-privacy-stratified-pilot-v2-terminal",ssh_command=t.SSH);r.close()
        raw=bounded(p/"oracle-privacy-stratified-pilot-v2.json",65536)
        need(blob(raw)=="71838733cd85d9797a38a2dbbb62584ef93e95db","PRIVATE_TERMINAL_PIN")
        need(json.loads(raw)==read_json(PILOT/"status.json"),"LOCAL_TERMINAL_MISMATCH")
        (JOB/"verified-terminal.json").write_bytes(raw)
    for name,pin in FILES.items():
        url="https://raw.githubusercontent.com/fuxinger/Albumist-Research/"+SOURCE+"/research/testsuite/master10k/"+name
        with urllib.request.urlopen(url,timeout=12) as res:
            need(res.geturl()==url,"SOURCE_REDIRECT")
            raw=res.read(32769)
        need(len(raw)<=32768 and blob(raw)==pin,"SOURCE_PIN")
        (JOB/name).write_bytes(raw)
def compare():
    from privacy_review_corpus_reader import CorpusReader
    from privacy_review_summary import mapping_index
    from PIL import Image,ImageOps
    receipt=read_json(JOB/"verified-terminal.json")
    need(receipt["schema"]=="albumist-privacy-stratified-pilot-v2" and receipt["status"]=="PRIVACY_STRATIFIED_PILOT_VERIFIED" and receipt["holdout_used"] is False and receipt["admitted_images"]==0 and receipt["independent_reviews_completed"]==0,"RECEIPT_SCOPE")
    pins=receipt["local_packet_digests"]
    names={"A":"reviewer-A.json","B":"reviewer-B.json","mapping":"local-coordinator-mapping.json","strata":"strata-denominators.json"}
    raw={k:bounded(PILOT/v,2*1024**2) for k,v in names.items()}
    need(all(sha(raw[k])==pins[k] for k in names),"PACKET_PIN")
    maps=json.loads(raw["mapping"]);index=mapping_index(raw["mapping"],pins["mapping"])
    need(len(index)==receipt["review_items_per_reviewer"]==688,"PACKET_COUNT")
    for slot in ("A","B"):
        p=json.loads(raw[slot])
        need(p["schema"]=="albumist-local-privacy-pilot-v2" and p["reviewer_slot"]==slot and p["status"]=="PENDING_INDEPENDENT_REVIEW" and p["decisions"] is None,"PACKET_SCOPE")
        tokens=[x["review_id"] for x in p["items"]]
        need(len(tokens)==len(set(tokens))==688 and set(tokens)==set(maps[slot]) and all(x["kind"]=="privacy" for x in p["items"]),"TOKEN_SCOPE")
    retained=bounded(RETAINED,64*1024**2)
    reader=CorpusReader(str(R),retained,RETAINED_PIN)
    rindex={x["sha256"]:x for x in map(json.loads,retained.splitlines())}
    need(all(rindex[h]["group"]==v["group"] and rindex[h]["proposed_split"]==v["split"] for h,v in index.items()),"GROUP_SCOPE")
    try:
        from privacy_review_gui import decode_display
        gui_import=True
    except ImportError:
        gui_import=False
        decode_display=None
    good=limited=failed=0
    start=time.monotonic()
    for media in sorted(index):
        data=reader(media)
        try:
            if gui_import:
                im=decode_display(data)
            else:
                # Match the GUI's documented pixel/frame guard; no GUI available.
                with Image.open(io.BytesIO(data)) as original:
                    if original.width*original.height>40_000_000 or getattr(original,"n_frames",1)!=1:
                        limited+=1;continue
                    original.load();im=ImageOps.exif_transpose(original).convert("RGB")
            need(im.width>0 and im.height>0,"DISPLAY_DIMENSIONS")
            im.close();good+=1
        except ValueError:
            limited+=1
        except Exception:
            failed+=1
    need(good+limited+failed==688,"RESULT_COUNT")
    print(json.dumps(dict(packet_pins_verified=4,reviewer_packets=2,media_integrity_verified=688,display_decode_ok=good,display_limited=limited,display_failed=failed,gui_module_importable=gui_import,graphical_session_env_present=bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")),elapsed_seconds=round(time.monotonic()-start,3),independent_reviewers_provisioned=False,independent_reviews_completed=0,holdout_used=False,scientific_release=False,network_viewer_created=False),sort_keys=True))
def worker():
    stage="source";result={}
    with (JOB/"worker.lock").open("a") as own:
        fcntl.flock(own,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS)<t.DEADLINE,"DEADLINE")
            os.umask(0o077);publish("RUNNING")
            acquire();stage="local_media_readiness"
            py=R/"archive-decode-v1"/"venv"/"bin"/"python";need(py.is_file(),"RUNTIME")
            env={k:os.environ[k] for k in ("PATH","HOME","LANG","LC_ALL","DISPLAY","WAYLAND_DISPLAY") if k in os.environ};env["PYTHONNOUSERSITE"]="1"
            p=subprocess.run([str(py),str(JOB/"worker.py"),"--compare"],cwd=str(JOB),env=env,capture_output=True,text=True,timeout=240)
            need(p.returncode==0 and len(p.stdout)<4096,"LOCAL_CHECK_PROCESS")
            result=json.loads(p.stdout)
            need(result["media_integrity_verified"]==688 and result["independent_reviews_completed"]==0,"RECEIPT")
            publish("LOCAL_MEDIA_READINESS_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("LOCAL_MEDIA_READINESS_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("LOCAL_MEDIA_READINESS_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
