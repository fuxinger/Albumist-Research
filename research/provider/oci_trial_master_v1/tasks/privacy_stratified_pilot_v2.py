"""Separate local group-stratified privacy diagnostic sample, no admission or pixel access."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"privacy-stratified-pilot-v2"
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
    out=dict(schema="albumist-privacy-stratified-pilot-v2",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-privacy-stratified-pilot-v2.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private privacy-stratified pilot aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-privacy-stratified-pilot-v2-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    import collections,hmac,secrets
    retained=R/"t03-cross-split-review-v1"/"retained-devval-candidates.jsonl"
    privacy=R/"t02-corpus-admission-audit-v1"/"rights-privacy-review-candidates.jsonl"
    prior=R/"blind-reference-packet-v1"/"local-coordinator-mapping.json"
    pins={retained:"a68e75edcd17d6800c6f25ed6be8bdccf1edc8963b11743beb510197498526db",privacy:"8719b02c46a4e00b17d86851bf2de3c951fc10a428836105ce45a1aa38541579",prior:"661264c5caff41b98774dcd48b43648dc8ecc2acd6a999b2b3535b14236da902"}
    need(all(p.is_file() and not p.is_symlink() and digest(p)==sha for p,sha in pins.items()),"INPUT_PINS")
    def rows(p):
        with p.open("rb") as f:
            for line in f:yield json.loads(line)
    def key(*parts):return hashlib.sha256(json.dumps(["privacy-pilot-20261212",*parts],sort_keys=True).encode()).hexdigest()
    def sample(data,cap):
        strata=collections.defaultdict(dict);counts=collections.Counter()
        for h,x in data.items():
            s=(x["split"],x["source"],tuple(x["flags"]),x["prior"])
            g=x["group"];counts[s]+=1
            by=strata[s]
            if g not in by or key(h)<key(by[g]):by[g]=h
        selected={}
        for s,by in sorted(strata.items()):
            take=sorted(by.values(),key=lambda h:key(s,h))[:cap]
            selected[s]=take
        return selected,counts,{s:len(by) for s,by in strata.items()}
    # Explicit counterexample: flagged, previously unselected photo must not be
    # excluded; repeated group cannot dominate one stratum; unmarked != clear.
    fixture={"a":dict(split="dev",source="fixture",flags=["person"],prior=False,group="g1"),
             "b":dict(split="dev",source="fixture",flags=[],prior=False,group="g2"),
             "c":dict(split="dev",source="fixture",flags=["person"],prior=True,group="g3"),
             "d":dict(split="dev",source="fixture",flags=["person"],prior=False,group="g1")}
    z,n,g=sample(fixture,1)
    need(len(z)==3 and sum(map(len,z.values()))==3,"FIXTURE_STRATA")
    need(any(s[2]==("person",) and not s[3] and v for s,v in z.items()),"FIXTURE_FLAGGED")
    need(any(not s[2] and not s[3] and v==["b"] for s,v in z.items()),"FIXTURE_UNMARKED")
    need(z==sample(dict(reversed(list(fixture.items()))),1)[0],"FIXTURE_ORDER")
    need(sum(n.values())==4 and sum(g.values())==3,"FIXTURE_DENOMINATORS")
    prior_obj=json.loads(prior.read_text());prior_media={h for item in prior_obj.values() if item["context"].get("flags") is not None for h in item["media_sha256"]}
    rg={}
    for x in rows(retained):
        h=x["sha256"];need(x["proposed_split"] in ("dev","validation") and x["admitted"] is False and h not in rg,"RETAINED")
        rg[h]=(x["proposed_split"],x["group"])
    need(len(rg)==21828,"RETAINED_COUNT")
    data={}
    for x in rows(privacy):
        h=x["sha256"]
        if h not in rg:continue
        need(h not in data and x["split"]==rg[h][0] and x["admitted"] is False,"PRIVACY_JOIN")
        flags=x["devval_label_flags"]
        need(isinstance(flags,list) and len(flags)==len(set(flags)) and set(flags)<={"person","document","sensitive_context"},"FLAGS")
        need(x["source"]=="Google Crowdsource Open Images Extended","SOURCE")
        data[h]=dict(split=x["split"],source=x["source"],flags=sorted(flags),prior=h in prior_media,group=rg[h][1])
    need(set(data)==set(rg),"PRIVACY_COVERAGE")
    # Diagnostic stratified group sample; no prevalence claim and no global
    # clearance. Different strata can share a connected group, report overlap.
    selected,counts,groups=sample(data,40)
    media=[h for hs in selected.values() for h in hs]
    need(len(media)==len(set(media)) and 0<len(media)<=1280,"SAMPLE_BOUND")
    need(all(s[0] in ("dev","validation") and len(v)==min(40,groups[s]) for s,v in selected.items()),"SAMPLE_COVERAGE")
    need(any(not data[h]["prior"] and data[h]["flags"] for h in media) and any(not data[h]["prior"] and not data[h]["flags"] for h in media),"NEW_RISK_COVERAGE")
    keybytes=secrets.token_bytes(32)
    def token(slot,h):
        return hmac.new(keybytes,json.dumps(["privacy-pilot-v2",slot,h],separators=(",",":")).encode(),hashlib.sha256).hexdigest()
    maps={};packets={}
    for slot in ("A","B"):
        maps[slot]={token(slot,h):dict(media_sha256=h,**data[h]) for h in media}
        packets[slot]=dict(schema="albumist-local-privacy-pilot-v2",reviewer_slot=slot,status="PENDING_INDEPENDENT_REVIEW",items=[dict(review_id=k,kind="privacy",question="Visual privacy for stated local research: clear; restricted; uncertain") for k in sorted(maps[slot],key=lambda k:key(slot,k))],decisions=None)
    need(not set(maps["A"])&set(maps["B"]),"TOKEN_ISOLATION")
    need({x["media_sha256"] for x in maps["A"].values()}==set(media)=={x["media_sha256"] for x in maps["B"].values()},"PACKET_MEDIA")
    def write(n,obj):
        p=JOB/n
        with p.open("x",encoding="utf-8") as f:json.dump(obj,f,sort_keys=True,ensure_ascii=False);f.write("\n");f.flush();os.fsync(f.fileno())
        p.chmod(0o400);return digest(p)
    local={"A":write("reviewer-A.json",packets["A"]),"B":write("reviewer-B.json",packets["B"]),"mapping":write("local-coordinator-mapping.json",maps)}
    details=[]
    for s,hs in sorted(selected.items()):
        details.append(dict(split=s[0],source=s[1],flags=list(s[2]),prior=s[3],eligible_rows=counts[s],eligible_groups=groups[s],sample_rows=len(hs)))
    local["strata"]=write("strata-denominators.json",details)
    distinct=len({data[h]["group"] for h in media})
    print(json.dumps(dict(objects_processed=len(data),tested_real_dev_images=0,synthetic_controls=5,eligible_strata=len(selected),review_items_per_reviewer=len(media),reviewer_packets=2,previously_unselected_rows=sum(not data[h]["prior"] for h in media),previously_unselected_flagged=sum(not data[h]["prior"] and bool(data[h]["flags"]) for h in media),previously_unselected_unflagged=sum(not data[h]["prior"] and not data[h]["flags"] for h in media),sampled_flagged=sum(bool(data[h]["flags"]) for h in media),sampled_unflagged=sum(not data[h]["flags"] for h in media),distinct_sample_groups=distinct,additional_rows_in_shared_groups=len(media)-distinct,source_count=len({x["source"] for x in data.values()}),local_packet_digests=local,source_pins_verified=len(pins),holdout_used=False,scientific_release=False,independent_reviews_completed=0,scope="Independent group-stratified privacy sample from retained dev/val metadata; flagged/unflagged and previous selection status. No visual review, prevalence estimate, admission, live reviewer access or export."),sort_keys=True))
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
            publish("PRIVACY_STRATIFIED_PILOT_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("PRIVACY_STRATIFIED_PILOT_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("PRIVACY_STRATIFIED_PILOT_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
