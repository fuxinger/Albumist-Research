"""Offline typed reviewer contract controls on invented inputs only."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"typed-review-contract-controls-v1"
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
    out=dict(schema="albumist-typed-review-contract-controls-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-typed-review-contract-controls-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private typed reviewer contract control evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-typed-review-contract-controls-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    import sqlite3,types,copy
    # Invented identities/packets only. Authentication and actual local media
    # isolation are NOT implemented or claimed by this offline contract.
    choices={"concept":frozenset(("present","absent","uncertain")),
             "pair":frozenset(("same_capture_edit","distinct_capture_same_scene","distinct_unrelated","unknown")),
             "privacy":frozenset(("clear","restricted","uncertain"))}
    def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)
    def pin(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
    def unique_pairs(pairs):
        x={}
        for k,v in pairs:
            need(k not in x,"DUPLICATE_KEY");x[k]=v
        return x
    def answer(kind,v):
        if kind=="external_visibility":
            need(type(v) is dict and set(v)=={"subject","privacy"} and type(v["subject"]) is str and type(v["privacy"]) is str,"ANSWER_TYPE")
            need(v["subject"] in {"bird","insect","plant","other","uncertain"} and v["privacy"] in choices["privacy"],"ANSWER_VALUE")
        else:
            need(kind in choices and type(v) is str and v in choices[kind],"ANSWER_VALUE")
    class Contract:
        def __init__(self,db,packets):
            self.db=db
            # Trusted server-owned configuration; no caller-supplied expected set.
            self.packets=types.MappingProxyType({r:types.MappingProxyType(dict(p)) for r,p in packets.items()})
            db.execute("CREATE TABLE receipts (reviewer TEXT NOT NULL, packet TEXT NOT NULL, protocol TEXT NOT NULL, digest TEXT NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(reviewer,packet,protocol))")
            db.commit()
        def accept(self,authenticated_reviewer,packet,protocol,raw):
            need(authenticated_reviewer in self.packets and protocol=="fixture-review-v2","IDENTITY_OR_PROTOCOL")
            expected=self.packets[authenticated_reviewer]
            need(packet==pin(dict(expected)),"PACKET_PIN")
            need(type(raw) is str and len(raw)<=65536,"BODY_BOUND")
            submitted=json.loads(raw,object_pairs_hook=unique_pairs)
            need(type(submitted) is dict and set(submitted)==set(expected),"TOKEN_SCOPE")
            for k,v in submitted.items():answer(expected[k],v)
            record=dict(reviewer=authenticated_reviewer,packet=packet,protocol=protocol,answers=submitted)
            h=pin(record)
            try:
                with self.db:self.db.execute("INSERT INTO receipts VALUES (?,?,?,?,?)",(authenticated_reviewer,packet,protocol,h,canonical(record)))
            except sqlite3.IntegrityError:raise AuditError("REPLAY_OR_SECOND_SUBMISSION")
            return h
    A={"a1":"concept","a2":"pair","a3":"privacy","a4":"external_visibility"}
    B={"b1":"concept","b2":"pair","b3":"privacy","b4":"external_visibility"}
    va={"a1":"present","a2":"same_capture_edit","a3":"restricted","a4":{"subject":"bird","privacy":"uncertain"}}
    vb={"b1":"absent","b2":"distinct_capture_same_scene","b3":"clear","b4":{"subject":"plant","privacy":"restricted"}}
    db=sqlite3.connect(":memory:");contract=Contract(db,{"A":A,"B":B});pa,pb=pin(A),pin(B);checks=[]
    def reject(name,fn,code):
        try:fn()
        except AuditError as e:need(str(e)==code,"WRONG_REJECTION");checks.append(name);return
        raise AuditError("EXPECTED_REJECTION")
    def submit(v,r="A",p=pa,protocol="fixture-review-v2"):return contract.accept(r,p,protocol,canonical(v))
    reject("wrong_packet",lambda:submit(vb,p=pb),"PACKET_PIN")
    reject("other_reviewer_tokens",lambda:submit(vb),"TOKEN_SCOPE")
    reject("unknown_identity",lambda:submit(va,r="C"),"IDENTITY_OR_PROTOCOL")
    reject("wrong_protocol",lambda:submit(va,protocol="fixture-v1"),"IDENTITY_OR_PROTOCOL")
    reject("missing_token",lambda:submit({k:v for k,v in va.items() if k!="a4"}),"TOKEN_SCOPE")
    reject("extra_token",lambda:submit(dict(va,a5="present")),"TOKEN_SCOPE")
    reject("concept_category",lambda:submit(dict(va,a1="clear")),"ANSWER_VALUE")
    reject("pair_category",lambda:submit(dict(va,a2="present")),"ANSWER_VALUE")
    reject("privacy_category",lambda:submit(dict(va,a3="absent")),"ANSWER_VALUE")
    reject("external_missing_privacy",lambda:submit(dict(va,a4={"subject":"bird"})),"ANSWER_TYPE")
    reject("external_invalid_privacy",lambda:submit(dict(va,a4={"subject":"bird","privacy":"present"})),"ANSWER_VALUE")
    reject("duplicate_json_key",lambda:contract.accept("A",pa,"fixture-review-v2",'{"a1":"present","a1":"absent"}'),"DUPLICATE_KEY")
    ha=submit(va);need(ha==pin(dict(reviewer="A",packet=pa,protocol="fixture-review-v2",answers=va)),"RECEIPT_PIN");checks.append("valid_typed_A")
    reject("identical_replay",lambda:submit(va),"REPLAY_OR_SECOND_SUBMISSION")
    reject("changed_replay",lambda:submit(dict(va,a1="absent")),"REPLAY_OR_SECOND_SUBMISSION")
    hb=submit(vb,r="B",p=pb);need(ha!=hb,"RECEIPT_SCOPE");checks.append("valid_typed_B")
    need(db.execute("SELECT COUNT(*) FROM receipts").fetchone()[0]==2,"ATOMIC_COUNT");checks.append("atomic_unique_receipts")
    need(db.execute("SELECT digest FROM receipts WHERE reviewer='A'").fetchone()[0]==ha,"IMMUTABLE_FIRST");checks.append("first_receipt_unchanged")
    # Unknown, disagreement and agreement are never automatic clearance.
    def disposition(kind,a,b):
        answer(kind,a);answer(kind,b)
        unknown={"uncertain","unknown"}
        uncertain=(any(v in unknown for v in a.values()) or any(v in unknown for v in b.values())) if kind=="external_visibility" else a in unknown or b in unknown
        return "needs_adjudication" if a!=b or uncertain else "agreement_not_admission"
    need(disposition("privacy","uncertain","uncertain")=="needs_adjudication" and disposition("pair","unknown","unknown")=="needs_adjudication","UNKNOWN");checks.append("unknown_blocked")
    need(disposition("privacy","clear","restricted")=="needs_adjudication" and disposition("concept","present","present")=="agreement_not_admission","AGREEMENT");checks.append("agreement_not_admission")
    need(disposition("external_visibility",va["a4"],va["a4"])=="needs_adjudication","EXTERNAL_UNKNOWN");checks.append("external_uncertainty")
    db.close()
    print(json.dumps(dict(objects_processed=0,tested_real_dev_images=0,controls=len(checks),control_names=checks,holdout_used=False,scientific_release=False,independent_reviews_completed=0,scope="Offline generated typed reviewer-contract tests only; server-owned expected token sets, packet pin, unique transactional receipt. Real authenticated identities, local resolver and access separation remain unimplemented; no admission."),sort_keys=True))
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
            need(result.get("controls",0)==21 and result.get("holdout_used") is False,"RECEIPT")
            publish("TYPED_REVIEW_CONTRACT_CONTROLS_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("TYPED_REVIEW_CONTRACT_CONTROLS_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("TYPED_REVIEW_CONTRACT_CONTROLS_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
