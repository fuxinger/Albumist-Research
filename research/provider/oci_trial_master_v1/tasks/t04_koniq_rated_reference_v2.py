"""Acquire official KonIQ study-resolution archive and human quality labels in local quarantine."""
import datetime as dt, fcntl, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, time
from pathlib import Path, PurePosixPath
R=Path.home()/".albumist-oci"
OUT=R/"public-corpus"/"master30k_crowdsource_bulk"
JOB=R/"t04-koniq-rated-reference-v2"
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
    out=dict(schema="albumist-t04-koniq-rated-reference-v2",status=status,utc=dt.datetime.now(dt.timezone.utc).isoformat(),admitted_images=0,model_tests_authorized=False,**details)
    p=JOB/"status.tmp";p.write_text(json.dumps(out,sort_keys=True)+"\n");os.replace(p,JOB/"status.json")
    with tempfile.TemporaryDirectory(prefix="archive-structure-report-",dir=str(R)) as tmp:
        repo=Path(tmp)/"repo";r=porcelain.clone(t.REMOTE,str(repo),branch="main",ssh_command=t.SSH);r.close()
        dest=repo/"oracle-t04-koniq-rated-reference-v2.json";need(not dest.is_symlink(),"REPORT_PATH")
        dest.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
        porcelain.add(str(repo),paths=[str(dest)])
        ident=b"Albumist Oracle Master <oracle-master@users.noreply.github.com>"
        commit=porcelain.commit(str(repo),message=b"Private KonIQ archive and rating aggregate evidence",author=ident,committer=ident)
        ref=("refs/heads/oracle-t04-koniq-rated-reference-v2-"+("started" if status=="RUNNING" else "terminal")).encode()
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
def compare_inner():
    import csv,collections,urllib.request,urllib.parse,zipfile,stat
    from PIL import Image,ImageFile
    import PIL,warnings
    need(PIL.__version__=="13.0.0","PILLOW_PIN");Image.MAX_IMAGE_PIXELS=60_000_000;ImageFile.LOAD_TRUNCATED_IMAGES=False
    warnings.simplefilter("error",Image.DecompressionBombWarning)
    HOST="darus.uni-stuttgart.de"
    # Publisher version 1.0, original 1024x768 study images rather than downscaled derivative.
    assets={"quality-original.zip":(72289,5608799013,"85f076d7a43b2e306f7080814f69af3e"),"scores.tab":(72288,831781,"0bc91efacab484f87f7aaf22bd0fd9b4")}
    # DaRUS documents HTTPS redirection to its university StorageGRID backend.
    # Restrict to institutional domains and public IPs, never log signed URLs.
    import socket,ipaddress
    def allowed(url):
        u=urllib.parse.urlparse(url);host=u.hostname or ""
        if u.scheme!="https" or u.username or u.password or u.port not in (None,443):return False
        if not (host==HOST or host.endswith(".uni-stuttgart.de") or host.endswith(".uni-hohenheim.de")):return False
        try:return all(ipaddress.ip_address(a[4][0]).is_global for a in socket.getaddrinfo(host,443,type=socket.SOCK_STREAM))
        except (OSError,ValueError):return False
    class SafeRedirect(urllib.request.HTTPRedirectHandler):
        max_redirections=2
        max_repeats=1
        def redirect_request(self,req,fp,code,msg,headers,newurl):
            need(allowed(newurl),"HOST_BOUND")
            return super().redirect_request(req,fp,code,msg,headers,newurl)
    opener=urllib.request.build_opener(SafeRedirect())
    def file_digest(p,algorithm):
        with p.open("rb") as f:return hashlib.file_digest(f,algorithm).hexdigest()
    def download(name,info):
        fid,size,md5=info;part=JOB/(name+".partial");dest=JOB/name
        if dest.exists():
            need(dest.stat().st_size==size and file_digest(dest,"md5")==md5,"EXISTING_FILE_PIN");return digest(dest)
        have=part.stat().st_size if part.exists() else 0
        need(0<=have<=size and not part.is_symlink() and shutil.disk_usage(JOB).free>=size-have+12*1024**3,"DISK_RESERVE")
        if have<size:
            headers={"User-Agent":"AlbumistResearch/1.0 (public research archive integrity check)","Accept-Encoding":"identity"}
            if have:headers["Range"]="bytes="+str(have)+"-"
            req=urllib.request.Request("https://"+HOST+"/api/access/datafile/"+str(fid),headers=headers)
            with opener.open(req,timeout=40) as res:
                need(allowed(res.geturl()),"HOST_BOUND")
                need((have==0 and res.status==200) or (have>0 and res.status==206 and res.headers.get("Content-Range")=="bytes "+str(have)+"-"+str(size-1)+"/"+str(size)),"RANGE")
                with part.open("ab" if have else "xb") as f:
                    since=have
                    while have<size:
                        b=res.read(min(2*1024**2,size-have));need(bool(b),"SHORT_DOWNLOAD");f.write(b);have+=len(b)
                        if have-since>=64*1024**2 or have==size:
                            f.flush();os.fsync(f.fileno());since=have
                            need(shutil.disk_usage(JOB).free>=12*1024**3,"DISK_RESERVE")
                            p=JOB/"progress.tmp";p.write_text(json.dumps({"asset":name,"bytes":have,"expected_bytes":size}));os.replace(p,JOB/"progress.json")
                    need(not res.read(1),"OVERSIZED_DOWNLOAD")
        need(part.stat().st_size==size and file_digest(part,"md5")==md5,"PUBLISHER_MD5")
        sha=digest(part);part.chmod(0o400);os.rename(part,dest);return sha
    pins={name:download(name,spec) for name,spec in assets.items()}
    names={};scores={};dupes=0;bad=0;count=0
    with (JOB/"scores.tab").open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f,delimiter="\t");need(reader.fieldnames is not None,"SCORES_HEADER")
        fields={x.strip().casefold():x for x in reader.fieldnames};namefield=next((fields[k] for k in ("image_name","image","filename","image_id","name") if k in fields),None);mosfield=next((fields[k] for k in ("mos","mean_opinion_score") if k in fields),None)
        need(namefield is not None and mosfield is not None,"SCORES_SCHEMA")
        for x in reader:
            name=PurePosixPath(x[namefield]).name;v=float(x[mosfield]);need(name not in scores and 1<=v<=5,"SCORE_ROW");scores[name]=v
    need(len(scores)==10073,"RATING_COUNT")
    raw=JOB/"rated-candidates.jsonl.partial";hashes=set()
    with zipfile.ZipFile(JOB/"quality-original.zip") as z,raw.open("xb") as log:
        infos=z.infolist();need(len(infos)<=10100 and sum(i.file_size for i in infos)<=12*1024**3,"ZIP_BOUNDS")
        for i in infos:
            p=PurePosixPath(i.filename)
            need(not p.is_absolute() and ".." not in p.parts and "\\" not in i.filename and not stat.S_ISLNK(i.external_attr>>16) and not i.flag_bits&1,"ZIP_MEMBER")
            if i.is_dir():continue
            if p.suffix.lower() not in (".jpg",".jpeg"):continue
            need(p.name not in names and 0<i.file_size<=12*1024**2,"IMAGE_MEMBER")
            names[p.name]=i.filename
            b=z.read(i);h=hashlib.sha256(b).hexdigest();dupes+=int(h in hashes);hashes.add(h)
            try:
                with Image.open(io.BytesIO(b),formats=["JPEG"]) as im:
                    im.load();w,ht=im.size
                need((w,ht)==(1024,768) or (w,ht)==(768,1024),"DIMENSION")
            except Exception:
                bad+=1;continue
            count+=1
            if p.name in scores:
                row={"member":i.filename,"sha256":h,"bytes":len(b),"width":w,"height":ht,"mos":scores[p.name],"source":"KonIQ-10k DOI 10.18419/DARUS-2435","license_status":"PENDING_INDIVIDUAL_YFCC_REVIEW","privacy_status":"PENDING","admitted":False}
                log.write((json.dumps(row,sort_keys=True)+"\n").encode())
        log.flush();os.fsync(log.fileno())
    sha=digest(raw);raw.chmod(0o400);os.rename(raw,JOB/"rated-candidates.jsonl")
    matched=len(set(names)&set(scores));need(len(names)==10073 and matched==10073,"IMAGE_RATING_JOIN")
    result={"tested_real_dev_images":0,"rated_images_in_archive":len(names),"human_rating_rows":len(scores),"image_rating_matches":matched,"decoded_images":count,"decode_or_dimension_failures":bad,"exact_duplicate_rows":dupes,"archive_sha256":pins["quality-original.zip"],"scores_sha256":pins["scores.tab"],"candidate_manifest_sha256":sha,"publisher_md5_verified":2,"holdout_used":False,"scientific_release":False,"scope":"KonIQ source acquisition and integrity only; no model scoring, original study resolution; per-image CC and privacy/source grouping pending"}
    print(json.dumps(result,sort_keys=True))
