"""Fresh internal dev/validation proposal and exact existing KonIQ ZIP metadata reconciliation."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"t02-t04-reference-reconcile-v2"
NAME="extended-crowdsourced-images-0.tar.gz"
SIZE=6445457585
SHA="007fee21b120030672586b4165ad0d3b85f3fec14c3a8042446cc54bc557b501"
MAX_EXPANDED=40*1024**3
MAX_MEMBERS=250000
MAX_MEMBER=128*1024**2
MAX_META=65536
HARD_SECONDS=1200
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
    out=dict(schema="albumist-t02-t04-reference-reconcile-v2",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-t02-t04-reference-reconcile-v2.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private fresh internal split and rated archive aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-t02-t04-reference-reconcile-v2-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    import csv,collections,zipfile,stat,PIL,warnings,math
    need(PIL.__version__=="13.0.0","PILLOW_PIN");Image.MAX_IMAGE_PIXELS=60_000_000;ImageFile.LOAD_TRUNCATED_IMAGES=False
    warnings.simplefilter("error",Image.DecompressionBombWarning)
    gp=R/"t03-credit-phash-group-audit-v1"/"conservative-groups.jsonl";rp=R/"archive-reference-v1"/"reference-candidates.jsonl";cp=R/"archive-reference-v1"/"classes.csv"
    pins={gp:"f1a6900534286789729ac4e927f4be17ed57fdeabe9184586faaf12ec4b63b0d",rp:"6d7a1318029650236936a23aa2bcb154f227d95af4d1bf231d0def0af4b509a6",cp:"6301d51a91632a2199060d3a0c8cd70904c95863f6867a5a7c4d24a031ee4062"}
    need(all(p.is_file() and not p.is_symlink() and digest(p)==sha for p,sha in pins.items()),"INPUT_PINS")
    allh={};components=collections.defaultdict(list)
    for line in gp.open("rb"):
        x=json.loads(line);h=x["sha256"];need(h not in allh and x["admitted"] is False,"GROUP_ROW");allh[h]=x;components[x["group"]].append(h)
    need(len(allh)==31902 and len(components)==3037,"GROUP_COUNTS")
    # New internal dev/validation candidate split: only groups containing no prior
    # provisional holdout images. Assignment uses a fixed hash, never labels.
    # Previous split/history retained; no holdout reallocation or claim of admission.
    proposed={};ns=collections.Counter();gs=collections.Counter();excluded=0
    p=JOB/"internal-devval-candidates.jsonl.partial"
    with p.open("xb") as f:
        for g,hs in sorted(components.items()):
            old={allh[h]["original_split"] for h in hs}
            if "holdout_provisional" in old or any(not allh[h]["credit_present"] for h in hs):
                excluded+=len(hs);continue
            need(old<= {"dev","validation"},"OLD_SPLIT")
            s="dev" if int(hashlib.sha256(("albumist-credit-devval-v2:"+g).encode()).hexdigest()[:16],16)%100<70 else "validation"
            gs[s]+=1;ns[s]+=len(hs)
            for h in hs:
                proposed[h]=(g,s)
                f.write((json.dumps({"sha256":h,"group":g,"original_split":allh[h]["original_split"],"proposed_split":s,"admitted":False},sort_keys=True)+"\n").encode())
        f.flush();os.fsync(f.fileno())
    sh=digest(p);p.chmod(0o400);os.rename(p,JOB/"internal-devval-candidates.jsonl")
    names={}
    with cp.open(encoding="utf-8-sig",newline="") as f:
        for mid,name in csv.reader(f):names[mid]=name.strip()
    aliases=collections.Counter(n.casefold() for n in names.values());groups=collections.defaultdict(set);refs=collections.defaultdict(list)
    for line in rp.open("rb"):
        x=json.loads(line);h=x["sha256"]
        if h not in proposed or len(x["votes"])!=1:continue
        g,s=proposed[h];mid=x["label"];v=x["votes"][0]
        if mid in names and v in (0,1):groups[(mid,s,v)].add(g);refs[(mid,s,v)].append(h)
    clean={};conf=collections.Counter()
    for mid in sorted(names):
        for s in ("dev","validation"):
            overlap=groups[(mid,s,0)]&groups[(mid,s,1)]
            for v in (0,1):clean[(mid,s,v)]=groups[(mid,s,v)]-overlap
            conf[s]+=len(overlap)
    supported=[m for m,n in names.items() if aliases[n.casefold()]==1 and all(len(clean[(m,s,v)])>=5 for s in ("dev","validation") for v in (0,1))]
    rf=JOB/"internal-devval-reference-candidates.jsonl.partial";included=collections.Counter()
    with rf.open("xb") as f:
        for m in sorted(supported):
            for s in ("dev","validation"):
                pos=sorted(h for h in refs[(m,s,1)] if proposed[h][0] in clean[(m,s,1)])
                neg=sorted(h for h in refs[(m,s,0)] if proposed[h][0] in clean[(m,s,0)])
                need(not set(pos)&set(neg),"LABEL_OVERLAP")
                f.write((json.dumps({"concept_id":m,"concept_name":names[m],"split":s,"positive":pos,"negative":neg,"reference_state":"PENDING_INDEPENDENT_REVIEW","admitted":False},sort_keys=True)+"\n").encode())
                included[s+"_positive"]+=len(pos);included[s+"_negative"]+=len(neg)
        f.flush();os.fsync(f.fileno())
    rsha=digest(rf);rf.chmod(0o400);os.rename(rf,JOB/"internal-devval-reference-candidates.jsonl")
    refs_result={"proposed_images":dict(ns),"proposed_groups":dict(gs),"prior_holdout_or_unusable_component_rows_excluded":excluded,"classes_with_pilot_group_support":len(supported),"gallery_count":2*len(supported),"included_labels":dict(included),"group_manifest_sha256":sh,"reference_manifest_sha256":rsha,"no_prior_holdout_moved":True}
    # Reuse exact already verified archive and author table; never download again.
    archive=R/"t04-koniq-rated-reference-v2"/"quality-original.zip";ratings=R/"t02-t04-reference-reconcile-v1"/"author-ratings.csv";kr={}
    try:
        need(archive.is_file() and not archive.is_symlink() and archive.stat().st_size==5608799013 and digest(archive)=="ea73b96de191c4fd5168699abb9d3ae5ec0c459881e413b28fc0c32537ed7592","ARCHIVE_PIN")
        need(ratings.is_file() and not ratings.is_symlink() and digest(ratings)=="d0bd1ad54a60bc36fe172049e46ac76c83554e50ab84acebfd47b82b3e698a0a","RATING_PIN")
        scores={}
        with ratings.open(encoding="utf-8-sig",newline="") as f:
            for x in csv.DictReader(f):
                name=x["image_name"];v=float(x["MOS"]);s=x["set"];n=int(x["c_total"])
                need(re.fullmatch(r"[0-9]+\.(?:jpg|jpeg)",name,re.I) and name not in scores and math.isfinite(v) and 0<=v<=100 and n>0 and s in ("training","validation","test"),"RATING_ROW");scores[name]=(v,s,n)
        need(len(scores)==10073,"RATING_COUNT")
        mf=JOB/"koniq-rated-candidates.jsonl.partial";hashes=set();found={};bad=dupes=cross=ok=0;dims=collections.Counter();meta=collections.Counter()
        with zipfile.ZipFile(archive) as z:
            infos=z.infolist();kr.update(zip_entries=len(infos),zip_expanded_bytes=sum(i.file_size for i in infos),archive_sha256=digest(archive),rating_rows=len(scores))
            need(len(infos)<=25000 and kr["zip_expanded_bytes"]<=12*1024**3,"ZIP_BOUNDS")
            for i in infos:
                p=PurePosixPath(i.filename)
                need(not p.is_absolute() and ".." not in p.parts and "\\" not in i.filename and not stat.S_ISLNK(i.external_attr>>16) and not i.flag_bits&1,"ZIP_MEMBER")
                if i.is_dir():meta["directory"]+=1;continue
                if "__MACOSX" in p.parts or p.name.startswith("._") or p.name==".DS_Store":
                    need(i.file_size<=1024**2,"METADATA_BOUND");meta["apple_metadata"]+=1;continue
                if p.name.lower() in ("readme","readme.txt","license","license.txt"):
                    need(i.file_size<=1024**2,"METADATA_BOUND");meta["documentation"]+=1;continue
                need(p.name in scores and p.name not in found and 0<i.file_size<=12*1024**2,"UNEXPECTED_MEMBER")
                found[p.name]=i
            kr.update(metadata_entries=dict(meta),image_names=len(found),image_rating_matches=len(set(found)&set(scores)))
            need(set(found)==set(scores),"IMAGE_RATING_JOIN")
            with mf.open("xb") as f:
                for name,i in sorted(found.items()):
                    b=z.read(i);h=hashlib.sha256(b).hexdigest();dupes+=int(h in hashes);hashes.add(h);cross+=int(h in allh)
                    try:
                        with Image.open(io.BytesIO(b),formats=["JPEG"]) as im:im.load();w,ht=im.size
                        need((w,ht) in ((1024,768),(768,1024)),"DIMENSION")
                    except Exception:bad+=1;continue
                    ok+=1;dims[str(w)+"x"+str(ht)]+=1;v,s,n=scores[name]
                    f.write((json.dumps({"member":i.filename,"sha256":h,"bytes":len(b),"width":w,"height":ht,"mos_author_0_100":v,"rating_count":n,"published_split":s,"source":"KonIQ-10k DOI 10.18419/DARUS-2435","individual_yfcc_license":"pending","privacy_status":"pending","source_group_review":"pending","admitted":False},sort_keys=True)+"\n").encode())
                f.flush();os.fsync(f.fileno())
        ksha=digest(mf);mf.chmod(0o400);os.rename(mf,JOB/"koniq-rated-candidates.jsonl")
        kr.update(status="RATED_ARCHIVE_JOIN_VERIFIED" if ok==10073 and bad==0 else "PARTIAL_OR_MISMATCH",decoded_ok=ok,decode_or_dimension_failures=bad,exact_duplicate_rows=dupes,cross_corpus_exact_matches=cross,dimensions=dict(dims),manifest_sha256=ksha,individual_license_review_complete=False,visual_privacy_review_complete=False)
    except Exception as e:
        kr.update(status="BLOCKED",error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "SOURCE_OR_FORMAT_ERROR")
    print(json.dumps({"tested_real_dev_images":sum(ns.values()),"internal_devval":refs_result,"koniq":kr,"holdout_used":False,"scientific_release":False,"scope":"Fresh deterministic internal dev/validation proposal excluding every prior holdout-connected component; existing KonIQ archive ZIP reconciliation with explicit metadata handling, no scoring/admission"},sort_keys=True))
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
            need(result.get("tested_real_dev_images",0)>0 and result.get("holdout_used") is False,"RECEIPT")
            publish("T02_T04_REFERENCE_RECONCILE_V2_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("T02_T04_REFERENCE_RECONCILE_V2_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("T02_T04_REFERENCE_RECONCILE_V2_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
