"""Prepare local blinded independent review packets, no admission or visual inspection."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"blind-reference-packet-v1"
NAME="extended-crowdsourced-images-0.tar.gz"
SIZE=6445457585
SHA="007fee21b120030672586b4165ad0d3b85f3fec14c3a8042446cc54bc557b501"
MAX_EXPANDED=40*1024**3
MAX_MEMBERS=250000
MAX_MEMBER=128*1024**2
MAX_META=65536
HARD_SECONDS=1500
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
    out=dict(schema="albumist-blind-reference-packet-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-blind-reference-packet-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private local blind reference packet aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-blind-reference-packet-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    import collections
    group=R/"t03-cross-split-review-v1"
    pair=R/"t03-dev-pair-adjudication-prep-v1"/"dev-pair-review-candidates.jsonl"
    cross=group/"cross-split-edge-review.jsonl"
    retained=group/"retained-devval-candidates.jsonl"
    refs=group/"retained-devval-reference-candidates.jsonl"
    privacy=R/"t02-corpus-admission-audit-v1"/"rights-privacy-review-candidates.jsonl"
    inat=R/"t02-inaturalist-source-review-v1"/"source-review-candidates.jsonl"
    pins={pair:"336a5187224559cc54c7ee4a89516dc937f81bfb40d044dfbd8bad891913fa27",cross:"8d75cd07168dbf878f0e53165589bbd260d124981cbb524cdbce614a51851889",retained:"a68e75edcd17d6800c6f25ed6be8bdccf1edc8963b11743beb510197498526db",refs:"76a90bf300c9ee2377d2510f5da7aefcba773b9fe9094dff8db23695fc7a84c2",privacy:"8719b02c46a4e00b17d86851bf2de3c951fc10a428836105ce45a1aa38541579",inat:"e54922bc582ef35e9b83a0927bcbe5d3e07c9a14b7632befc3eda5a73a786fac"}
    need(all(p.is_file() and not p.is_symlink() and digest(p)==sha for p,sha in pins.items()),"INPUT_PINS")
    def rows(p):
        with p.open("rb") as f:
            for line in f:yield json.loads(line)
    def stable(*parts):return hashlib.sha256(("albumist-blind-review-v1:"+":".join(parts)).encode()).hexdigest()
    rg={}
    for x in rows(retained):
        h=x["sha256"];need(x["proposed_split"] in ("dev","validation") and x["admitted"] is False and h not in rg,"RETAINED");rg[h]=x
    need(len(rg)==21828,"RETAINED_COUNT")
    # Keep one local source mapping; no media or identifiers published.
    # Reviews contain no model score, predicted label, reference answer,
    # split, risk flags or stratum. Independent A/B order differs.
    keys={};private={};images=set();counts=collections.Counter()
    def add(kind,hashes,question,truth_context):
        token=stable(kind,*hashes,question);need(token not in keys,"DUPLICATE_REVIEW")
        keys[token]={"review_id":token,"kind":kind,"question":question,"media_count":len(hashes)}
        private[token]={"media_sha256":hashes,"context":truth_context}
        images.update(hashes);counts[kind]+=1
    seen=set()
    for x in rows(pair):
        a,b=sorted((x["left"],x["right"]));need(a!=b and x["truth"] is None,"PAIR_ROW")
        k=(a,b)
        if k not in seen:
            seen.add(k);add("pair",[a,b],"same capture/edit; distinct capture same scene; distinct unrelated; unknown",{"stratum":x["stratum"],"review_state":"pending","source":"development_only"})
    original_pairs=counts["pair"];cross_added=0;cross_sealed=0
    for x in rows(cross):
        if "holdout_provisional" in (x["left_split"],x["right_split"]):cross_sealed+=1;continue
        need({x["left_split"],x["right_split"]}=={"dev","validation"},"CROSS_SPLIT")
        a,b=sorted((x["left"],x["right"]))
        if (a,b) not in seen:
            seen.add((a,b));add("pair",[a,b],"same capture/edit; distinct capture same scene; distinct unrelated; unknown",{"source":"cross_dev_validation","review_state":"pending"});cross_added+=1
    need(original_pairs<=220 and original_pairs>0 and cross_sealed==23,"PAIR_COUNT")
    # Predeclared small pilot: one candidate per connected group and five groups
    # per sign/gallery where available. Pilot counts never establish sufficiency.
    chosen=set();gallery_count=0;short=0
    for x in rows(refs):
        need(x["split"] in ("dev","validation") and x["admitted"] is False,"REF_ROW")
        gallery_count+=1;m=x["concept_id"];name=x["concept_name"]
        for key in ("positive","negative"):
            hs=x[key];by={}
            for h in hs:
                need(h in rg and rg[h]["proposed_split"]==x["split"],"REF_SPLIT")
                g=rg[h]["group"]
                if g not in by or stable(m,h)<stable(m,by[g]):by[g]=h
            take=sorted(by.values(),key=lambda h:stable(m,x["split"],key,h))[:5]
            short+=int(len(take)<5)
            for h in take:
                k=(m,h)
                if k not in chosen:
                    chosen.add(k);add("concept",[h],"Is this concept visibly present? "+name+" | present; absent; uncertain",{"concept_id":m,"original_reference":key,"split":x["split"],"review_state":"pending"})
    need(gallery_count==120,"GALLERIES")
    # Every distinct selected corpus image receives a separate privacy question.
    # Retain risk flags solely in the coordinator mapping; no inference from
    # absence of a flag. Exclude all holdout images from these packets.
    priv={}
    for x in rows(privacy):
        h=x["sha256"]
        if h in images:
            need(x["split"] in ("dev","validation") and x["admitted"] is False,"PRIVACY_SPLIT");priv[h]=x
    need(set(priv)==images,"PRIVACY_COVERAGE")
    for h in sorted(priv):
        add("privacy",[h],"Visual privacy: clear for stated local research; restricted or sensitive; uncertain",{"flags":priv[h]["devval_label_flags"],"review_state":"pending"})
    # External source candidates stay separate; no evaluation or holdout scoring.
    for x in rows(inat):
        h=x["sha256"];need(x["admitted"] is False and h not in priv,"INAT_ROW")
        add("external_visibility",[h],"Visible primary subject: bird; insect; plant; other; uncertain. Visual privacy: clear; restricted; uncertain",{"source":"inaturalist_candidate","review_state":"pending"})
    need(counts["external_visibility"]==44,"INAT_COUNT")
    # Access remains on the existing local filesystem only. No UI publication,
    # thumbnails, scores, names, source identifiers or image hashes exported.
    def write(name,obj):
        p=JOB/name
        with p.open("x",encoding="utf-8") as f:json.dump(obj,f,sort_keys=True,ensure_ascii=False);f.write("\n");f.flush();os.fsync(f.fileno())
        p.chmod(0o400);return digest(p)
    pa=sorted(keys,key=lambda k:stable("reviewer-A",k));pb=sorted(keys,key=lambda k:stable("reviewer-B",k))
    need(set(pa)==set(pb)==set(private) and pa!=pb,"BLIND_ORDER")
    receipt={}
    for label,order in (("A",pa),("B",pb)):
        receipt[label]=write("reviewer-"+label+".json",{"schema":"albumist-blind-local-review-v1","reviewer_slot":label,"items":[keys[k] for k in order],"decisions":None,"status":"PENDING_INDEPENDENT_REVIEW"})
    receipt["private_mapping"]=write("local-coordinator-mapping.json",private)
    receipt["protocol"]=write("review-protocol.json",{"require_distinct_independent_reviewers":True,"no_scores_or_original_labels_visible":True,"unknown_or_disagreement":"independent adjudication; no automatic pass","review_evidence_required":True,"media_resolver":"local authorized object access only; no external image transfer","pilot_only":True,"scientific_admission":False})
    print(json.dumps({"objects_processed":len(rg),"tested_real_dev_images":0,"review_items":len(keys),"review_items_by_kind":dict(counts),"unique_local_media":len(images),"reviewer_packets":2,"original_dev_pairs":original_pairs,"cross_devval_pairs_added":cross_added,"holdout_connected_edges_sealed":cross_sealed,"provisional_galleries":gallery_count,"pilot_strata_below_five":short,"source_pins_verified":len(pins),"local_packet_digests":receipt,"holdout_used":False,"scientific_release":False,"independent_reviews_completed":0,"scope":"Local blinded review preparation; no visual inspection, scientific admission or data export. Separate independent assessments and authorized local image access remain required."},sort_keys=True))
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
            need(result.get("objects_processed",0)==21828 and result.get("holdout_used") is False,"RECEIPT")
            publish("BLIND_REFERENCE_PACKET_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("BLIND_REFERENCE_PACKET_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("BLIND_REFERENCE_PACKET_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