def compare():
    try:compare_inner()
    except Exception as e:
        # Never export signed URL, raw error, local path or data content.
        info={"error_type":type(e).__name__,"reason":str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "SOURCE_OR_RUNTIME_ERROR"}
        code=getattr(e,"code",None)
        if type(code) is int and 100<=code<=599:info["http_status"]=code
        for n in ("quality-original.zip","quality-original.zip.partial","scores.tab","scores.tab.partial"):
            p=JOB/n
            if p.is_file() and not p.is_symlink():info[n.replace(".","_").replace("-","_")+"_bytes"]=p.stat().st_size
        print(json.dumps({"failure":info,"holdout_used":False,"scientific_release":False},sort_keys=True))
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
            if "failure" in result:
                publish("T04_KONIQ_REFERENCE_V2_BLOCKED",**result["failure"]);return 75
            need(result.get("image_rating_matches",0)==10073 and result.get("holdout_used") is False,"RECEIPT")
            publish("T04_KONIQ_REFERENCE_V2_VERIFIED",**result);return 0
        except Exception as e:
            result.update(stage=stage,error_type=type(e).__name__,reason=str(e) if isinstance(e,AuditError) and re.fullmatch(r"[A-Z_]{1,60}",str(e)) else "FORMAT_OR_RUNTIME_ERROR")
            publish("T04_KONIQ_REFERENCE_V2_BLOCKED",**result);return 75
def launch():
    need(os.getuid()!=0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=HARD_SECONDS+180)<t.DEADLINE,"SCOPE")
    JOB.mkdir(mode=0o700);shutil.copyfile(__file__,JOB/"worker.py")
    with (JOB/"worker.log").open("xb") as log:
        proc=subprocess.Popen(["/usr/bin/timeout","--kill-after=5",str(HARD_SECONDS),sys.executable,str(JOB/"worker.py"),"--worker"],cwd=str(JOB),stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True,close_fds=True)
    time.sleep(2);need(proc.poll() is None,"WORKER_EXITED");print("T04_KONIQ_REFERENCE_V2_LAUNCHED_NOT_COMPLETED")
if __name__=="__main__":
    if sys.argv[1:]==["--compare"]:compare()
    else:sys.exit(worker() if sys.argv[1:]==["--worker"] else launch())
