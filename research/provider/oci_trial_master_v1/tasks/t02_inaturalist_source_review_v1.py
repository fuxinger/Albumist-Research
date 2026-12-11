"""Revalidate individual public CC0 iNaturalist source records, locally only."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"t02-inaturalist-source-review-v1"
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
    out=dict(schema="albumist-t02-inaturalist-source-review-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-t02-inaturalist-source-review-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private individual iNaturalist source review aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-t02-inaturalist-source-review-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    from PIL import Image,ImageFile
    import csv,collections,urllib.request,urllib.parse,PIL,warnings
    need(PIL.__version__=="13.0.0","PILLOW_PIN");Image.MAX_IMAGE_PIXELS=60_000_000;ImageFile.LOAD_TRUNCATED_IMAGES=False
    warnings.simplefilter("error",Image.DecompressionBombWarning)
    prior=R/"t02-inaturalist-reference-v1";manifest=prior/"reference-candidates.jsonl"
    need(read_json(prior/"status.json").get("status")=="T02_INDEPENDENT_SOURCE_CANDIDATES_VERIFIED" and digest(manifest)=="c738d4f5a19d32acedeefa921cece5a97e838a24c5b6e58f53a8c8092b6b1a54","SOURCE_PIN")
    cp=R/"archive-reference-v1"/"classes.csv";need(digest(cp)=="6301d51a91632a2199060d3a0c8cd70904c95863f6867a5a7c4d24a031ee4062","ONTOLOGY_PIN")
    classmap=collections.defaultdict(list)
    with cp.open(encoding="utf-8-sig",newline="") as f:
        for mid,name in csv.reader(f):classmap[name.strip().casefold()].append(mid)
    name_map={"Aves":"bird","Insecta":"insect","Plantae":"plant"}
    rows=[json.loads(line) for line in manifest.read_text().splitlines()];need(len(rows)==44,"INPUT_COUNT")
    counts=collections.Counter();mapped=collections.Counter();groups=set();seen=set()
    out=JOB/"source-review-candidates.jsonl.partial"
    with out.open("xb") as log:
        for x in rows:
            h=x["sha256"];need(re.fullmatch(r"[a-f0-9]{64}",h) and h not in seen and x["admitted"] is False,"ROW")
            seen.add(h);p=prior/"objects"/h
            need(p.is_file() and not p.is_symlink() and p.stat().st_size==x["bytes"] and digest(p)==h,"OBJECT_HASH")
            with Image.open(p,formats=["JPEG"]) as im:
                im.load();need(im.size==(x["width"],x["height"]),"DIMENSIONS")
                exif=im.getexif()
                counts["images_with_exif"]+=int(bool(exif))
                counts["images_with_gps_tag"]+=int(34853 in exif)
            counts["local_bytes_verified"]+=1
            oid=x["observation_id"];pid=x["photo_id"];tid=x["taxon_id"]
            need(all(type(v) is int and v>0 for v in (oid,pid,tid)),"SOURCE_IDS")
            time.sleep(1.05)
            rec={"sha256":h,"source_status":"PENDING","admitted":False}
            try:
                url="https://api.inaturalist.org/v1/observations/"+str(oid)
                req=urllib.request.Request(url,headers={"User-Agent":"AlbumistResearch/1.0 (bounded public CC0 reference revalidation)","Accept":"application/json"})
                with urllib.request.urlopen(req,timeout=18) as res:
                    need(urllib.parse.urlparse(res.geturl()).hostname=="api.inaturalist.org","HOST");raw=res.read(2*1024**2+1);need(len(raw)<=2*1024**2,"API_BOUND")
                y=json.loads(raw)["results"];need(len(y)==1 and y[0]["id"]==oid,"OBSERVATION_MATCH");y=y[0];counts["source_records_retrieved"]+=1
                tax=y.get("taxon") or {};uid=(y.get("user") or {}).get("id")
                photos=[a for a in y.get("photos",[]) if a.get("id")==pid]
                valid=y.get("license_code")=="cc0" and len(photos)==1 and photos[0].get("license_code")=="cc0"
                counts["both_cc0_reconfirmed"]+=int(valid)
                grade=y.get("quality_grade")=="research" and tax.get("id")==tid and tax.get("rank")=="species" and tax.get("iconic_taxon_name")==x["stratum"]
                counts["research_taxon_reconfirmed"]+=int(grade)
                community=y.get("community_taxon_id")
                if community is None:community=(y.get("community_taxon") or {}).get("id")
                counts["community_taxon_exact"]+=int(community==tid)
                group=hashlib.sha256(("albumist-inat-source-v1:"+str(uid)).encode()).hexdigest() if type(uid) is int else ""
                group_ok=group==x["source_group"] and group not in groups
                counts["source_group_reconfirmed"]+=int(group_ok)
                if valid and grade and group_ok:
                    groups.add(group)
                    counts["source_candidate_reconfirmed"]+=1
                    mid=classmap[name_map[x["stratum"]]]
                    if len(mid)==1:
                        mapped[x["stratum"]]+=1
                        rec.update(source_status="CC0_RESEARCH_TAXON_RECONFIRMED",coarse_label=mid[0],value=1,reference_state="POSITIVE_CANDIDATE_ONLY",community_taxon_exact=community==tid)
                    else:rec.update(source_status="ONTOLOGY_MAPPING_AMBIGUOUS")
                else:rec.update(source_status="SOURCE_REVIEW_REQUIRED")
            except (OSError,ValueError,TypeError,KeyError):
                counts["source_errors"]+=1
                rec.update(source_status="SOURCE_READBACK_BLOCKED")
            log.write((json.dumps(rec,sort_keys=True)+"\n").encode())
        log.flush();os.fsync(log.fileno())
    sha=digest(out);out.chmod(0o400);os.rename(out,JOB/"source-review-candidates.jsonl")
    result={"tested_real_dev_images":44,"input_source_candidates":44,"checks":dict(counts),"coarse_positive_candidate_counts":dict(mapped),"coarse_positive_candidates":sum(mapped.values()),"unique_reconfirmed_source_groups":len(groups),"reference_review_manifest_sha256":sha,"holdout_used":False,"scientific_release":False,"independent_source_holdout_verified":False,"visual_privacy_review_complete":False,"scope":"Individual source readback and local byte/EXIF verification only; coarse positive labels, no invented negatives, no human reference or privacy approval"}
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
            need(result.get("tested_real_dev_images",0)==44 and result.get("holdout_used") is False,"RECEIPT")
            publish("T02_INATURALIST_SOURCE_REVIEW_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("T02_INATURALIST_SOURCE_REVIEW_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("T02_INATURALIST_SOURCE_REVIEW_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
