"""Exact safe archive inventory and unique author-rating join; no download or holdout scoring."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"t04-koniq-inventory-join-v1"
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
    out=dict(schema="albumist-t04-koniq-inventory-join-v1",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),archive_size_bytes=SIZE,admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-t04-koniq-inventory-join-v1.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private exact KonIQ inventory and devval reference aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-t04-koniq-inventory-join-v1-"+("started" if status=="RUNNING" else "terminal")).encode()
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
    archive=R/"t04-koniq-rated-reference-v2"/"quality-original.zip";ratings=R/"t02-t04-reference-reconcile-v1"/"author-ratings.csv";gp=GROUP/"grouped-provisional.jsonl"
    need(archive.is_file() and not archive.is_symlink() and archive.stat().st_size==5608799013 and digest(archive)=="ea73b96de191c4fd5168699abb9d3ae5ec0c459881e413b28fc0c32537ed7592","ARCHIVE_PIN")
    need(ratings.is_file() and not ratings.is_symlink() and digest(ratings)=="d0bd1ad54a60bc36fe172049e46ac76c83554e50ab84acebfd47b82b3e698a0a","RATING_PIN")
    need(gp.is_file() and not gp.is_symlink() and digest(gp)=="9ddb9b5f25c8c4cde209d32b5fb14c702844838ce0c86f040906d00654f12cda","GROUP_PIN")
    allh={json.loads(line)["sha256"] for line in gp.open("rb")};need(len(allh)==31902,"GROUP_COUNT")
    # Keep official test labels out of the candidate manifest. Parse only filenames and
    # published split for that partition; verify integrity without inspecting its ratings.
    scores={};split_counts=collections.Counter()
    with ratings.open(encoding="utf-8-sig",newline="") as f:
        for x in csv.DictReader(f):
            name=x["image_name"];s=x["set"]
            need(re.fullmatch(r"[0-9]+\.(?:jpg|jpeg)",name,re.I) and name not in scores and s in ("training","validation","test"),"RATING_ROW")
            if s=="test":scores[name]=(None,s,None)
            else:
                v=float(x["MOS"]);n=int(x["c_total"])
                need(math.isfinite(v) and 0<=v<=100 and n>0,"RATING_ROW");scores[name]=(v,s,n)
            split_counts[s]+=1
    need(len(scores)==10073 and split_counts=={"training":7058,"validation":1000,"test":2015},"RATING_COUNT")
    mf=JOB/"koniq-rated-devval-candidates.jsonl.partial";index=JOB/"archive-member-inventory.jsonl.partial";hashes=set();found=collections.defaultdict(list);unknown=collections.Counter();extras=0;extra_bytes=0;dims=collections.Counter();ok=bad=dupes=cross=0;ambiguous=0;dec_splits=collections.Counter();result={}
    with zipfile.ZipFile(archive) as z,index.open("xb") as local:
        infos=z.infolist();expanded=sum(i.file_size for i in infos);need(len(infos)==10374 and expanded==5607131843,"ZIP_BOUNDS")
        # No extraction, execution, or untrusted member traversal. Unknown members
        # are inventoried locally and excluded, never treated as rated images.
        seen_paths=set()
        for i in infos:
            p=PurePosixPath(i.filename)
            need(not p.is_absolute() and ".." not in p.parts and "\\" not in i.filename and not stat.S_ISLNK(i.external_attr>>16) and not i.flag_bits&1,"ZIP_MEMBER")
            need(i.filename not in seen_paths,"DUPLICATE_MEMBER_PATH");seen_paths.add(i.filename)
            if i.is_dir():kind="directory"
            elif "__MACOSX" in p.parts or p.name.startswith("._") or p.name==".DS_Store":kind="apple_metadata"
            elif p.name in scores and 0<i.file_size<=12*1024**2:kind="exact_rating_basename";found[p.name].append(i)
            elif p.suffix.lower() in (".jpg",".jpeg",".png",".tif",".tiff",".bmp",".webp"):kind="unmatched_image"
            elif p.suffix.lower() in (".txt",".md",".csv",".tab",".json",".xml",".mat",".pdf"):kind="unmatched_data_or_document"
            else:kind="other"
            if kind!="exact_rating_basename":unknown[kind]+=1;extras+=1;extra_bytes+=i.file_size
            local.write((json.dumps({"member":i.filename,"bytes":i.file_size,"kind":kind},sort_keys=True)+"\n").encode())
        local.flush();os.fsync(local.fileno())
        unique={name:v[0] for name,v in found.items() if len(v)==1};ambiguous=sum(len(v)>1 for v in found.values());missing=len(set(scores)-set(found))
        result.update(zip_entries=len(infos),zip_expanded_bytes=expanded,archive_sha256="ea73b96de191c4fd5168699abb9d3ae5ec0c459881e413b28fc0c32537ed7592",rating_rows=len(scores),published_split_counts=dict(split_counts),exact_basename_matches=len(found),unique_rating_matches=len(unique),ambiguous_rating_names=ambiguous,missing_rating_names=missing,excluded_members=extras,excluded_member_bytes=extra_bytes,excluded_member_kinds=dict(unknown))
        # Never choose arbitrarily between duplicate basenames. Only exact unique
        # joins, and no held-out KonIQ test pixel access or score inspection.
        with mf.open("xb") as f:
            for name,i in sorted(unique.items()):
                v,s,n=scores[name]
                if s=="test":continue
                try:
                    b=z.read(i);h=hashlib.sha256(b).hexdigest()
                    with Image.open(io.BytesIO(b),formats=["JPEG"]) as im:im.load();w,ht=im.size
                    need((w,ht) in ((1024,768),(768,1024)),"DIMENSION")
                except Exception:bad+=1;continue
                dupes+=int(h in hashes);hashes.add(h);cross+=int(h in allh);ok+=1;dims[str(w)+"x"+str(ht)]+=1;dec_splits[s]+=1
                f.write((json.dumps({"member":i.filename,"sha256":h,"bytes":len(b),"width":w,"height":ht,"mos_author_0_100":v,"rating_count":n,"published_split":s,"source":"KonIQ-10k DOI 10.18419/DARUS-2435","individual_yfcc_license":"pending","privacy_status":"pending","source_group_review":"pending","admitted":False},sort_keys=True)+"\n").encode())
            f.flush();os.fsync(f.fileno())
    ksha=digest(mf);isha=digest(index)
    for p,n in ((mf,"koniq-rated-devval-candidates.jsonl"),(index,"archive-member-inventory.jsonl")):p.chmod(0o400);os.rename(p,JOB/n)
    result.update(status="DEVVAL_RATED_ARCHIVE_JOIN_VERIFIED" if len(unique)==10073 and ok==8058 and bad==0 else "PARTIAL_OR_MISMATCH",decoded_devval=ok,decode_or_dimension_failures=bad,exact_duplicate_rows=dupes,cross_corpus_exact_matches=cross,dimensions=dict(dims),decoded_by_published_split=dict(dec_splits),manifest_sha256=ksha,inventory_sha256=isha,individual_license_review_complete=False,visual_privacy_review_complete=False,test_pixels_read=0,test_ratings_used=0)
    print(json.dumps({"tested_real_dev_images":ok,"koniq":result,"holdout_used":False,"scientific_release":False,"scope":"Read-only pinned ZIP inventory and exact unique rating basename join; exclude unrecognized entries without opening them; decode training and validation only, no scientific admission or scoring"},sort_keys=True))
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
            need(result.get("koniq",{}).get("rating_rows")==10073 and result.get("holdout_used") is False,"RECEIPT")
            publish("T04_KONIQ_INVENTORY_JOIN_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("T04_KONIQ_INVENTORY_JOIN_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("T04_KONIQ_INVENTORY_JOIN_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
