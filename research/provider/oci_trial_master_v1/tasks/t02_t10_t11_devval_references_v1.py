"""T02/T10/T11 real development and validation reference feasibility, no holdout or model scoring."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"t02-t10-t11-devval-references-v1"
NAME="extended-crowdsourced-images-0.tar.gz"
SIZE=6445457585
SHA="007fee21b120030672586b4165ad0d3b85f3fec14c3a8042446cc54bc557b501"
MAX_EXPANDED=40*1024**3
MAX_MEMBERS=250000
MAX_MEMBER=128*1024**2
MAX_META=65536
HARD_SECONDS=900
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
    out=dict(schema="albumist-t02-t10-t11-devval-references-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-t02-t10-t11-devval-references-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private dev/validation exact-concept reference aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-t02-t10-t11-devval-references-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
        porcelain.push(str(repo),t.REMOTE,refspecs=[t.BRANCH+b":"+ref],ssh_command=t.SSH)
        client,path=get_transport_and_path(t.REMOTE,ssh_command=t.SSH)
        need(client.get_refs(path).get(ref)==commit,"REPORT_READBACK")



EX=R/"archive-extract-v1"
DEC=R/"archive-decode-v1"
GROUP=R/"archive-groups-v1"
DEC_SHA="18aa73e4638ff859a12d63912ea855d61dec171e324bf4b835eb296f2133d55d"
# Predeclared development-only technical regression, not an Albumist model arm.
# Choose one deterministic real file per provisional dev group; max 512 groups.
# Expected truth: unchanged previously decoded JPEG valid; deterministic
# signature damage and 50% truncation invalid. Preserve failed arms.
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024**2),b""):h.update(b)
    return h.hexdigest()
def compare():
    import csv,collections
    refdir=R/"archive-reference-v1";rp=refdir/"reference-candidates.jsonl";cp=refdir/"classes.csv"
    gp=GROUP/"grouped-provisional.jsonl"
    need(digest(gp)=="9ddb9b5f25c8c4cde209d32b5fb14c702844838ce0c86f040906d00654f12cda" and digest(rp)=="6d7a1318029650236936a23aa2bcb154f227d95af4d1bf231d0def0af4b509a6" and digest(cp)=="6301d51a91632a2199060d3a0c8cd70904c95863f6867a5a7c4d24a031ee4062","INPUT_PINS")
    splits={};gcounts=collections.Counter();by_hash={}
    for line in gp.open("rb"):
        x=json.loads(line);h=x["sha256"];g=x["group"];s=x["split"]
        need(h not in by_hash and x["admitted"] is False and s in ("dev","validation","holdout_provisional"),"GROUP_ROW")
        by_hash[h]=(g,s);gcounts[s]+=1
    need(len(by_hash)==31902 and gcounts["dev"]==16279 and gcounts["validation"]==6244 and gcounts["holdout_provisional"]==9379,"GROUP_COUNTS")
    names={}
    with cp.open(encoding="utf-8-sig",newline="") as f:
        for mid,name in csv.reader(f):need(mid not in names and bool(name.strip()),"ONTOLOGY");names[mid]=name.strip()
    aliases=collections.Counter(n.casefold() for n in names.values())
    refs=collections.defaultdict(list);groups=collections.defaultdict(set);counts=collections.Counter();seen=set()
    # Do not inspect holdout labels beyond the hash/split key. Unknown is never negative.
    for line in rp.open("rb"):
        x=json.loads(line);h=x["sha256"];g,s=by_hash[h]
        if s=="holdout_provisional":continue
        label=x["label"];votes=x["votes"]
        need((h,label) not in seen and votes in ([0],[1],[0,1]),"LABEL_ROW");seen.add((h,label))
        if votes==[0,1]:counts[s+"_conflicts"]+=1;continue
        v=votes[0];counts[s+("_positive" if v else "_negative")]+=1
        if label not in names:counts[s+"_unmapped"]+=1;continue
        refs[(label,s,v)].append(h);groups[(label,s,v)].add(g)
    # Strictly exclude within-group conflicting votes for the same concept from reference group support.
    clean={}
    for mid in sorted(names):
        for s in ("dev","validation"):
            overlap=groups[(mid,s,0)]&groups[(mid,s,1)]
            for v in (0,1):clean[(mid,s,v)]=groups[(mid,s,v)]-overlap
            counts[s+"_conflicting_label_groups"]+=len(overlap)
    supported=[mid for mid,name in names.items() if aliases[name.casefold()]==1 and all(len(clean[(mid,s,v)])>=5 for s in ("dev","validation") for v in (0,1))]
    counts["supported_classes"]=len(supported)
    out=JOB/"devval-concept-references.jsonl.partial";included=collections.Counter();sizes=[]
    with out.open("xb") as log:
        for mid in sorted(supported):
            for s in ("dev","validation"):
                pos=sorted(h for h in refs[(mid,s,1)] if by_hash[h][0] in clean[(mid,s,1)])
                neg=sorted(h for h in refs[(mid,s,0)] if by_hash[h][0] in clean[(mid,s,0)])
                need(not set(pos)&set(neg),"LABEL_OVERLAP")
                record={"concept_id":mid,"concept_name":names[mid],"split":s,"positive":pos,"negative":neg,"positive_groups":len(clean[(mid,s,1)]),"negative_groups":len(clean[(mid,s,0)]),"reference_state":"PENDING_PROTOCOL_REVIEW","scope":"T02 image-level and T10/T11 exact-concept proxy, not personal preference or free-form relevance"}
                log.write((json.dumps(record,sort_keys=True)+"\n").encode())
                included[s+"_positive"]+=len(pos);included[s+"_negative"]+=len(neg);sizes.append(len(pos)+len(neg))
        log.flush();os.fsync(log.fileno())
    sha=digest(out);out.chmod(0o400);os.rename(out,JOB/"devval-concept-references.jsonl")
    result={"tested_real_dev_images":16279,"validation_images":6244,"known_label_counts":dict(counts),"eligible_provisional_classes_dev_validation":len(supported),"gallery_count":len(sizes),"gallery_min":min(sizes) if sizes else 0,"gallery_max":max(sizes) if sizes else 0,"included_label_assignments":dict(included),"reference_manifest_sha256":sha,"holdout_used":False,"scientific_release":False,"scope":"Development and validation candidate labels for T02 and exact concept T10/T11, unknown omitted and contradictory group labels excluded; no model scoring or independent reference review"}
    print(json.dumps(result,sort_keys=True))
def worker():
    stage="preflight";result={}
    with (JOB/"worker.lock").open("a") as own:
        fcntl.flock(own,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            need(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS)<t.DEADLINE,"DEADLINE")
            os.umask(0o077)
            need(shutil.disk_usage(JOB).free>=11*1024**3,"DISK_RESERVE")
            need(read_json(DEC/"status.json").get("status")=="DECODE_VERIFIED","DECODE_STATE")
            need(read_json(GROUP/"status.json").get("status")=="PROVISIONAL_GROUPS_VERIFIED","GROUP_STATE")
            py=DEC/"venv"/"bin"/"python";need(py.is_file(),"RUNTIME")
            publish("RUNNING");stage="comparison"
            env={k:os.environ[k] for k in ("PATH","HOME","LANG","LC_ALL") if k in os.environ};env["PYTHONNOUSERSITE"]="1"
            p=subprocess.run([str(py),str(JOB/"worker.py"),"--compare"],cwd=str(JOB),env=env,capture_output=True,text=True,timeout=HARD_SECONDS-90)
            need(p.returncode==0 and len(p.stdout)<8192,"COMPARISON_PROCESS")
            result=json.loads(p.stdout)
            need(result.get("tested_real_dev_images",0)==16279 and result.get("holdout_used") is False,"RECEIPT")
            publish("T02_T10_T11_REFERENCE_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("T02_T10_T11_REFERENCE_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("T02_T10_T11_REFERENCE_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
